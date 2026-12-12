"""UnityPy environment with typetrees generated from the IL2CPP binary (the build strips them).

Needs work/exefs/main.nso (or main.raw) from work/exefs_dump.py and the RomFS's global-metadata.dat.
"""
from pathlib import Path
import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "work" / "rom" / "Data"
UNITY_VERSION = "6000.0.28f1"
_gen = None


def generator():
    global _gen
    if _gen is None:
        # AssetsTools (the default backend) fails on every class of this build; AssetStudio works.
        g = TypeTreeGenerator(UNITY_VERSION, "AssetStudio")
        exe = ROOT / "work" / "exefs" / "main.nso"
        g.load_il2cpp(exe.read_bytes(), (DATA / "Managed" / "Metadata" / "global-metadata.dat").read_bytes())
        _gen = g
    return _gen


def load(*paths):
    env = UnityPy.load(*[str(p) for p in paths])
    env.typetree_generator = generator()
    return env
