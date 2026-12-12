"""Build the Arabic mod.

  uv run tools/build_mod.py [--proof]      (--proof: also use text/proof.json, the phase-4 test strings)

1. payload (dist/payload, our own content only, see installer/patcher.py):
   - text: text/ar_*.json (+ fixups) keyed by text/en.json ids -> every entry of the English slots (0 US, 7 UK)
     whose English has a translation, shaped + reordered (arabic_visual.convert), keyed by slot + entry id
   - fonts: Arabic SDF glyphs for the font assets of font group 0 (tools/tmpfont.py)
2. installer/patcher.apply(work/rom/Data, payload) -> dist/iTzFaisal-Arabic/romfs/Data/resources.assets
   (the very code the installer runs on the user's copy). The output SHA-256 goes into the manifest.
"""
import argparse
import copy
import json
import re
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "installer"))
import arabic_visual  # noqa: E402
import extract_text  # noqa: E402
import locdb  # noqa: E402
import patcher  # noqa: E402
import tmpfont  # noqa: E402
import unityenv  # noqa: E402
from UnityPy.export import Texture2DConverter  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
PAYLOAD = DIST / "payload"
OUT = DIST / "iTzFaisal-Arabic" / "romfs" / "Data" / "resources.assets"
GAME_VERSION = "1.1.0"
TITLE_ID = "01009D901BC56000"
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


def font_nodes():
    """TMP_FontAsset layout as plain dicts (what UnityPy's get_nodes_up builds), for the installer."""
    raw = unityenv.generator().get_nodes("Unity.TextMeshPro.dll", "TMPro.TMP_FontAsset")
    return [{"m_Level": n.m_Level, "m_Type": n.m_Type, "m_Name": n.m_Name, "m_ByteSize": 0, "m_Version": 0,
             "m_MetaFlag": n.m_MetaFlag} for n in raw]


def make_payload(proof):
    en, by_en = load_translations(proof)
    env = unityenv.load(unityenv.DATA / "resources.assets")
    objs = {o.path_id: o for o in env.objects}
    if PAYLOAD.exists():
        shutil.rmtree(PAYLOAD)
    (PAYLOAD / "fonts").mkdir(parents=True)
    (PAYLOAD / "nodes").mkdir()

    # ---- text
    db = locdb.LocDB(objs[extract_text.LOC_PATH_ID].get_raw_data())
    text, missing, chars = {}, set(), set()
    for slot in extract_text.SLOTS:
        table = text.setdefault(str(slot), {})
        for sid, it in db.entries(slot):
            if not extract_text.translatable(it.text):
                continue
            if it.text in by_en:
                v = visual(by_en[it.text])
                chars |= set(TOKEN_RE.sub("", v))
                if v != it.text:  # entries kept as-is (dev leftovers, copyright) stay out of the payload
                    table[sid] = v
            else:
                missing.add(it.text)
    (PAYLOAD / "text.json").write_text(json.dumps(text, ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"text: {sum(len(t) for t in text.values())} entries, {len(missing)} English strings untranslated")

    # ---- fonts
    nodes = font_nodes()
    (PAYLOAD / "nodes" / "TMP_FontAsset.json").write_text(json.dumps(nodes), encoding="utf-8")
    want = sorted(set(arabic_visual.presentation_set()) | {ord(c) for c in chars if ord(c) >= 0x600})
    mats = {}
    for o in env.objects:
        if o.type.name == "Material":
            t = o.read_typetree()
            for name, tex in t["m_SavedProperties"]["m_TexEnvs"]:
                if name == "_MainTex":
                    mats.setdefault(tex["m_Texture"]["m_PathID"], []).append(o.path_id)
    for fid in FONT_ASSETS:
        fa = objs[fid].read_typetree(nodes)
        tex_o = objs[fa["m_AtlasTextures"][0]["m_PathID"]]
        tex = tex_o.read()
        if fid == FONT_ASSETS[0]:  # encoder sanity check: re-encoding the original must give the same bytes
            enc, _ = Texture2DConverter.image_to_texture2d(tex.image, tex.m_TextureFormat, tex_o.platform, tex.m_PlatformBlob)
            assert enc == bytes(tex.get_image_data()), "Alpha8/swizzle re-encode differs from the original"
        for grow in (2, 4):
            trial = copy.deepcopy(fa)
            try:
                img, added = tmpfont.add_arabic(trial, tex.image, str(FONT), WGHT, want, grow=grow)
                break
            except ValueError as e:
                if "atlas full" not in str(e) or grow == 4:
                    raise
        H = fa["m_AtlasHeight"]
        band = patcher.alpha_bottom_up(img)[H:]
        Image.fromarray(np.ascontiguousarray(band[::-1]), "L").save(PAYLOAD / "fonts" / f"{fid}.png", optimize=True)
        add = {
            "name": fa["m_Name"], "texture": tex_o.path_id, "materials": mats.get(tex_o.path_id, []),
            "orig_glyphs": len(fa["m_GlyphTable"]), "orig_height": H, "height": trial["m_AtlasHeight"],
            "glyphs": trial["m_GlyphTable"][len(fa["m_GlyphTable"]):],
            "chars": trial["m_CharacterTable"][len(fa["m_CharacterTable"]):],
            "used_rects": trial["m_UsedGlyphRects"][len(fa["m_UsedGlyphRects"]):],
        }
        (PAYLOAD / "fonts" / f"{fid}.json").write_text(json.dumps(add, ensure_ascii=False, default=lambda v: v.item()), encoding="utf-8")
        lacking = {c for c in chars if ord(c) >= 0x600} - {chr(c["m_Unicode"]) for c in trial["m_CharacterTable"]}
        print(f"font {fa['m_Name']}: +{len(added)} glyphs, atlas {fa['m_AtlasWidth']}x{trial['m_AtlasHeight']}, "
              f"{len(add['materials'])} materials, missing {''.join(sorted(lacking)) or 'none'}")

    man = {
        "title_id": TITLE_ID, "game_version": GAME_VERSION, "localization_path_id": extract_text.LOC_PATH_ID,
        "fonts": FONT_ASSETS,
        "inputs": {n: patcher.sha256_file(unityenv.DATA / n) for n in (patcher.ASSETS, patcher.RESS)},
    }
    (PAYLOAD / "manifest.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
    return man


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--proof", action="store_true")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    man = make_payload(a.proof)
    digest = patcher.apply(unityenv.DATA, PAYLOAD, OUT)
    man["output"] = digest
    (PAYLOAD / "manifest.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
    print("->", OUT, "\nsha256", digest)


if __name__ == "__main__":
    main()
