# app/main.py
import sys
import json
# import random
from pathlib import Path

from PyQt5.QtWidgets import QApplication

from app.models import Question
from app.ui.main_window import QuizWindow


def load_questions(path: str = "data/questions.json") -> list[Question]:
    full_path = Path(__file__).parent.parent / path
    with open(full_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Поддержка разных форматов
    if isinstance(data, list):
        return [Question.from_dict(q) for q in data]
    elif isinstance(data, dict) and "questions" in data:
        return [Question.from_dict(q) for q in data["questions"]]
    else:
        raise ValueError("Неверный формат JSON: expected list or {\"questions\": [...]}")

if __name__ == "__main__":
    app = QApplication(sys.argv)

    questions = load_questions()
    if not questions:
        print("Вопросы не загружены - выход.")
        sys.exit(1)
    window = QuizWindow(questions)
    window.resize(750, 600)
    window.show()

    sys.exit(app.exec_())