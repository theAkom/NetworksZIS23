# app/ui/main_window.py
import random
from enum import Enum
from PyQt5.QtWidgets import (
    QMainWindow, QLabel, QPushButton,
    QVBoxLayout, QWidget, QButtonGroup #QApplication
)
from PyQt5.QtCore import Qt
from functools import partial


class Mode(Enum):
    FULL = 0
    REVIEW = 1
    FINISHED = 2


class QuizWindow(QMainWindow):
    def __init__(self, questions):
        super().__init__()
        self.questions_pool = list(questions)
        self.wrong_questions = []
        self.shown_questions = set()
        self.score = 0
        self.total_asked = 0
        self.current_question = None
        self.current_mode = Mode.FULL
        self.current_shuffled_correct_idx = None
        self.selected_option_idx = None
        self.setWindowTitle("Тест по Сетям и Телекоммуникациям")

        central = QWidget()
        self.setCentralWidget(central)

        self.layout = QVBoxLayout()

        # Прогресс
        self.progress_label = QLabel()
        self.progress_label.setAlignment(Qt.AlignCenter)
        self.progress_label.setStyleSheet("font-size: 14px; color: #555;")
        self.layout.addWidget(self.progress_label)

        # Вопрос
        self.question_label = QLabel()
        self.question_label.setWordWrap(True)
        self.question_label.setAlignment(Qt.AlignCenter)
        self.question_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        self.layout.addWidget(self.question_label)

        # Объяснение (автоматически появляется)
        self.explanation_label = QLabel()
        self.explanation_label.setWordWrap(True)
        self.explanation_label.setAlignment(Qt.AlignLeft)
        self.explanation_label.setStyleSheet("padding: 10px; background-color: #fff8cc; color: black; border: 1px solid #e0c000;")
        self.layout.addWidget(self.explanation_label)

        # Группа кнопок
        self.button_group = QButtonGroup(self)
        self.options_layout = QVBoxLayout()
        self.option_buttons = []

        self._btn_style = "text-align: left; padding: 10px; border: 1px solid #ccc; border-radius: 6px;"
        self._btn_correct_style = "background-color: #28a745; color: white; font-weight: bold; padding: 10px; border-radius: 6px;"
        self._btn_wrong_style = "background-color: #dc3545; color: white; font-weight: bold; padding: 10px; border-radius: 6px;"

        for i in range(4):
            btn = QPushButton(f"{'ABCDEF'[i]}) ")
            btn.setCheckable(True)
            btn.setStyleSheet(self._btn_style)
            btn.clicked.connect(partial(self.on_answer_selected, i))
            self.button_group.addButton(btn, i)
            self.options_layout.addWidget(btn)
            self.option_buttons.append(btn)

        self.layout.addLayout(self.options_layout)

        # Кнопка "Далее"
        self.next_btn = QPushButton("Выберите ответ...")
        self.next_btn.clicked.connect(self.next_question)
        self.next_btn.setEnabled(False)
        self.next_btn.setStyleSheet("padding: 8px; font-size: 14px; font-weight: bold;")
        self.layout.addWidget(self.next_btn)

        central.setLayout(self.layout)

        self.load_question()

    def load_question(self):
        self._pick_next_question()
        if not self.current_question:
            return

        q = self.current_question
        self.question_label.setText(f"{q.question}")
        self.total_asked += 1

        # Сброс состояния
        self.selected_option_idx = None
        self.explanation_label.hide()
        self.explanation_label.setText("")

        # Перемешивание вариантов
        indexed_options = list(enumerate(q.options))
        random.shuffle(indexed_options)

        # Находим правильный вариант
        correct_original_idx = next(i for i, (orig_i, opt) in enumerate(indexed_options) if opt.is_correct)
        self.current_shuffled_correct_idx = correct_original_idx

        # Обновляем кнопки
        for i, (orig_i, opt) in enumerate(indexed_options):
            btn = self.option_buttons[i]
            btn.setText(f"{'ABCDEF'[i]}) {opt.text}")
            btn.setCheckable(True)
            btn.setChecked(False)
            btn.setStyleSheet(self._btn_style)

        # Прогресс
        new_count = len([q for q in self.questions_pool if q not in self.shown_questions])
        wrong_count = len(self.wrong_questions)
        total_expected = len(self.questions_pool) + wrong_count
        self.progress_label.setText(
            f"Режим: {'Новые' if self.current_mode == Mode.FULL else 'Повтор'} | "
            f"Вопрос {self.total_asked} из примерно {total_expected}"
        )

        self.next_btn.setText("Выберите ответ...")
        self.next_btn.setEnabled(False)

    def _pick_next_question(self):
        if self.current_mode == Mode.FULL:
            available = [q for q in self.questions_pool if q not in self.shown_questions]
            if not available:
                if self.wrong_questions:
                    self.current_mode = Mode.REVIEW
                    self._pick_next_question()
                else:
                    self.show_final_result()
                    self.current_question = None
                return
            self.current_question = random.choice(available)
            self.shown_questions.add(self.current_question)
            return
        elif self.current_mode == Mode.REVIEW:
            if self.wrong_questions:
                self.current_question = random.choice(self.wrong_questions)
                self.wrong_questions = [
                    q for q in self.wrong_questions if q != self.current_question
                ]
            else:
                self.show_final_result()
                self.current_question = None
            return
        else:
            self.current_question = None

    def on_answer_selected(self, selected_idx):
        if self.current_question is None:
            return

        self.selected_option_idx = selected_idx
        selected_option = self.current_question.options[selected_idx]
        correct_option = self.current_question.get_correct_option()

        # Подсветка выбранного
        if selected_option.is_correct:
            self.option_buttons[selected_idx].setStyleSheet(self._btn_correct_style)
            self.score += 1
            if self.current_question in self.wrong_questions:
                self.wrong_questions = [
                    q for q in self.wrong_questions if q != self.current_question
                ]
        else:
            self.option_buttons[selected_idx].setStyleSheet(self._btn_wrong_style)
            if self.current_question not in self.wrong_questions:
                self.wrong_questions.append(self.current_question)
            # Подсветить правильный
            self.option_buttons[self.current_shuffled_correct_idx].setStyleSheet(self._btn_correct_style)

        # Блокировка кнопок
        for btn in self.option_buttons:
            btn.setCheckable(False)

        # 🚀 Автоматически показываем объяснение
        explanation_text = ""
        if selected_option.explanation:
            explanation_text += f"<b>💡 Ваш ответ:</b> {selected_option.text}\n\n{selected_option.explanation}"
        else:
            explanation_text += f"<b>💡 Ваш ответ:</b> {selected_option.text}\n\n(Описание отсутствует)"

        if not selected_option.is_correct and correct_option.explanation:
            explanation_text += f"\n\n<b>✅ Правильный ответ:</b> {correct_option.text}\n\n{correct_option.explanation}"

        self.explanation_label.setText(explanation_text)
        self.explanation_label.show()

        # Активируем кнопку "Далее"
        self.next_btn.setText("Далее ➡️")
        self.next_btn.setEnabled(True)

    def next_question(self):
        self.load_question()

    def show_final_result(self):
        total_unique = len(self.questions_pool)
        self.question_label.setText(
            f"<b>✅ Тест завершён!</b><br>Ваш результат: {self.score} из {total_unique}"
        )
        self.progress_label.setText("")
        for btn in self.option_buttons:
            btn.hide()
        self.explanation_label.hide()
        self.next_btn.setText("Перезапустить")
        self.next_btn.show()
        self.next_btn.clicked.disconnect()
        self.next_btn.clicked.connect(self.restart)

    def restart(self):
        self.wrong_questions.clear()
        self.shown_questions.clear()
        self.total_asked = 0
        self.score = 0
        self.current_question = None
        self.current_shuffled_correct_idx = None
        self.selected_option_idx = None
        self.current_mode = Mode.FULL

        self.next_btn.clicked.disconnect()
        self.next_btn.clicked.connect(self.next_question)
        self.next_btn.setText("Выберите ответ...")
        self.next_btn.show()
        for btn in self.option_buttons:
            btn.show()
            btn.setCheckable(True)
            btn.setStyleSheet(self._btn_style)

        self.load_question()