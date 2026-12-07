from __future__ import annotations

import json
import re
import sys
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    version = (root / "VERSION").read_text(encoding="utf-8").strip()
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError(f"Invalid release version: {version}")
    destination = Path(sys.argv[1])
    destination.write_text(
        json.dumps({"appId": "find-that-text", "version": version}, indent=2) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
