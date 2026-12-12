"""Render text through a BUILT TMP font asset the way TextMeshPro places glyphs (metrics + SDF threshold).

  uv run tools/preview.py out.png "نص عربي" ["سطر ثان" ...] [--font 22844] [--assets dist/.../resources.assets] [--size 48]

Text is given in logical order and converted like the build does (build_mod.visual).
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "installer"))
import build_mod  # noqa: E402
import unityenv  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def load_font(assets, fid):
    # the built file + its unmodified neighbours from the dump (MonoScripts, texture stream data)
    env = unityenv.load(assets, unityenv.DATA / "globalgamemanagers.assets", unityenv.DATA / "resources.assets.resS")
    objs = {o.path_id: o for o in env.objects if o.assets_file.name.endswith("resources.assets")}
    fa = objs[fid].read_typetree()
    tex = objs[fa["m_AtlasTextures"][0]["m_PathID"]].read()
    atlas = np.asarray(tex.image.convert("RGBA"))[:, :, 3][::-1].astype(np.float32) / 255  # bottom-up
    return fa, atlas


def render(fa, atlas, lines, size):
    face = fa["m_FaceInfo"]
    k = size / face["m_PointSize"]
    pad = fa["m_AtlasPadding"]
    chars = {c["m_Unicode"]: c["m_GlyphIndex"] for c in fa["m_CharacterTable"]}
    glyphs = {g["m_Index"]: g for g in fa["m_GlyphTable"]}
    lh = face["m_LineHeight"] * k
    W = int(max(sum(glyphs[chars[ord(c)]]["m_Metrics"]["m_HorizontalAdvance"] for c in ln if ord(c) in chars) for ln in lines) * k) + 40
    H = int(lh * len(lines)) + 40
    out = np.zeros((H, W), np.float32)
    missing = set()
    for li, ln in enumerate(lines):
        x, base = 20.0, 20 + face["m_AscentLine"] * k + li * lh
        for c in ln:
            if c in " 　" and ord(c) not in chars:  # TMP synthesizes missing spaces (~1/4 em)
                x += face["m_PointSize"] * (0.25 if c == " " else 1.0) * k
                continue
            if ord(c) not in chars:
                missing.add(c)
                continue
            g = glyphs[chars[ord(c)]]
            m, r = g["m_Metrics"], g["m_GlyphRect"]
            if r["m_Width"]:
                # SDF cell incl. padding (bottom-up), flip to top-down, scale, threshold at 0.5
                cell = atlas[r["m_Y"] - pad:r["m_Y"] + r["m_Height"] + pad, r["m_X"] - pad:r["m_X"] + r["m_Width"] + pad][::-1]
                cw, ch = max(1, round(cell.shape[1] * k)), max(1, round(cell.shape[0] * k))
                img = np.asarray(Image.fromarray(cell).resize((cw, ch), Image.BILINEAR))
                cov = np.clip((img - 0.5) * (2 * (pad + 1)) * k + 0.5, 0, 1)
                x0 = int(round(x + (m["m_HorizontalBearingX"] - pad) * k))
                y0 = int(round(base - (m["m_HorizontalBearingY"] + pad) * k))
                ys, xs = slice(max(y0, 0), min(y0 + ch, H)), slice(max(x0, 0), min(x0 + cw, W))
                sub = cov[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0]
                np.maximum(out[ys, xs], sub, out=out[ys, xs])
            x += m["m_HorizontalAdvance"] * k
    return out, missing


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("text", nargs="+")
    ap.add_argument("--font", type=int, default=22844)
    ap.add_argument("--assets", default=str(ROOT / "dist/iTzFaisal-Arabic/romfs/Data/resources.assets"))
    ap.add_argument("--size", type=float, default=48)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    fa, atlas = load_font(a.assets, a.font)
    lines = []
    for t in a.text:
        lines += build_mod.visual(t.replace("\\n", "\n")).split("\n")
    lines = [build_mod.TOKEN_RE.sub("", ln) for ln in lines]
    out, missing = render(fa, atlas, lines, a.size)
    img = Image.fromarray((255 - out * 255).astype(np.uint8))
    img.save(a.out)
    print(f"{a.out} ({fa['m_Name']}); missing: {''.join(sorted(missing)) or 'none'}")


if __name__ == "__main__":
    main()
