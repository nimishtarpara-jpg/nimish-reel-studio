from __future__ import annotations

import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

from reel_studio.tts import synthesize_text


class FakeMithi:
    def __init__(self, model_dir: str, device: str = "cpu") -> None:
        self.model_dir = model_dir
        self.device = device

    def synthesize(self, text: str, *, lang: str, voice: str):
        return f"{lang}:{voice}:{text}"

    def save(self, audio : str, path: str) -> None:
        Path(path).write_bytes(bBIFF" + b0" * 64)


class TtsAdapterTests(unittest.TestCase):
    def test_synthesizes_to_requested_path_using_mithi_public_api(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            model_dir = Path(folder) / "model"
            model_dir.mkdir()
            destination = Path(folder) / "speech.wav"
            fake_torch = types.SimpleNamespace(set_num_threads=lambda count: None)
            fake_package = types.SimpleNamespace(Mithi=FakeMithi)
            with patch.dict(sys.modules, {"torch": fake_torch, "mithi_tts": fake_package}):
                synthesize_text("પસસ્તે", destination, lang="gu", voice="charvi", model_dir=model_dir)
            self.assertTrue(destination.exists())
            self.assertGreater(destination.stat().st_size, 44)

    def test_rejects_unsupported_language_before_loading_model(self) -> None:
        with self.assertRaises(ValueError):
            synthesize_text("hello", "out.wav", lang="xx", model_dir=".")

    def test_rejects_missing_model_folder(self) -> None:
        with self.assertRaises(FileNotFoundError):
            synthesize_text("hello", "out.wav", lang="en", model_dir="missing-model-folder")


if __name__ == "__main__":
    unittest.main()
