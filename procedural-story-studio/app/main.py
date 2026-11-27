"""Start the desktop application: python -m app.main"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.application import run  # noqa: E402

if __name__ == "__main__":
    sys.exit(run())
