"""fonts/charset.txt: every character translators may use = the Latin set of the smallest English font
(IndyNormal smallText, read from the dump) + basic Arabic letters, Arabic punctuation, tanween fath (dropped by the
build), U+3000 (ideographic space used after button icons)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "installer"))
import unityenv  # noqa: E402

env = unityenv.load(unityenv.DATA / "resources.assets")
fa = next(o for o in env.objects if o.path_id == 22844).read_typetree()
chars = {chr(c["m_Unicode"]) for c in fa["m_CharacterTable"]}
chars |= {chr(c) for c in range(0x0621, 0x063B)} | {chr(c) for c in range(0x0641, 0x064B)}
chars |= set("،؛؟ً") | {" ", "　", "\n"}
out = Path(__file__).resolve().parent.parent / "fonts" / "charset.txt"
out.write_text("".join(sorted(chars)), encoding="utf-8")
print(len(chars), "characters ->", out)
