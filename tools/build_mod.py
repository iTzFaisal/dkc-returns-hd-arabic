"""Build the Arabic mod: dist/iTzFaisal-Arabic/romfs/Data/resources.assets

  uv run tools/build_mod.py [--proof]      (--proof: also use text/proof.json, the phase-4 test strings)

1. Translations: text/ar_*.json (+ text/proof.json, text/fixups.json) keyed by text/en.json ids. Every entry of the
   English slots (0 US, 7 UK) whose English text has a translation gets it (dedupe: same English -> same Arabic).
2. Arabic is shaped + reordered (arabic_visual.convert); TMP draws it as-is.
3. The English font assets (font group 0 of every LocalizationTargetFontSet) get Arabic SDF glyphs.
"""
import argparse
import copy
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import arabic_visual  # noqa: E402
import extract_text  # noqa: E402
import locdb  # noqa: E402
import tmpfont  # noqa: E402
import unityenv  # noqa: E402
from UnityPy.export import Texture2DConverter  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "dist" / "iTzFaisal-Arabic" / "romfs" / "Data"
FONT = ROOT / "fonts" / "BalooBhaijaan2.ttf"
WGHT = 800
# font assets used by font group 0 (all Latin languages) -> see tools/fontsets.py
FONT_ASSETS = [22844, 22843, 22833, 22837]
TOKEN_RE = re.compile(r"(?P<k><[^<>]*>|\[[^\[\]]*\]|\$\d|\\ALT|\\b0013bc9|\\pdkb_icon|\\start_button_32)")


def visual(text):
    return arabic_visual.convert(text, token_re=TOKEN_RE, state_keys=(), number_keys=("$1", "$2", "$3"), word_keys=())


def load_translations(proof):
    en = json.loads((ROOT / "text" / "en.json").read_text(encoding="utf-8"))
    ar = {}
    files = sorted((ROOT / "text").glob("ar_*.json"))
    if proof:
        files.append(ROOT / "text" / "proof.json")
    fix = ROOT / "text" / "fixups.json"
    if fix.exists():
        files.append(fix)
    for f in files:
        ar.update(json.loads(f.read_text(encoding="utf-8")))
    by_en = {en[k]: v for k, v in ar.items() if k in en and v}
    return en, by_en


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--proof", action="store_true")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    en, by_en = load_translations(a.proof)
    env = unityenv.load(unityenv.DATA / "resources.assets")
    objs = {o.path_id: o for o in env.objects}

    # ---- text
    loc = objs[extract_text.LOC_PATH_ID]
    db = locdb.LocDB(loc.get_raw_data())
    done, missing, chars, seen = 0, set(), set(), set()
    for slot in extract_text.SLOTS:
        for sid, it in extract_text.entries(db, slot):
            if id(it) in seen:  # US and UK slots share some item objects
                continue
            seen.add(id(it))
            if not extract_text.translatable(it.text):
                continue
            if it.text in by_en:
                v = visual(by_en[it.text])
                chars |= set(TOKEN_RE.sub("", v))
                it.text = v
                done += 1
            else:
                missing.add(it.text)
    loc.set_raw_data(db.build())
    print(f"text: {done} entries translated, {len(missing)} English strings untranslated")

    # ---- fonts
    want = sorted(set(arabic_visual.presentation_set()) | {ord(c) for c in chars if ord(c) >= 0x600})
    mats = {}
    for o in env.objects:
        if o.type.name == "Material":
            t = o.read_typetree()
            for name, tex in t["m_SavedProperties"]["m_TexEnvs"]:
                if name == "_MainTex":
                    mats.setdefault(tex["m_Texture"]["m_PathID"], []).append((o, t))
    for fid in FONT_ASSETS:
        fo = objs[fid]
        fa = fo.read_typetree()
        tex_o = objs[fa["m_AtlasTextures"][0]["m_PathID"]]
        tex = tex_o.read()
        if fid == FONT_ASSETS[0]:  # encoder sanity check: re-encoding the original must give the same bytes
            orig = tex.image
            enc, _ = Texture2DConverter.image_to_texture2d(orig, tex.m_TextureFormat, tex_o.platform, tex.m_PlatformBlob)
            assert enc == bytes(tex.get_image_data()), "Alpha8/swizzle re-encode differs from the original"
        for grow in (2, 4):
            trial = copy.deepcopy(fa)
            try:
                img, added = tmpfont.add_arabic(trial, tex.image, str(FONT), WGHT, want, grow=grow)
                break
            except ValueError as e:
                if "atlas full" not in str(e) or grow == 4:
                    raise
        fa = trial
        fo.save_typetree(fa)
        tex.set_image(img, target_format=tex.m_TextureFormat)
        tex.save()
        for mo, mt in mats.get(tex_o.path_id, []):
            fl = mt["m_SavedProperties"]["m_Floats"]
            for i, (k, v) in enumerate(fl):
                if k == "_TextureHeight":
                    fl[i] = (k, float(fa["m_AtlasHeight"]))
            mo.save_typetree(mt)
        lacking = {c for c in chars if ord(c) >= 0x600} - {chr(c["m_Unicode"]) for c in fa["m_CharacterTable"]}
        print(f"font {fa['m_Name']}: +{len(added)} glyphs, atlas {fa['m_AtlasWidth']}x{fa['m_AtlasHeight']}, "
              f"{len(mats.get(tex_o.path_id, []))} materials, missing {''.join(sorted(lacking)) or 'none'}")

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "resources.assets").write_bytes(env.file.save())
    print("->", OUT / "resources.assets")


if __name__ == "__main__":
    main()
