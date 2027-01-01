import sqlite3

import pytest
from seed_ids import IDS

from backend import repository
from backend.learning_orchestrator import Orchestrator

STARTED_AT = '2026-12-06T10:00:00.000000+00:00'
REVIEW_201 = [(IDS[501], '14'), (IDS[502], '3'), (IDS[503], '8')]
WRONG_203 = [(IDS[507], 'x'), (IDS[508], 'x'), (IDS[509], 'x')]


@pytest.fixture
def orchestrator(temp_connection):
    return Orchestrator(repository)


def answer_task(orchestrator, learner_id, task_id, answers):
    """Start a task, answers each (question_id, answer). Returns id and results"""
    t_attempt_id = orchestrator.start_task(learner_id, task_id)
    results = [
        orchestrator.receive_answer(
            t_attempt_id, question_id, learner_id, answer, STARTED_AT
        )
        for question_id, answer in answers
    ]
    return t_attempt_id, results


def queued_ids(orchestrator, learner_id):
    course_id = IDS[101]
    return [t.task_id for t in orchestrator.queue_tasks(course_id, learner_id)]


class TestAnswering:
    def test_completing_a_lesson(self, orchestrator):
        learner_id = IDS[1]
        task_id = IDS[301]
        t_attempt_id, results = answer_task(
            orchestrator, learner_id, task_id, [(IDS[501], ' 14 '), (IDS[502], '3')]
        )
        attempt = repository.fetch_task_attempts(learner_id, task_id)[0]
        last_question = repository.fetch_question_attempts(t_attempt_id)[-1]

        # Check marking for answers to questions
        assert [marking.is_correct for marking, _ in results] == [True, True]
        # check whether if a task has been finished for each result
        assert [finished for _, finished in results] == [False, True]
        # check the score and completed_at has been updated for the task attempt
        assert attempt['score'] == 2
        assert attempt['completed_at'] == last_question.completed_at
        # check the mastery has been updated correctly
        assert repository.fetch_mastery(learner_id, IDS[201]) == pytest.approx(0.873684)

    def test_correct_answer_propagates_to_prereqs(self, orchestrator):
        answer_task(orchestrator, IDS[1], IDS[310], [(IDS[510], '15')])

        expected = {204: 0.576471, 201: 0.440941, 202: 0.380706, 203: 0.2}
        for n, probability in expected.items():
            assert repository.fetch_mastery(IDS[1], IDS[n]) == pytest.approx(
                probability
            )

    def test_wrong_answer_explains_and_does_not_propagate(self, orchestrator):
        learner_id = IDS[1]
        _, results = answer_task(orchestrator, learner_id, IDS[310], [(IDS[510], '10')])
        marking, finished = results[0]

        assert marking.is_correct is False
        assert marking.explanation == (
            'The purchase exceeds 20, so the five-point reward is applied.'
        )
        assert finished is False
        assert repository.fetch_mastery(learner_id, IDS[204]) == pytest.approx(
            0.127273, abs=1e-6
        )
        assert repository.fetch_mastery(learner_id, IDS[201]) == 0.2

    def test_answering_twice_does_not_change_mastery(self, orchestrator):
        learner_id = IDS[1]
        t_attempt_id, _ = answer_task(
            orchestrator, learner_id, IDS[301], [(IDS[501], '14')]
        )
        before = repository.fetch_mastery(learner_id, IDS[201])

        with pytest.raises(sqlite3.IntegrityError):
            orchestrator.receive_answer(
                t_attempt_id, IDS[501], learner_id, '14', STARTED_AT
            )

        assert repository.fetch_mastery(learner_id, IDS[201]) == before


class TestQueue:
    def test_progression(self, orchestrator):
        learner_id = IDS[1]
        # 201, 202 have no prereqs. 201 unlocks more on its own.
        assert queued_ids(orchestrator, learner_id) == [IDS[301], IDS[304]]

        answer_task(
            orchestrator, learner_id, IDS[301], [(IDS[501], '14'), (IDS[502], '3')]
        )

        # 201 is now mastered, which unlocks 203 concept, which has a task 307.
        # 202 (304) comes first becuase mastering it unlocks 204
        assert queued_ids(orchestrator, learner_id) == [IDS[304], IDS[307]]

    def test_struggling_then_recovering(self, orchestrator):
        # struggling on 203, so only prerequisite is reviewed
        assert queued_ids(orchestrator, IDS[2]) == [IDS[302]]

        answer_task(
            orchestrator,
            IDS[2],
            IDS[308],
            [(IDS[507], '10'), (IDS[508], '3'), (IDS[509], '3')],
        )

        # 203 is mastered, which unlocks 205
        assert queued_ids(orchestrator, IDS[2]) == [IDS[313]]

    def test_recommended_review_ends_remediation(self, orchestrator):
        """learner 2 is stuck. seed data has them failing concept 203 three times in a row. prereq is concept 201

        302(task, review) - 201(concept, prereq of 203)
        308(task, review) - 203(concept stuck on)

        REVIEW_201 -> 302 passed
        WRONG_203 -> 308 fails

        """
        learner_id = IDS[2]
        assert queued_ids(orchestrator, learner_id) == [IDS[302]]

        answer_task(orchestrator, learner_id, IDS[302], REVIEW_201)

        assert queued_ids(orchestrator, learner_id) == [IDS[308]]

    def test_remediation_restarts_after_three_more_failures(self, orchestrator):
        learner_id = IDS[2]
        answer_task(orchestrator, learner_id, IDS[302], REVIEW_201)

        for expected in (IDS[308], IDS[308], IDS[302]):
            answer_task(orchestrator, learner_id, IDS[308], WRONG_203)
            assert queued_ids(orchestrator, learner_id) == [expected]
