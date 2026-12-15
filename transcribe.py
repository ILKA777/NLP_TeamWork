#!/usr/bin/env python3
"""Преобразование аудиосообщения в текст через faster-whisper."""

import argparse
import sys
from pathlib import Path

from faster_whisper import WhisperModel


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Распознать речь в аудиофайле и напечатать текст."
    )
    parser.add_argument(
        "audio",
        type=Path,
        help="Путь к файлу: .ogg, .mp3, .wav, .m4a и другие форматы, которые читает ffmpeg",
    )
    parser.add_argument(
        "--language",
        default="ru",
        help="Код языка, например ru или en. Пустая строка — определить автоматически",
    )
    parser.add_argument(
        "--model",
        default="small",
        help="Размер модели: tiny, base, small, medium, large-v3",
    )
    parser.add_argument("--device", default="cpu", help="cpu или cuda")
    parser.add_argument(
        "--compute-type",
        default="int8",
        help="Тип вычислений, для CPU обычно int8",
    )
    parser.add_argument(
        "--timestamps",
        action="store_true",
        help="Печатать каждый фрагмент с временными метками",
    )
    return parser.parse_args()


def transcribe(args: argparse.Namespace) -> str:
    audio = args.audio.expanduser().resolve()
    if not audio.is_file():
        raise FileNotFoundError(f"Файл не найден: {audio}")

    language = args.language or None
    model = WhisperModel(args.model, device=args.device, compute_type=args.compute_type)
    segments, info = model.transcribe(str(audio), language=language, beam_size=5)

    print(
        f"Язык: {info.language}, вероятность: {info.language_probability:.2f}",
        file=sys.stderr,
    )

    parts: list[str] = []
    for segment in segments:
        text = segment.text.strip()
        if not text:
            continue
        if args.timestamps:
            print(f"[{segment.start:6.1f}s -> {segment.end:6.1f}s] {text}")
        parts.append(text)

    return " ".join(parts)


def main() -> None:
    args = parse_args()
    try:
        text = transcribe(args)
    except FileNotFoundError as error:
        print(error, file=sys.stderr)
        raise SystemExit(1) from error

    if not args.timestamps:
        print(text)


if __name__ == "__main__":
    main()
