"""Extract the English text (slots 0 EN-US and 7 EN-UK) of the Localization MonoBehaviour -> text/en.json.

Ids: `NNNN` (item position in the language list) or `NNNN.J` (variant J of a MultipleLanguageDataItem).
UK-only texts that differ from US get id `uk:NNNN[.J]`. Identical texts are deduplicated: only the first id of a
text is written; the builder maps every entry with that same English text to it (see `entries()`).
Skipped: empty texts, references (`\\...`), texts without letters.
DO NOT change ordering or filters without re-keying text/ar_*.json.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import locdb
import UnityPy

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "work" / "rom" / "Data" / "resources.assets"
LOC_PATH_ID = 22815
SLOTS = {0: "", 7: "uk:"}


def load_db(path=RES):
    env = UnityPy.load(str(path))
    for o in env.objects:
        if o.path_id == LOC_PATH_ID:
            return env, o, locdb.LocDB(o.get_raw_data())
    raise SystemExit("Localization object not found")


def entries(db, slot):
    """Yield (id, SingleLanguageDataItem Ref) for every text entry of a slot, in order."""
    for i, it in enumerate(db.language(slot)):
        if it.cls == "SingleLanguageDataItem":
            yield f"{i:04d}", it
        else:
            for j, rid in enumerate(it.refs):
                yield f"{i:04d}.{j}", db.by_rid[rid]


def translatable(text):
    return bool(text) and not text.startswith("\\") and re.search(r"[A-Za-z]", text)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    _, _, db = load_db()
    us = dict(entries(db, 0))
    out, seen = {}, set()
    for sid, it in us.items():
        if translatable(it.text) and it.text not in seen:
            seen.add(it.text)
            out[sid] = it.text
    for sid, it in entries(db, 7):
        if translatable(it.text) and it.text not in seen:
            seen.add(it.text)
            out["uk:" + sid] = it.text
    dst = ROOT / "text" / "en.json"
    dst.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(out)} unique strings, {sum(len(v) for v in out.values())} chars -> {dst}")


if __name__ == "__main__":
    main()
