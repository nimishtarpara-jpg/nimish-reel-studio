from __future__ import annotations
import argparse
import shutil
import subprocess
import sys
from pathlib import Path
from .queue import next_pending, update_status
from .renderer import render_item
from .config import OUTPUT_DIR, FFMPEG


def doctor() -> int:
    print("Nimish Reel Studio system check")
    print(f"FFmpeg: {shutil.which(FFMPEG) or 'NOT FOUND'}")
    print(f"Output directory: {OUTPUT_DIR}")
    print(f"Python: {sys.version.split()[0]}")
    try:
        subprocess.run([FFMPEG, "-version"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("FFmpeg check: OK")
    except Exception as exc:
        print(f"FFmpeg check: FAILED ({exc})")
        return 2
    return 0


def generate_next() -> int:
    item = next_pending()
    if not item:
        print("No pending topics in content/queue.json. Add a new item with status 'pending'.")
        return 0
    try:
        result = render_item(item)
        update_status(item["id"], "rendered", str(result))
        if not item.get("voiceover_path"):
            print("WARNING: Render has no narration. Add a licensed local voiceover WAV/MP3 to voiceover_path.")
        print(f"Rendered: {result}")
        print("Status: rendered (not published)")
        return 0
    except Exception as exc:
        update_status(item["id"], "failed")
        print(f"Render failed: {exc}")
        return 1


def main() -> int:
    parser = argparse.ArgumentParser(prog="nimish-reel-studio")
    parser.add_argument("command", choices=["doctor", "generate-next"])
    args = parser.parse_args()
    return doctor() if args.command == "doctor" else generate_next()

if __name__ == "__main__":
    raise SystemExit(main())
