"""
The learning orchestrator class depends on repository, so stand-ins (mocks) are used.
Mock accepts any method call and feeds in fake, supplied answers, and tracks what was called.

For example, orchestrator.repository.fetch_question.return_value = MOCK_QUESTION, feeds in the mock question
when repository.fetch_question is called.

The functions being mocked work with a database, so that will be separated separetly, as the correctness of it
cannot be verified with these unit tests below.

queue_tasks is not tested, as there is no logic in it, its just passing results from one function to another.
"""

from datetime import datetime, timedelta
from unittest.mock import Mock, call
from uuid import UUID, uuid4

import pytest

from backend.learning_orchestrator import Orchestrator
from backend.models.domain import BKTParams, MarkResult, Question, QuestionAttempt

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
        else:
            orchestrator.finalise_task.assert_not_called()

        orchestrator.repository.is_task_finished.assert_called_once_with(t_attempt_id)


class TestProcessIndividualBKT:
    """
    1. Prior fallback: fetch_mastery returns Float vs None
    2. Merge and persist: verify the masteries are merged and the update mastery function is called for each one

    The function being tested imports module level functions which the values of them are passed onto other module level functions.
    The individual functions have been tested already, so monkeypatching will be used so the arrange is kept short and less complex,
    otherwise I would ned to stub valid DAG, match exact floats etc.
    """

    @pytest.mark.parametrize('p_prior, expected_prior', [(0.3, 0.3), (None, 0.2)])
    def test_prior_branch_returns_float(
        self, monkeypatch, orchestrator, p_prior, expected_prior
    ):
        # Arrange
        concept_id = 101
        learner_id = 202
        is_correct = True
        t_attempt_id = 303
        bkt_params = BKTParams(0.2, 0.2, 0.1, 0.25)

        orchestrator.repository.fetch_bkt_params.return_value = bkt_params
        orchestrator.repository.fetch_mastery.return_value = p_prior

        p_posterior_mock = Mock(return_value=0.4)
        monkeypatch.setattr(
            'backend.learning_orchestrator.bkt_update', p_posterior_mock
        )
        monkeypatch.setattr(
            'backend.learning_orchestrator.topological_sort', Mock(return_value={})
        )
        monkeypatch.setattr(
            'backend.learning_orchestrator.propagate', Mock(return_value={})
        )

        # Act
        _ = orchestrator.process_individual_bkt(
            concept_id, learner_id, is_correct, t_attempt_id
        )

        # Assert
        p_posterior_mock.assert_called_once_with(expected_prior, bkt_params, is_correct)

    def test_merges_masteries(self, monkeypatch, orchestrator):
        # Arrange
        concept_id = 101
        learner_id = 202
        is_correct = True
        t_attempt_id = 303

        p_prior = 0.3
        p_posterior = 0.4
        updated_prior = {concept_id: p_posterior}
        ancestor_priors = {404: 0.2, 505: 0.3, 606: 0.4}
        p_posterior_mock = Mock(return_value=p_posterior)
        ancestor_priors_mock = Mock(return_value=ancestor_priors)
        expected_masteries = updated_prior | ancestor_priors

        orchestrator.repository.fetch_mastery.return_value = p_prior

        monkeypatch.setattr(
            'backend.learning_orchestrator.bkt_update', p_posterior_mock
        )
        monkeypatch.setattr(
            'backend.learning_orchestrator.topological_sort', Mock(return_value={})
        )
        monkeypatch.setattr(
            'backend.learning_orchestrator.propagate', ancestor_priors_mock
        )

        # Act
        masteries = orchestrator.process_individual_bkt(
            concept_id, learner_id, is_correct, t_attempt_id
        )

        # Assert
        assert masteries == expected_masteries
        orchestrator.repository.update_mastery.assert_has_calls(
            [
                call(learner_id, c, t_attempt_id, p)
                for c, p in expected_masteries.items()
            ],
            any_order=True,
        )
        assert orchestrator.repository.update_mastery.call_count == len(
            expected_masteries
        )


class TestFinaliseTask:
    def test_update_task_attempt(self, orchestrator):
        # Arrange
        t_attempt_id = UUID(int=101)
        t1 = datetime(2026, 1, 1, 10, 0, 0)
        t2 = datetime(2026, 1, 1, 10, 1, 0)
        t3 = datetime(2026, 1, 1, 10, 2, 0)
        score = 2
        question_attempts = [
            QuestionAttempt(
                q_attempt_id=uuid4(),
                t_attempt_id=t_attempt_id,
                question_id=uuid4(),
                started_at=datetime.now(),
                completed_at=t1,
                is_correct=True,
            ),
            QuestionAttempt(
                q_attempt_id=uuid4(),
                t_attempt_id=t_attempt_id,
                question_id=uuid4(),
                started_at=datetime.now(),
                completed_at=t2,
                is_correct=True,
            ),
            QuestionAttempt(
                q_attempt_id=uuid4(),
                t_attempt_id=t_attempt_id,
                question_id=uuid4(),
                started_at=datetime.now(),
                completed_at=t3,
                is_correct=False,
            ),
        ]

        orchestrator.repository.fetch_question_attempts.return_value = question_attempts
        orchestrator.repository.update_task_attempt.return_value = None

        # Act
        orchestrator.finalise_task(t_attempt_id)

        # Assert
        orchestrator.repository.fetch_question_attempts.assert_called_once_with(
            t_attempt_id
        )
        orchestrator.repository.update_task_attempt.assert_called_once_with(
            t_attempt_id, completed_at=question_attempts[-1].completed_at, score=score
        )
