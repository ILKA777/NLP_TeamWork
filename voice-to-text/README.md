# voice-to-text

Локальное распознавание голосовых сообщений в текст. Аудио не отправляется в облако: модель Whisper работает на вашем компьютере через [faster-whisper](https://github.com/SYSTRAN/faster-whisper).

Поддерживаются `.ogg` из Telegram и WhatsApp, а также `.mp3`, `.wav`, `.m4a` и другие форматы, которые умеет читать ffmpeg.

## Установка

Нужны Python 3.10+ и ffmpeg.

```bash
brew install ffmpeg
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

При первом запуске модель скачается сама (для `small` это около 500 МБ) в кэш Hugging Face.

## Запуск

```bash
python transcribe.py voice.ogg
```

Текст печатается в stdout, язык и его вероятность — в stderr.

```bash
python transcribe.py voice.ogg --timestamps
python transcribe.py voice.ogg --language en --model base
python transcribe.py voice.ogg --language ""
```

`--language ""` отключает фиксированный русский и даёт модели определить язык самой.

Размеры модели: `tiny`, `base`, `small`, `medium`, `large-v3`. Для русских голосовых обычно хватает `small`.
