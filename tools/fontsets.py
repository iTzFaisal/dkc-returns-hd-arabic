"""Read LocalizationTargetFontSet objects (resources.assets): m_languangeFontSets is a [SerializeReference] list.

Layout after m_Name: int n, n x rid; registry: int version, int count, count x {rid, class, ns, asm,
  int FontLanguage, PPtr FontAsset, PPtr FontMaterial, PPtr ShadowFontMaterial}.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "installer"))
from locdb import Reader


def parse_fontset(raw):
    r = Reader(raw)
    r.raw(28); name = r.s()
    rids = [r.i64() for _ in range(r.i32())]
    r.i32()
    sets = {}
    for _ in range(r.i32()):
        rid = r.i64(); cls = r.s(); r.s(); r.s()
        if not cls:
            continue
        lang = r.i32()
        ptrs = [(r.i32(), r.i64()) for _ in range(3)]
        sets[rid] = (lang, *ptrs)
    assert r.p == len(raw), (name, r.p, len(raw))
    return name, [sets[x] for x in rids if x in sets]


if __name__ == "__main__":
    import UnityPy
    sys.stdout.reconfigure(encoding="utf-8")
    env = UnityPy.load(str(Path(__file__).resolve().parent.parent / "work/rom/Data/resources.assets"))
    names = {}
    for o in env.objects:
        if o.type.name in ("MonoBehaviour", "Material"):
            try:
                names[o.path_id] = o.read(check_read=False).m_Name
            except Exception:
                pass
    for o in env.objects:
        if 22816 <= o.path_id <= 22827:
            name, sets = parse_fontset(o.get_raw_data())
            print(name)
            for lang, fa, fm, sm in sets:
                print(f"   group {lang}: font {fa[1]} {names.get(fa[1], fa)!r}  mat {names.get(fm[1], fm)!r}  shadow {names.get(sm[1], sm)!r}")
