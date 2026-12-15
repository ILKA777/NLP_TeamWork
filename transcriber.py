"""Обёртка над faster-whisper с локальной моделью."""
import io
from pathlib import Path

from faster_whisper import WhisperModel

MODEL_DIR = Path(r"E:\NLP\models\faster-whisper-small")


class Transcriber:
    def __init__(self, language: str | None = "ru") -> None:
        if not MODEL_DIR.is_dir():
            raise FileNotFoundError(f"Папка с моделью не найдена: {MODEL_DIR}")
        self.model = WhisperModel(
            str(MODEL_DIR),
            device="cpu",
            compute_type="int8",
            local_files_only=True,
        )
        self.language = language or None

    def transcribe_bytes(self, data: bytes) -> str:
        segments, _ = self.model.transcribe(
            io.BytesIO(data),
            language=self.language,
            beam_size=5,
        )
        return " ".join(s.text.strip() for s in segments if s.text.strip())