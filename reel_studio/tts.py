"""Optional local Mithi v1 Flash text-to-speech adapter.

The upstream public API is documented by Oomni as:
    from mithi_tts import Mithi
    tts = Mithi(model_dir, device="cpu")
    audio = tts.synthesize(text, lang="hi", voice="satvik")
    tts.save(audio, "speech.wav")

Mithi itself is not installed as a core dependency. Install it using
scripts/install_mithi.ps1 on Windows, or follow the upstream model card.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from .config import MITHI_DEVICE, MITHI_MODEL_DIR, MITHI_THREADS

SUPPORTED_LANGUAGES = ("hi", "en", "bn", "gu", "kn", "ml", "mr", "or", "pa", "ta", "te")
SUPPORTED_VOICES = ("satvik", "charvi")


@lru_cache(maxsize=1)
def _load_model(model_dir: str, device: str, threads: int):
    """Load Mithi once per process; importing torch stays optional."""
    try:
        import torch
        from mithi_tts import Mithi
    except ImportError as exc:
        raise RuntimeError(
            "Mithi dependencies are not installed. Run "
            "scripts\\install_mithi.ps1 or follow the Mithi model card."
        ) from exc

    torch.set_num_threads(max(1, int(threads)))
    return Mithi(model_dir, device=device)


def synthesize_text(
    text: str,
    out_path: str | Path,
    *,
    lang: str,
    voice: str = "satvik",
    model_dir: str | Path | None = None,
    device: str | None = None,
    threads: int | None = None,
) -> Path:
    """Synthesize speech into a 24 kHz WAV using a local Mithi model folder."""
    clean_text = str(text).strip()
    if not clean_text:
        raise ValueError("TTS text must not be empty")
    lang = str(lang.strip().lower()
    voice = str(voice).strip().lower()
    if lang not in SUPPORTED_LANGUAGES:
        raise ValueError(f"Unsupported language '{lang}'. Choose from: {', '.join(SUPPORTED_LANGUAGES)}")
    if voice not in SUPPORTED_VOICES:
        raise ValueError(f"Unsupported voice '{voice}'. Choose from: {', '.join(SUPPORTED_VOICES)}")

    resolved_model_dir = Path(model_dir or MITHI_MODEL_DIR).expanduse().resolve()
    if not resolved_model_dir.is_dir():
        raise FileNotFoundError(
            f"Mithi model folder not found: {resolved_model_dir}. "
            "Download Oomni/mithi-v1-flash first."
        )

    selected_device = str(device or MITHI_DEVICE)
    selected_threads = max(1, int(threads if threads is None else MITHI_THREADS))
    model = _load_model(str(resolved_model_dir), selected_device, selected_threads)

    destination = Path(out_path).expanduse().resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    audio = model.synthesize(clean_text, lang=lang, voice=voice)
    model.save(audio, str(destination))
    if not destination.is_file() or destination.stat().st_size <= 44:
        raise RuntimeError("Mithi did not create a valid WAV output")
    return destination
