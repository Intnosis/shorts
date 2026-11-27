"""Report whether this computer is ready: python scripts/check_dependencies.py"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

try:
    from core.config import Settings
    from engine import diagnostics
except ImportError as error:
    sys.exit(f"Python packages are missing ({error.name}). Run: pip install -r requirements.txt")

checks = diagnostics.run_checks(Settings.load())
print(diagnostics.format_report(checks))
sys.exit(0 if diagnostics.all_required_ok(checks) else 1)
