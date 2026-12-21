"""Start a film: python new_project.py <folder>. Copies the template and reports what is missing on this machine."""
import importlib.util, json, pathlib, shutil, sys

src = pathlib.Path(__file__).resolve().parent.parent / "template"
if len(sys.argv) != 2: sys.exit(__doc__)
dst = pathlib.Path(sys.argv[1]).resolve()
if dst.exists() and any(dst.iterdir()): sys.exit(f"{dst} is not empty; choose another folder")
shutil.copytree(src, dst, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__", "renders", "index.html", "ui", "voice", "audio"))
name = dst.name.lower().replace(" ", "-")
(dst / "package.json").write_text(json.dumps({"name": name, "private": True, "type": "module"}, indent=2), encoding="utf-8")
(dst / "meta.json").write_text(json.dumps({"id": name, "name": name}, indent=2), encoding="utf-8")
missing = [p for p, m in (("fonttools", "fontTools"), ("brotli", "brotli"), ("pillow", "PIL"), ("numpy", "numpy"), ("soundfile", "soundfile"), ("playwright", "playwright")) if not importlib.util.find_spec(m)]
print("created", dst)
if missing: print("install:  python -m pip install", *missing)
if not importlib.util.find_spec("faster_whisper"): print("for real voices also:  python -m pip install faster-whisper")
for tool in ("ffmpeg", "npx"):
    if not shutil.which(tool): print("not on PATH:", tool)
