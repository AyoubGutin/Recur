"""
Module responsible for holding the marking system.

Structure of module:

- Retrieve a question object
- Retrieve the learners answer to said question
- Compare answer with associated answer.
- If correct, return True
- Otherwise, return False, prompting an explanation signal

Decouples the marking from the databbase and endpoints.
"""

from collections.abc import Callable
from uuid import UUID

from backend.exceptions import EntityNotFoundError
from backend.models.domain import MarkResult, Question
from backend.utils import parse_as_lower, parse_whitespace


def _compare_answers(q_answer: tuple[str, ...], l_answer: str) -> bool:
    """Compares answers to questions using a rule-based deterministic engine

    Normalises the answers, to stop casing or whitespace affecting comparisons.
    This doesn't handle distinct but valid answers, so accepted_answers solves that

    Parameters
    ----------
    q_answer : tuple[str, ...]
        A tuple of all the questions allowed answers
    l_answer : str
        The learners answer

    Returns
    -------
    bool
        Returns True if answer is correct, False if not.

    """

    def normalise_answers(answer: str):
        return parse_as_lower(parse_whitespace(answer))

    given_answer = normalise_answers(l_answer)

    for accepted_answer in q_answer:
        if given_answer == normalise_answers(accepted_answer):
            return True
    return False


def mark_answer(
    question_id: UUID, answer: str, fetch_question: Callable[[UUID], Question | None]
) -> MarkResult:
    """Marks a given answer: sends a payload of the marking

    Parameters
    ----------
    question_id : UUID
        The id of the question, corresponding to the database ID
    answer : str
        The learner's answer
    fetch_question : Callable[[UUID], Question]
        A function that fetches the question from a store.

    Returns
    -------
    MarkResult
        The payload of the marking.
    """

    question = fetch_question(question_id)
    if not question:
        raise EntityNotFoundError(question_id, 'Question')
    res = _compare_answers(question.answer, answer)

    return MarkResult(
        question_id=question_id,
        question=question.question,
        is_correct=res,
        explanation=None if res else question.explanation,
    )
