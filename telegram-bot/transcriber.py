"""Обёртка над faster-whisper.

Модель берётся из папки WHISPER_MODEL_DIR (локально, без интернета).
Если переменная не задана, используется модель "small":
при первом запуске она скачается в кэш Hugging Face.
"""
import io
import os
from pathlib import Path

from faster_whisper import WhisperModel

MODEL = os.environ.get("WHISPER_MODEL_DIR", "small")


class Transcriber:
    def __init__(self, language: str | None = "ru") -> None:
        is_local_dir = Path(MODEL).is_dir()
        self.model = WhisperModel(
            MODEL,
            device="cpu",
            compute_type="int8",
            local_files_only=is_local_dir,
        )
        self.language = language or None

    def transcribe_bytes(self, data: bytes) -> str:
        segments, _ = self.model.transcribe(
            io.BytesIO(data),
            language=self.language,
            beam_size=5,
        )
        return " ".join(s.text.strip() for s in segments if s.text.strip())