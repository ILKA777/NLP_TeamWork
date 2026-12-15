"""Препроцессинг для классификатора: чистка + лемматизация."""
import re

import pymorphy3

MAX_CHARS = 1200

_re_html  = re.compile(r"<[^>]+>")
_re_url   = re.compile(r"https?://\S+|www\.\S+")
_re_mail  = re.compile(r"\S+@\S+")
_re_nonal = re.compile(r"[^а-яa-z\s]")
_re_space = re.compile(r"\s+")

_MORPH = None
_LEMMA_CACHE: dict[str, str] = {}


def _get_morph() -> pymorphy3.MorphAnalyzer:
    global _MORPH
    if _MORPH is None:
        _MORPH = pymorphy3.MorphAnalyzer()
    return _MORPH


def _lemma(token: str) -> str:
    cached = _LEMMA_CACHE.get(token)
    if cached is not None:
        return cached
    lemma = _get_morph().parse(token)[0].normal_form
    _LEMMA_CACHE[token] = lemma
    return lemma


def clean_and_lemmatize(value: str | None) -> str:
    text = "" if value is None else str(value)
    if len(text) > MAX_CHARS:
        text = text[:MAX_CHARS]
    text = _re_html.sub(" ", text)
    text = _re_url.sub(" ", text)
    text = _re_mail.sub(" ", text)
    text = text.lower().replace("ё", "е")
    text = _re_nonal.sub(" ", text)
    text = _re_space.sub(" ", text).strip()
    if not text:
        return ""
    tokens = [_lemma(t) for t in text.split()]
    return " ".join(t for t in tokens if len(t) > 1)