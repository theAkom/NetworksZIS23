# app/models.py
from dataclasses import dataclass
from typing import List, Optional


@dataclass(frozen=True)
class Option:
    text: str
    is_correct: bool
    explanation: str = ""

    @classmethod
    def from_dict(cls, data: dict) -> "Option":
        return cls(
            text=data["text"],
            is_correct=data["is_correct"],
            explanation=data.get("explanation", "")
        )


@dataclass(frozen=True)
class Question:
    question: str
    options: List[Option]

    @classmethod
    def from_dict(cls, data: dict) -> "Question":
        options_data = data.get("options", [])
        return cls(
            question=data["question"],
            options=[Option.from_dict(opt) for opt in options_data]
        )

    def __hash__(self):
        return hash((self.question, tuple(opt.text for opt in self.options)))

    def __eq__(self, other):
        if not isinstance(other, Question):
            return False
        return (
            self.question == other.question
            and [o.text for o in self.options] == [o.text for o in other.options]
        )

    def get_correct_option(self) -> Option:
        for opt in self.options:
            if opt.is_correct:
                return opt
        raise ValueError(f"В вопросе '{self.question}' не найден правильный ответ!")