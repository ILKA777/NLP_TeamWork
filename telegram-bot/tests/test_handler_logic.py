import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import asyncio
from transcriber import Transcriber

# Тестовое голосовое лежит в samples/ в корне репозитория
SAMPLE = Path(__file__).resolve().parent.parent.parent / "samples" / "voice.ogg"

transcriber = Transcriber(language="ru")
lock = asyncio.Lock()

async def fake_handler(data: bytes) -> str:
    async with lock:
        return await asyncio.to_thread(transcriber.transcribe_bytes, data)

async def main():
    data = SAMPLE.read_bytes()
    text = await fake_handler(data)
    print(text)

    t = asyncio.gather(fake_handler(data), fake_handler(data))
    print("параллельно ок:", len(await t), "результатов")

asyncio.run(main())