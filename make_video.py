"""script.txt -> build/video.mp4. Run with the project's Python:

    .\\.venv\\Scripts\\python.exe make_video.py
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

for step in ("voice", "lipsync", "render"):
    print(f"--- {step} ---", flush=True)
    subprocess.run([sys.executable, "-W", "ignore", str(ROOT / "pipeline" / f"{step}.py")], check=True)
