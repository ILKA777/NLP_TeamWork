"""Классификатор тематики на TF-IDF + LinearSVC (обучен на lenta-ru-news)."""
import logging
import os
from pathlib import Path

import joblib
import numpy as np

from preprocess import clean_and_lemmatize, _lemma

log = logging.getLogger("classifier")

# Папка с features.joblib и classifier.joblib.
# Путь можно задать переменной окружения TOPIC_CLF_DIR.
MODEL_DIR = Path(
    os.environ.get("TOPIC_CLF_DIR")
    or Path(__file__).resolve().parent / "models" / "topic_clf"
)


def _softmax(z: np.ndarray) -> np.ndarray:
    z = z - z.max(axis=-1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=-1, keepdims=True)


class TopicClassifier:
    def __init__(self, model_dir: Path = MODEL_DIR) -> None:
        model_dir = Path(model_dir)
        if not model_dir.is_dir():
            raise FileNotFoundError(
                f"Папка с моделью не найдена: {model_dir}. "
                "Положите туда features.joblib и classifier.joblib "
                "или задайте TOPIC_CLF_DIR (см. README)."
            )

        log.info("Загружаю TF-IDF векторизатор…")
        self.features = joblib.load(model_dir / "features.joblib")
        log.info("Загружаю классификатор…")
        self.model = joblib.load(model_dir / "classifier.joblib")
        self.classes = list(self.model.classes_)

        # прогреваем pymorphy3, чтобы первый реальный запрос не ждал
        _lemma("тест")
        log.info("Темы: %s", self.classes)

    def classify(self, text: str) -> tuple[str, float]:
        """Возвращает (тема, уверенность). Пустой текст → ("—", 0.0)."""
        text = text.strip()
        if not text:
            return "—", 0.0

        clean = clean_and_lemmatize(text)
        if not clean:
            return "—", 0.0

        X = self.features.transform([clean])

        if hasattr(self.model, "predict_proba"):
            probs = self.model.predict_proba(X)[0]
        else:
            # LinearSVC: softmax над decision_function (не калиброванная вероятность, но для отображения в боте сойдёт)
            probs = _softmax(self.model.decision_function(X))[0]

        idx = int(np.argmax(probs))
        return self.classes[idx], float(probs[idx])