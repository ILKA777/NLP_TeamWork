# samples

Пример для проверки распознавания речи без бота.

- `voice.ogg` — тестовое голосовое сообщение.
- `voice.txt` — его автоматическая расшифровка.

Расшифровку получают так (из корня репозитория):

```bash
python voice-to-text/transcribe.py samples/voice.ogg > samples/voice.txt
```

Тот же файл использует тест `telegram-bot/tests/test_handler_logic.py`.
