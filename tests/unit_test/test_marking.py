from uuid import uuid4

import pytest

from backend.exceptions import EntityNotFoundError
from backend.marking import mark_answer
from backend.models.domain import MarkResult, Question

MOCK_QUESTION = Question(
    question_id=uuid4(),
    concept_id=uuid4(),
    prompt='What is the simplest entity a language is concerned with?',
    code=(),
    answer=(
        'Primitive',
        'Primitive.',
    ),
    explanation='Primitive elements are the simplest entities a language is concerned with, providing the means of combination by which compound elements are built from simpler ones.',
    type='predict',
    options=(
        (1, 'Primitive'),
        (2, 'Compound'),
        (3, 'Functions'),
        (4, 'Symbols'),
    ),
)


def test_marking_correct():
    user_answer_correct_1 = 'Primitive'
    user_answer_correct_2 = '      primitive '  # this shouldn't happen since user selects from options, but checking normalisation
    user_answer_correct_3 = 'primitive.'

    assert mark_answer(
        MOCK_QUESTION.question_id, user_answer_correct_1, MOCK_QUESTION
    ) == MarkResult(
        question_id=MOCK_QUESTION.question_id,
        question=MOCK_QUESTION.prompt,
        is_correct=True,
        explanation=None,
    )

    assert mark_answer(
        MOCK_QUESTION.question_id, user_answer_correct_2, MOCK_QUESTION
    ) == MarkResult(
        question_id=MOCK_QUESTION.question_id,
        question=MOCK_QUESTION.prompt,
        is_correct=True,
        explanation=None,
    )

    assert mark_answer(
        MOCK_QUESTION.question_id, user_answer_correct_3, MOCK_QUESTION
    ) == MarkResult(
        question_id=MOCK_QUESTION.question_id,
        question=MOCK_QUESTION.prompt,
        is_correct=True,
        explanation=None,
    )


def test_marking_incorrect():
    user_answer_incorrect = 'Compound'

    assert mark_answer(
        MOCK_QUESTION.question_id, user_answer_incorrect, MOCK_QUESTION
    ) == MarkResult(
        question_id=MOCK_QUESTION.question_id,
        question=MOCK_QUESTION.prompt,
        is_correct=False,
        explanation=MOCK_QUESTION.explanation,
    )


def test_marking_not_found():
    user_answer_incorrect = 'Compound'
    wrong_id = uuid4()

    with pytest.raises(EntityNotFoundError):
        mark_answer(wrong_id, user_answer_incorrect, None)
