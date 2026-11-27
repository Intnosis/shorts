"""Create .venv and install Python packages. Does not install system software."""

import os
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

if sys.version_info < (3, 11):  # noqa: UP036
    sys.exit("Python 3.11 or newer is required.")
environment = ROOT / ".venv"
if not environment.exists():
    venv.create(environment, with_pip=True)
python = environment / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
subprocess.run([str(python), "-m", "pip", "install", "-r", str(ROOT / "requirements.txt")],
               check=True)
subprocess.run([str(python), str(ROOT / "scripts" / "check_dependencies.py")], check=False)
