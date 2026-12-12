"""Build the user-facing release: dist/DKCR-HD-Arabic.zip

  uv run tools/build_mod.py        (first: makes dist/payload and the tested build)
  uv run tools/build_release.py

Creates a single-file Windows program (PyInstaller) containing the installer and the payload (Arabic text, Arabic
glyphs, layout nodes - our own content only), then zips it with the readme and licenses. No game data is included:
the program builds the mod from the user's own copy of the game.
"""
import hashlib
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
NAME = "DKCR-HD-Arabic"  # release file names; the Eden mod name is MOD_NAME in installer/install.py
EXTRAS = [
    ("docs/INSTALL.md", "README.md"),
    ("LICENSE", "LICENSE.txt"),
    ("fonts/BalooBhaijaan2-OFL.txt", "licenses/BalooBhaijaan2-OFL.txt"),
]


def main():
    payload = REPO / "dist" / "payload"
    man = json.loads((payload / "manifest.json").read_text(encoding="utf-8"))
    if "output" not in man:
        sys.exit("run tools/build_mod.py first")
    work = REPO / "work" / "pyinstaller"
    sep = ";" if sys.platform == "win32" else ":"
    cmd = [
        "uv", "run", "--with", "pyinstaller", "--", "pyinstaller", "--noconfirm", "--onefile", "--console",
        "--name", NAME,
        "--paths", str(REPO / "installer"),
        "--collect-all", "UnityPy", "--collect-all", "texture2ddecoder", "--collect-all", "fmod_toolkit", "--collect-all", "archspec",
        "--add-data", f"{payload}{sep}payload",
        "--distpath", str(work / "dist"), "--workpath", str(work / "build"), "--specpath", str(work),
        str(REPO / "installer/install.py"),
    ]
    print(">", " ".join(cmd))
    subprocess.run(cmd, check=True, cwd=REPO)
    exe = work / "dist" / (NAME + (".exe" if sys.platform == "win32" else ""))

    dist = REPO / "dist"
    out = dist / f"{NAME}.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(exe, f"{NAME}/{exe.name}")
        for src, dst in EXTRAS:
            z.write(REPO / src, f"{NAME}/{dst}")
    digest = hashlib.sha256(out.read_bytes()).hexdigest()
    (dist / f"{out.name}.sha256").write_text(f"{digest}  {out.name}\n")
    shutil.copy(exe, dist / exe.name)
    print(f"\n{out} ({out.stat().st_size // 1024} KB)\nsha256 {digest}")


if __name__ == "__main__":
    main()
