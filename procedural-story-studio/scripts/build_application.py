"""Package the desktop app with PyInstaller (pip install pyinstaller).

Blender, FFmpeg and voice models are NOT bundled; users install them separately.
Build on each operating system you want to support.
"""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
command = [sys.executable, "-m", "PyInstaller", "--noconfirm", "--windowed",
           "--name", "ProceduralStoryStudio", "--paths", str(ROOT),
           "--distpath", str(ROOT / "dist"), "--workpath", str(ROOT / "build"),
           "--specpath", str(ROOT / "build")]
for folder in ("blender_scripts", "data"):
    command += ["--add-data", f"{ROOT / folder}{os.pathsep}{folder}"]
subprocess.run([*command, str(ROOT / "app" / "main.py")], check=True)
