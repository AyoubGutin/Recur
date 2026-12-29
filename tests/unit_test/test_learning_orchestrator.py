""""""

import pytest
from backend.learning_orchestrator import Orchestrator
from unittest.mock import Mock
from backend.models.domain import Question, MarkResult
from uuid import UUID
from datetime import datetime, timedelta

MOCK_QUESTION = Question(
    question_id=UUID(int=202),
    concept_id=UUID(int=303),
    prompt='What is the simplest entity a language is concerned with?',
    code=(),
    answer=(
        'Primitive',
        'Primitive.',
    ),
    explanation='Primitive elements are the simplest entities a language is concerned with, providing the means of combination by which compound elements are built from simpler ones.',
    type='predict',
    options=('Primitive', 'Compound', 'Functions', 'Symbols'),
)

# Testing task creation


def test_task_creation():
    cls = Orchestrator(Mock())
    learner_id = 101
    task_id = 202
    start_time = '10:30'
    expected_attempt_id = 303
    cls.repository.log_task_attempt.return_value.id = 303

    # test the return is as expected
    assert cls.start_task(learner_id, task_id, start_time) == expected_attempt_id

    # test the call is as expectedf
    cls.repository.log_task_attempt.assert_called_once_with(
        learner_id, task_id, start_time
    )


# Testing recieving answer


@pytest.mark.parametrize(
    'answer, is_correct, explanation',
    [
        ('Wrong answer', False, MOCK_QUESTION.explanation),
        (MOCK_QUESTION.answer[0], True, None),
    ],
)
def test_receive_answer_unfinished(answer, is_correct, explanation):
    cls = Orchestrator(Mock())

    cls.repository.fetch_question.return_value = MOCK_QUESTION
    cls.repository.is_task_finished = lambda x: False
    cls.process_individual_bkt = Mock()

    t_attempt_id = 101
    question_id = MOCK_QUESTION.question_id  # 202
    learner_id = 303
    started_at = datetime.now()
    completed_at = started_at + timedelta(seconds=30)

    assert cls.receive_answer(
        t_attempt_id, question_id, learner_id, answer, started_at, completed_at
    ) == (
        MarkResult(
            question_id=question_id,
            question=MOCK_QUESTION.prompt,
            is_correct=is_correct,
            explanation=explanation,
        ),
        False,
    )

    cls.process_individual_bkt.assert_called_once_with(
        MOCK_QUESTION.concept_id, learner_id, False, t_attempt_id
    )
    cls.repository.update_question_attempt.assert_called_once_with(
        t_attempt_id, question_id, started_at, completed_at, False
    )


@pytest.mark.parametrize(
    'answer, is_correct, explanation',
    [
        ('Wrong answer', False, MOCK_QUESTION.explanation),
        (MOCK_QUESTION.answer[0], True, None),
    ],
)
def test_recieve_answer_finished(answer, is_correct, explanation):
    pass
