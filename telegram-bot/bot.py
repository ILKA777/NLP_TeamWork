"""Telegram-бот: голосовое → текст + тема."""
import asyncio
import logging
import os
import time
from logging.handlers import RotatingFileHandler
from pathlib import Path

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message

from classifier import TopicClassifier
from transcriber import Transcriber

# Логирование
LOG_DIR = Path(__file__).parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")

console = logging.StreamHandler()
console.setFormatter(fmt)

file_handler = RotatingFileHandler(
    LOG_DIR / "bot.log",
    maxBytes=5 * 1024 * 1024,
    backupCount=5,
    encoding="utf-8",
)
file_handler.setFormatter(fmt)

root = logging.getLogger()
root.setLevel(logging.INFO)
root.addHandler(console)
root.addHandler(file_handler)

# шум aiogram
logging.getLogger("aiogram.event").setLevel(logging.WARNING)

log = logging.getLogger("bot")

# отдельный логгер для расшифровок + дублируем в консоль, чтобы видеть прогресс
trans_log = logging.getLogger("transcriptions")
trans_log.setLevel(logging.INFO)
trans_log.propagate = False

trans_handler = RotatingFileHandler(
    LOG_DIR / "transcriptions.log",
    maxBytes=5 * 1024 * 1024,
    backupCount=10,
    encoding="utf-8",
)
trans_handler.setFormatter(fmt)
trans_log.addHandler(trans_handler)
trans_log.addHandler(console)

# Конфиг
BOT_TOKEN = os.environ.get("BOT_TOKEN")
if not BOT_TOKEN:
    raise SystemExit("Не задана переменная окружения BOT_TOKEN")

MAX_TG_SIZE = 20 * 1024 * 1024
MAX_MSG_LEN = 4000

bot = Bot(BOT_TOKEN)
dp = Dispatcher()

log.info("Загружаю модель ASR…")
transcriber = Transcriber(language="ru")
log.info("ASR готова")

log.info("Загружаю классификатор тем…")
classifier = TopicClassifier()
log.info("Классификатор готов")

lock = asyncio.Lock()


# Хендлеры
@dp.message(CommandStart())
async def start(m: Message) -> None:
    await m.answer(
        "Пришли голосовое или аудио — верну расшифровку и определю тему."
    )


@dp.message(F.voice | F.audio)
async def on_audio(m: Message) -> None:
    media = m.voice or m.audio
    user = m.from_user
    kind = "voice" if m.voice else "audio"

    if media.file_size and media.file_size > MAX_TG_SIZE:
        await m.answer("Файл больше 20 МБ — Telegram Bot API не даёт скачать.")
        log.warning(
            "too_big user=%s id=%s size=%s",
            user.id, media.file_unique_id, media.file_size,
        )
        return

    status = await m.answer("⏳ Расшифровываю…")
    started = time.perf_counter()

    try:
        buf = await bot.download(media.file_id)
        data = buf.read()

        async with lock:
            text = await asyncio.to_thread(transcriber.transcribe_bytes, data)
            topic, score = await asyncio.to_thread(classifier.classify, text)

        elapsed = time.perf_counter() - started
        text = text.strip()

        trans_log.info(
            "user=%s username=%s kind=%s size=%dB dur=%.1fs topic=%s topic_score=%.2f text=%r",
            user.id, user.username or "-", kind, len(data), elapsed,
            topic, score, text,
        )

        body = text or "(речь не распознана)"
        header = f"🏷 Тема: {topic}\n\n"
        if len(header) + len(body) > MAX_MSG_LEN:
            body = body[: MAX_MSG_LEN - len(header) - 1] + "…"
        await status.edit_text(header + body)

    except Exception as exc:
        elapsed = time.perf_counter() - started
        log.exception(
            "transcribe_failed user=%s id=%s kind=%s after=%.1fs",
            user.id, media.file_unique_id, kind, elapsed,
        )
        await status.edit_text(f"❌ Ошибка: {exc}")


async def main() -> None:
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())