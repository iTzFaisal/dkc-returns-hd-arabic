"""Apply the Arabic payload to the user's own Data/resources.assets (+ resources.assets.resS).

Used by BOTH the maintainer build (tools/build_mod.py) and the installer, so what is tested is what users get.
The payload holds only our own content:
  manifest.json          game version, SHA-256 of the input files and of the expected output
  text.json              {"<slot>": {"<entry id>": "<Arabic, already shaped, visual order>"}}  (no English)
  nodes/TMP_FontAsset.json   typetree layout of TMPro.TMP_FontAsset (field names/types only)
  fonts/<pathID>.json    glyph/character/used-rect records to append, new atlas height, texture + material ids
  fonts/<pathID>.png     the Arabic SDF rows added on top of the atlas (rendered from an OFL font)
"""
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image

import locdb

ASSETS = "resources.assets"
RESS = "resources.assets.resS"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def alpha_bottom_up(img):
    return np.asarray(img.convert("RGBA"))[:, :, 3][::-1]


def rgba_from_alpha_bottom_up(a):
    band = Image.fromarray(np.ascontiguousarray(a[::-1]), "L")
    return Image.merge("RGBA", (band, band, band, band))  # UnityPy encodes Alpha8 from the alpha channel


def apply(src_dir, payload_dir, out_path, log=print, check_input=True):
    import UnityPy

    src_dir, payload_dir = Path(src_dir), Path(payload_dir)
    man = json.loads((payload_dir / "manifest.json").read_text(encoding="utf-8"))
    if check_input:
        for name, want in man["inputs"].items():
            if sha256_file(src_dir / name) != want:
                raise ValueError(f"{name} is not from game version {man['game_version']}")

    env = UnityPy.load(str(src_dir / ASSETS), str(src_dir / RESS))
    objs = {o.path_id: o for o in env.objects if o.assets_file.name == ASSETS}

    # ---- text
    log("Adding Arabic text ...")
    text = json.loads((payload_dir / "text.json").read_text(encoding="utf-8"))
    loc = objs[man["localization_path_id"]]
    db = locdb.LocDB(loc.get_raw_data())
    n = 0
    for slot, table in text.items():
        for sid, it in db.entries(int(slot)):
            if sid in table:
                it.text = table[sid]
                n += 1
    loc.set_raw_data(db.build())

    # ---- fonts
    log("Adding Arabic fonts ...")
    nodes = json.loads((payload_dir / "nodes" / "TMP_FontAsset.json").read_text(encoding="utf-8"))
    for fid in man["fonts"]:
        add = json.loads((payload_dir / "fonts" / f"{fid}.json").read_text(encoding="utf-8"))
        fo = objs[fid]
        fa = fo.read_typetree(nodes)
        if len(fa["m_GlyphTable"]) != add["orig_glyphs"] or fa["m_AtlasHeight"] != add["orig_height"]:
            raise ValueError(f"font {fa['m_Name']} is not the expected original")
        fa["m_GlyphTable"] += add["glyphs"]
        fa["m_CharacterTable"] += add["chars"]
        fa["m_UsedGlyphRects"] += add["used_rects"]
        fa["m_AtlasHeight"] = add["height"]
        fa["m_CreationSettings"]["atlasHeight"] = add["height"]
        fo.save_typetree(fa, nodes)

        tex = objs[add["texture"]].read()
        old = alpha_bottom_up(tex.image)
        band = np.asarray(Image.open(payload_dir / "fonts" / f"{fid}.png").convert("L"))[::-1]  # bottom-up
        atlas = np.vstack([old, band])
        assert atlas.shape == (add["height"], fa["m_AtlasWidth"]), atlas.shape
        tex.set_image(rgba_from_alpha_bottom_up(atlas), target_format=tex.m_TextureFormat)
        tex.save()
        for mid in add["materials"]:
            mo = objs[mid]
            mt = mo.read_typetree()
            fl = mt["m_SavedProperties"]["m_Floats"]
            for i, (k, v) in enumerate(fl):
                if k == "_TextureHeight":
                    fl[i] = (k, float(add["height"]))
            mo.save_typetree(mt)

    data = loc.assets_file.save()
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(data)
    del env, objs, loc  # release the source files (Windows keeps them locked otherwise)
    import gc
    gc.collect()
    digest = hashlib.sha256(data).hexdigest()
    log(f"  {n} text entries, {len(man['fonts'])} fonts")
    return digest
