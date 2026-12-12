"""Add Arabic glyphs to a static TextMeshPro SDF font asset (typetree dict) + its Alpha8 atlas texture.

The atlas is grown upwards (height x2, existing glyph rects keep their bottom-up coordinates), Arabic presentation
forms are rendered in context (glyph_render.Renderer), converted to SDF with the same encoding TMP used
(alpha = 0.5 + distance_px / (2 * (padding + 1)), measured on the original atlases), packed into the new area and
appended to m_GlyphTable / m_CharacterTable / m_UsedGlyphRects.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glyph_render  # noqa: E402
from glyph_render import Renderer, glyph_set  # noqa: E402

HI = 8  # SDF oversampling: glyphs are rendered at HI x the atlas resolution
GLYPH_ID_BASE = 60000


def sdf_from_coverage(cov_hi, pad, gradient):
    """cov_hi: coverage at HI x resolution, already padded by pad*HI on each side -> SDF at 1x (float 0..1)."""
    inside = cov_hi >= 0.5
    d_out = distance_transform_edt(~inside)
    d_in = distance_transform_edt(inside)
    dist = (d_in - d_out) / HI  # + inside, in atlas pixels (edge ~ between pixels, good enough)
    h, w = dist.shape[0] // HI, dist.shape[1] // HI
    dist = dist[:h * HI, :w * HI].reshape(h, HI, w, HI).mean((1, 3))
    return np.clip(0.5 + dist / (2 * gradient), 0, 1)


def arabic_px(font, wght, cap_line, alef_ratio=1.05):
    """pixel size at which the Arabic alef is alef_ratio x the Latin cap height."""
    r = Renderer(font, 100, wght)
    cov, ox, by, adv = r.render("ا", 0)
    rows = np.where(cov.max(1) > 0.5)[0]
    alef_h = rows.max() - rows.min() + 1
    return 100 * alef_ratio * cap_line / alef_h


class Packer:
    """shelf packer inside [x0, x1) x [y0, y1) (bottom-up coordinates)."""
    def __init__(self, x0, y0, x1, y1, gap):
        self.x0, self.x1, self.y1, self.gap = x0, x1, y1, gap
        self.x, self.y, self.row_h = x0, y0, 0

    def place(self, w, h):
        if self.x + w > self.x1:
            self.x, self.y, self.row_h = self.x0, self.y + self.row_h + self.gap, 0
        if self.y + h > self.y1:
            raise ValueError("atlas full")
        pos = (self.x, self.y)
        self.x += w + self.gap
        self.row_h = max(self.row_h, h)
        return pos


def add_arabic(fa, atlas_img, font, wght, codepoints, alef_ratio=1.05, grow=2):
    """fa: TMP_FontAsset typetree (modified in place). atlas_img: PIL image of the atlas as UnityPy returns it
    (top-down). Returns the new atlas as a PIL 'L' image (top-down) and the list of added code points."""
    pad = fa["m_AtlasPadding"]
    gradient = pad + 1
    W, H = fa["m_AtlasWidth"], fa["m_AtlasHeight"]
    face = fa["m_FaceInfo"]
    px = arabic_px(font, wght, face["m_CapLine"], alef_ratio)
    glyph_render.SS = 1  # HI x oversampling already; 4x more overflows FreeType's rasterizer
    r = Renderer(font, px * HI, wght)
    forms = glyph_set()
    have = {c["m_Unicode"] for c in fa["m_CharacterTable"]}

    src = np.asarray(atlas_img.convert("RGBA"))[:, :, 3][::-1]  # bottom-up alpha
    newH = H * grow
    atlas = np.zeros((newH, W), np.float32)
    atlas[:H] = src / 255.0
    packer = Packer(0, H, W, newH, 1)

    next_gid = max([GLYPH_ID_BASE] + [g["m_Index"] + 1 for g in fa["m_GlyphTable"]])
    added = []
    for cp in codepoints:
        if cp in have:
            continue
        text, idx = forms.get(cp, (chr(cp), 0))
        cov, ox, by, adv = r.render(text, idx)  # HI x resolution
        cov = np.pad(cov, HI)  # room for snapping the ink box to whole atlas pixels
        ox, by = ox + HI, by + HI
        ys, xs = np.where(cov > 0.02)
        if len(xs):
            x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        else:
            x0 = x1 = y0 = y1 = 0
        # snap the ink box to whole atlas pixels
        x0 -= x0 % HI; y0 -= y0 % HI
        x1 += -x1 % HI; y1 += -y1 % HI
        gw, gh = (x1 - x0) // HI, (y1 - y0) // HI
        metrics = {
            "m_Width": float(gw), "m_Height": float(gh),
            "m_HorizontalBearingX": (x0 - ox) / HI, "m_HorizontalBearingY": (by - y0) / HI,
            "m_HorizontalAdvance": adv / HI,
        }
        gid = next_gid
        next_gid += 1
        rect = {"m_X": 0, "m_Y": 0, "m_Width": gw, "m_Height": gh}
        if gw and gh:
            hp = pad * HI
            ink = np.zeros((gh * HI + 2 * hp, gw * HI + 2 * hp), np.float32)
            ink[hp:hp + gh * HI, hp:hp + gw * HI] = cov[y0:y1, x0:x1]
            sdf = sdf_from_coverage(ink, pad, gradient)[::-1]  # bottom-up
            # cell = ink box + padding on every side; the SDF image covers exactly the cell
            sx, sy = packer.place(sdf.shape[1], sdf.shape[0])
            atlas[sy:sy + sdf.shape[0], sx:sx + sdf.shape[1]] = sdf
            rect = {"m_X": int(sx + pad), "m_Y": int(sy + pad), "m_Width": gw, "m_Height": gh}
            fa["m_UsedGlyphRects"].append({"m_X": int(sx), "m_Y": int(sy), "m_Width": int(sdf.shape[1]), "m_Height": int(sdf.shape[0])})
        fa["m_GlyphTable"].append({"m_Index": gid, "m_Metrics": metrics, "m_GlyphRect": rect, "m_Scale": 1.0,
                                   "m_AtlasIndex": 0, "m_ClassDefinitionType": 0})
        fa["m_CharacterTable"].append({"m_ElementType": 1, "m_Unicode": cp, "m_GlyphIndex": gid, "m_Scale": 1.0})
        added.append(cp)

    glyph_render.SS = 4
    fa["m_AtlasHeight"] = newH
    fa["m_CreationSettings"]["atlasHeight"] = newH
    a8 = Image.fromarray((np.clip(atlas, 0, 1) * 255 + 0.5).astype(np.uint8)[::-1], "L")
    img = Image.merge("RGBA", (a8, a8, a8, a8))  # UnityPy encodes Alpha8 from the alpha channel
    return img, added
