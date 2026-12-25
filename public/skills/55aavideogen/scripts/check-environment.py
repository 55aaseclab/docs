#!/usr/bin/env python3
"""Check the renderer and the media services needed for this video."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--speech", type=Path, metavar="SPEAK_PY",
                        help="Check the installed 55aatts client for new narration")
    parser.add_argument("--image", type=Path, metavar="IMAGE_REQUEST_PY",
                        help="Check the installed 55aaimagegen client for new images")
    args = parser.parse_args()
    hosted = (os.environ.get("AA55_API_KEY") == "paseo-local"
              and os.environ.get("AA55_GATEWAY_BASE_URL") == "http://127.0.0.1:6769")
    environment = "hosted Paseo workspace" if hosted else "standalone"
    print(f"Video environment: {environment}.", flush=True)
    if sys.version_info < (3, 9):
        parser.exit(1, "Use Python 3.9 or later.\n")

    required = ["hyperframes", "ffmpeg", "ffprobe"]
    if hosted:
        required.append("55aa-video-assets")
    missing = [name for name in required if not shutil.which(name)]
    if missing:
        parser.exit(1, f"Missing video tools: {', '.join(missing)}.\n")
    for command in ("hyperframes", "ffmpeg", "ffprobe"):
        option = "--version" if command == "hyperframes" else "-version"
        try:
            result = subprocess.run([command, option], stdout=subprocess.DEVNULL,
                                    stderr=subprocess.DEVNULL, timeout=15, check=False)
        except (OSError, subprocess.TimeoutExpired):
            parser.exit(1, f"Could not start {command}.\n")
        if result.returncode:
            parser.exit(1, f"The {command} version check failed.\n")

    for skill, script in (("55aatts", args.speech), ("55aaimagegen", args.image)):
        if script is None:
            continue
        if not script.is_file():
            parser.exit(1, f"Locate or install the {skill} client and rerun the check.\n")
        result = subprocess.run([sys.executable, str(script.resolve()), "--check"], check=False)
        if result.returncode:
            parser.exit(1, f"{skill} is unavailable for the requested media generation.\n")
    print("Requested video environment checks passed.")


if __name__ == "__main__":
    main()
