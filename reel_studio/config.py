from __future__ import annotations
import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

OUTPUT_DIR = (ROOT / os.getenv("REEL_OUTPUT_DIR", "output")).resolve()
QUEUE_FILE = ROOT / "content" / "queue.json"
WIDTH = int(os.getenv("REEL_WIDTH", "1080"))
HEIGHT = int(os.getenv("REEL_HEIGHT", "1920"))
FPS = int(os.getenv("REEL_FPS", "24"))
BRAND_NAME = os.getenv("REEL_BRAND_NAME", "NIMISH TARPARA | AI CREATOR")
PRIMARY = os.getenv("REEL_PRIMARY", "#07142C")
CYAN = os.getenv("REEL_CYAN", "#00D9F5")
PURPLE = os.getenv("REEL_PURPLE", "#773BEB")
FFMPEG = os.getenv("REEL_FFMPEG", "ffmpeg")
BACKGROUND_MUSIC = os.getenv("REEL_BACKGROUND_MUSIC", "").strip()

# Optional local Mithi v1 Flash TTS model (not required for silent rendering).
_mithi_dir = Path(os.getenv("MITHI_MODEL_DIR", "models/mithi-v1-flash")).expanduse()
MITHI_MODEL_DIR = _mithi_dir if _mithi_dir.is_absolute() else (ROOT / _mithi_dir).resolve()
MITHI_DEVICE = os.getenv("MITHI_DEVICE", "cpu").strip().lower()
MITHI_THREADS = max(1, int(os.getent("MITHI_THREADS", "2")))
