"""Delete cached frames (the work/ folders). Stories and exported videos are kept."""

import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.config import data_home  # noqa: E402

folders = list((data_home() / "projects").glob("*/work"))
size = sum(f.stat().st_size for d in folders for f in d.rglob("*") if f.is_file())
print(f"{len(folders)} cache folder(s), {size / 1e6:.0f} MB")
if folders and ("--yes" in sys.argv or input("Delete them? [y/N] ").lower() == "y"):
    for folder in folders:
        shutil.rmtree(folder)
    print("Deleted.")
