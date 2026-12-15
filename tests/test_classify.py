import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from classifier import TopicClassifier

clf = TopicClassifier()

news = [
    "Сборная России выиграла матч со счётом 3:1",
    "Новый смартфон получил чип и обновлённую камеру",
    "Минфин сообщил о росте доходов бюджета",
    "На фестивале показали новый фильм режиссёра",
]
print("=== Новостные (ожидаем Спорт / Технологии / Новости / Развлечения) ===")
for t in news:
    topic, score = clf.classify(t)
    print(f"[{topic} {score:.2f}] {t}")

casual = [
    "Позвони маме и напомни про день рождения",
    "Купи хлеб и молоко по дороге домой",
    "Завтра созвон с командой в десять, надо подготовить отчёт",
    "У меня болит голова, записался к врачу на среду",
]
print("\n=== Бытовые (тут возможен мусор — это и есть проверка домена) ===")
for t in casual:
    topic, score = clf.classify(t)
    print(f"[{topic} {score:.2f}] {t}")