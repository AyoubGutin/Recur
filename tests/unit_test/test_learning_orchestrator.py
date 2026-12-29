"""
The learning orchestrator class depends on repository, so stand-ins (mocks) are used.
Mock accepts any method call and feeds in fake, supplied answers, and tracks what was called.

For example, orchestrator.repository.fetch_question.return_value = MOCK_QUESTION, feeds in the mock question
when repository.fetch_question is called.

The functions being mocked work with a database, so that will be separated separetly, as the correctness of it
cannot be verified with these unit tests below.
"""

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


@pytest.fixture
def orchestrator():
    return Orchestrator(Mock())


class TestStartTask:
    def test_logs_attempt_and_returns_id(self, orchestrator):
        # Arrange
        learner_id = 101
        task_id = 202
        start_time = '10:30'
        expected_attempt_id = 303
        orchestrator.repository.log_task_attempt.return_value.id = 303

        # Act
        result = orchestrator.start_task(learner_id, task_id, start_time)

        # Assert
        assert result == expected_attempt_id
        orchestrator.repository.log_task_attempt.assert_called_once_with(
            learner_id, task_id, start_time
        )


class TestReceiveAnswer:
    @pytest.mark.parametrize(
        'answer, is_correct, explanation',
        [
            ('Wrong answer', False, MOCK_QUESTION.explanation),
            (MOCK_QUESTION.answer[0], True, None),
        ],
    )
    def test_marks_and_records_answer(
        self, orchestrator, answer, is_correct, explanation
    ):
        # Arrange
        orchestrator.repository.fetch_question.return_value = MOCK_QUESTION
        orchestrator.repository.is_task_finished.return_value = False
        orchestrator.process_individual_bkt = Mock()
        t_attempt_id = 101
        question_id = MOCK_QUESTION.question_id  # 202
        learner_id = 303
        started_at = datetime.now()
        completed_at = started_at + timedelta(seconds=30)

        # Act
        result = orchestrator.receive_answer(
            t_attempt_id, question_id, learner_id, answer, started_at, completed_at
        )

        # Assert

        assert result == (
            MarkResult(
                question_id=question_id,
                question=MOCK_QUESTION.prompt,
                is_correct=is_correct,
                explanation=explanation,
            ),
            False,
        )

        orchestrator.repository.update_question_attempt.assert_called_once_with(
            t_attempt_id, question_id, started_at, completed_at, is_correct
        )

        orchestrator.repository.fetch_question.assert_called_once_with(question_id)

        orchestrator.process_individual_bkt.assert_called_once_with(
            MOCK_QUESTION.concept_id, learner_id, is_correct, t_attempt_id
        )

    @pytest.mark.parametrize('is_finished', [False, True])
    def test_finalises_task_only_when_finished(self, orchestrator, is_finished):
        # Arrange
        orchestrator.repository.fetch_question.return_value = MOCK_QUESTION
        orchestrator.repository.is_task_finished.return_value = is_finished
        orchestrator.process_individual_bkt = Mock()
        orchestrator.finalise_task = Mock()
        t_attempt_id = 101
        question_id = MOCK_QUESTION.question_id  # 202
        learner_id = 303
        started_at = datetime.now()
        answer = 'Wrong answer'
        completed_at = started_at + timedelta(seconds=30)

        # Act
        result = orchestrator.receive_answer(
            t_attempt_id, question_id, learner_id, answer, started_at, completed_at
        )

        # Assert
        assert result == (
            MarkResult(
                question_id=question_id,
                question=MOCK_QUESTION.prompt,
                is_correct=False,
                explanation=MOCK_QUESTION.explanation,
            ),
            is_finished,
        )

        if is_finished:
            orchestrator.finalise_task.assert_called_once_with(t_attempt_id)
