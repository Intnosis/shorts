"""Download a Piper voice and its model card. Read the card's license before use.

    python scripts/download_voice_models.py en_US-lessac-medium
"""

import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.config import Settings  # noqa: E402

BASE = "https://huggingface.co/rhasspy/piper-voices/resolve/main"


def main() -> None:
    match = re.fullmatch(r"(([a-z]{2})_[A-Z]{2})-(\w+)-(x_low|low|medium|high)",
                         sys.argv[1] if len(sys.argv) == 2 else "")
    if not match:
        sys.exit(__doc__)
    locale, language, name, quality = match.groups()
    voice = match.group(0)
    folder = Settings.load().voices_dir()
    folder.mkdir(parents=True, exist_ok=True)
    remote = f"{BASE}/{language}/{locale}/{name}/{quality}"
    for filename, local in ((f"{voice}.onnx", f"{voice}.onnx"),
                            (f"{voice}.onnx.json", f"{voice}.onnx.json"),
                            ("MODEL_CARD", f"{voice}.MODEL_CARD.txt")):
        target = folder / local
        if target.exists():
            print(f"Already present: {target}")
            continue
        partial = target.with_name(target.name + ".part")
        print(f"Downloading {filename} ...")
        urllib.request.urlretrieve(f"{remote}/{filename}", partial)
        if partial.stat().st_size < 100:
            sys.exit(f"{filename} looks invalid; delete {partial} and try again.")
        partial.replace(target)
    print(f"Saved to {folder}\nLicense details: {folder / (voice + '.MODEL_CARD.txt')}")


if __name__ == "__main__":
    main()
