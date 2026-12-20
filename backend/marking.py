"""
Module responsible for holding the marking system

Structure of module:

- Retrieve a question object, representing the table
- Retrieve the learners answer to said question
- Compare answer with associated answer.
- If correct, return True
- Otherwise, return False, prompting an explanation signal
"""

from models.domain import Question, QuestionType
from utils import *


def compare_answers(q_answer: tuple[str, ...], l_answer: str) -> bool:
    """Compares answers to questions using a rule-based deterministic engine"""

    def normalise_answers(answer: str):
        return parse_as_lower(parse_whitespace(answer))

    given_answer = normalise_answers(l_answer)

    for accepted_answer in q_answer:
        if given_answer == normalise_answers(accepted_answer):
            return True
    return False
