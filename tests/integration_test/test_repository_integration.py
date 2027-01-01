"""
Notes:

- fixture: test functions request dixtures they require by declaring them as arguments.

"""

import sqlite3
from pathlib import Path
from uuid import UUID

import pytest
from seed_ids import IDS

from backend import repository
from backend.exceptions import EntityNotFoundError
from backend.models.domain import (
    BKTParams,
    Concept,
    Course,
    Question,
    Task,
    TaskAttempt,
)

STARTED_AT = '2026-12-06T10:00:00.000000+00:00'
COMPLETED_AT = '2026-12-06T10:05:00.000000+00:00'


class TestMastery:
    @pytest.mark.parametrize(
        'learner_id, concept_id, expected',
        [
            (IDS[2], IDS[201], 0.932716),
            (IDS[1], IDS[201], 0.20),
        ],
    )
    def test_fetch_mastery(self, temp_connection, learner_id, concept_id, expected):
        """
        Test fetching a mastery from valid learner_id, concept_id, and a present record in mastery

        Test fetching a mastery from valid ids, and no present record in mastery, so falls back to the p_intial of concept
        """
        res = repository.fetch_mastery(learner_id, concept_id)

        assert res == pytest.approx(expected)

    def test_fetch_mastery_invalid(self, temp_connection):
        # Arrange
        valid_learner_id = IDS[2]
        invalid_concept_id = UUID(int=432)

        with pytest.raises(EntityNotFoundError):
            repository.fetch_mastery(valid_learner_id, invalid_concept_id)

    @pytest.mark.parametrize(
        'learner_id, concept_id, q_attempt_id, probability',
        [
            (IDS[2], IDS[205], IDS[814], 0.4),  # first mastery for a concept
            (IDS[2], IDS[201], IDS[814], 0.95),  # new mastery replacing old one
        ],
    )
    def test_log_mastery(
        self, temp_connection, learner_id, concept_id, q_attempt_id, probability
    ):
        mastery_id = repository.log_mastery(
            learner_id, concept_id, q_attempt_id, probability
        )
        latest_mastery = repository.fetch_mastery(learner_id, concept_id)

        assert mastery_id
        assert latest_mastery == pytest.approx(probability)

    def test_log_mastery_duplicate(self, temp_connection):
        with pytest.raises(sqlite3.IntegrityError):
            repository.log_mastery(IDS[2], IDS[201], IDS[801], 0.5)

    def test_log_mastery_unknown_concept(self, temp_connection):
        with pytest.raises(sqlite3.IntegrityError):
            repository.log_mastery(IDS[2], UUID(int=432211), IDS[814], 0.5)


class TestBKTParams:
    def test_fetch_bkt_params(self, temp_connection):
        concept_id = IDS[201]
        res = repository.fetch_bkt_params(concept_id)

        assert res == BKTParams(
            p_initial=0.2, p_transit=0.10, p_slip=0.10, p_guess=0.20
        )

    def test_fetch_params_invalid(self, temp_connection):
        concept_id = UUID(int=4902)
        with pytest.raises(EntityNotFoundError):
            repository.fetch_bkt_params(concept_id)


class TestQuestion:
    def test_fetch_question(self, temp_connection):
        question_id = IDS[510]

        res = repository.fetch_question(question_id)

        assert res == Question(
            question_id=question_id,
            concept_id=IDS[204],
            prompt='What is the final number of reward points?',
            code=(
                (1, 'Starting reward points — 10'),
                (2, 'Purchase amount — 25'),
                (3, 'Reward for purchases above 20'),
                (4, '    Add 5 points'),
            ),
            answer=('15',),
            explanation='The purchase exceeds 20, so the five-point reward is applied.',
            type='predict',
            options=((0, '10'), (1, '15'), (2, '25'), (3, '5')),
        )

    def test_fetch_question_multiple_answers(self, temp_connection):
        question_id = IDS[504]
        res = repository.fetch_question(question_id)

        assert set(res.answer) == {'True', 'Yes'}

    def test_fetch_question_no_options(self, temp_connection):
        question_id = IDS[502]

        res = repository.fetch_question(question_id)

        assert res.options == ()

    def test_fetch_question_invalid(self, temp_connection):
        question_id = UUID(int=3903)
        with pytest.raises(EntityNotFoundError):
            repository.fetch_question(question_id)


class TestDAG:
    @pytest.mark.parametrize('concept_id', [IDS[201], IDS[205]])
    def test_fetch_course_id(self, temp_connection, concept_id):
        assert repository.fetch_course_id(concept_id) == IDS[101]

    def test_fetch_course_id_invalid(self, temp_connection):
        concept_id = UUID(int=40302)
        with pytest.raises(EntityNotFoundError):
            repository.fetch_course_id(concept_id)

    def test_fetch_dag(self, temp_connection):
        dag = repository.fetch_dag(IDS[101])

        assert {c: set(prereqs) for c, prereqs in dag.items()} == {
            IDS[201]: set(),
            IDS[202]: set(),
            IDS[203]: {IDS[201]},
            IDS[204]: {IDS[201], IDS[202]},
            IDS[205]: {IDS[203], IDS[204]},
        }

    def test_fetch_dag_excludes_other_courses(self, temp_connection):
        course_id, concept_id = UUID(int=1), UUID(int=2)
        with repository.handle_connection() as con:
            con.execute(
                'INSERT INTO course (course_id, name) VALUES (?, ?)',
                (course_id, 'lorem ipsum'),
            )
            con.execute(
                'INSERT INTO concept (concept_id, course_id, name) VALUES (?, ?, ?)',
                (concept_id, course_id, 'lorem ipsum'),
            )

        assert repository.fetch_dag(course_id) == {concept_id: []}
        assert concept_id not in repository.fetch_dag(IDS[101])

    def test_fetch_dag_invalid(self, temp_connection):
        course_id = UUID(int=40302)
        with pytest.raises(EntityNotFoundError):
            repository.fetch_dag(course_id)


class TestStrength:
    @pytest.mark.parametrize(
        'concept_id, prereq_id, expected',
        [
            (IDS[204], IDS[201], 0.80),
            (IDS[204], IDS[202], 0.60),
            (IDS[203], IDS[201], 0.90),
        ],
    )
    def test_fetch_strength(self, temp_connection, concept_id, prereq_id, expected):
        assert repository.fetch_strength(concept_id, prereq_id) == expected

    @pytest.mark.parametrize(
        'concept_id, prereq_id',
        [
            (IDS[201], IDS[204]),  # reversed a valid pairing
            (IDS[205], IDS[201]),  # indirect relationship
            (UUID(int=2010), IDS[201]),  # unknown c
        ],
    )
    def test_fetch_strength_invalid(self, temp_connection, concept_id, prereq_id):
        with pytest.raises(EntityNotFoundError):
            repository.fetch_strength(concept_id, prereq_id)


class TestTask:
    @pytest.mark.parametrize(
        'concept_id, type, expected',
        [
            (IDS[201], None, {IDS[301], IDS[302], IDS[303]}),  # every type
            (IDS[201], 'review', {IDS[302]}),
            (IDS[203], 'review', {IDS[308]}),
            (IDS[201], 'diagnostic', set()),
            (UUID(int=4092), None, set()),
        ],
    )
    def test_fetch_all_tasks(self, temp_connection, concept_id, type, expected):
        """Tasks can be compared directly, even though selection is random because concepts have only one task of each type in seeded data"""
        tasks = repository.fetch_all_tasks(concept_id, type)

        assert {UUID(task['task_id']) for task in tasks} == expected

    def test_fetch_random_task(self, temp_connection):
        task_id = IDS[301]
        concept_id = IDS[201]
        type = 'lesson'
        assert repository.fetch_random_task(concept_id, type) == Task(
            task_id=task_id,
            type=type,
            name='Changing Values',
            description='Understand how operations change a stored value.',
            concept_id=(concept_id,),
        )

    @pytest.mark.parametrize(
        'concept_id, type',
        [
            (IDS[201], 'diagnostic'),
            (UUID(int=432), 'lesson'),
        ],
    )
    def test_fetch_random_task_invalid(self, temp_connection, concept_id, type):
        with pytest.raises(EntityNotFoundError):
            repository.fetch_random_task(concept_id, type)


class TestFetchById:
    def test_fetch_task(self, temp_connection):
        assert repository.fetch_task(IDS[301]) == Task(
            task_id=IDS[301],
            type='lesson',
            name='Changing Values',
            description='Understand how operations change a stored value.',
            concept_id=(IDS[201],),
        )

    def test_fetch_task_multiple_concepts(self, temp_connection):
        with repository.handle_connection() as con:
            con.execute(
                'INSERT INTO task_concepts (task_id, concept_id) VALUES (?, ?)',
                (IDS[301], IDS[202]),
            )

        assert repository.fetch_task(IDS[301]).concept_id == (IDS[201], IDS[202])

    @pytest.mark.parametrize('course_id', [None, IDS[101]])
    def test_fetch_courses(self, temp_connection, course_id):
        """Returns a list, whether fetching every course or just one"""
        courses = repository.fetch_courses(course_id)

        assert len(courses) == 1
        assert isinstance(courses[0], Course)
        assert courses[0].course_id == IDS[101]
        assert courses[0].name == 'Programming Foundations'

    def test_fetch_concept(self, temp_connection):
        assert repository.fetch_concept(IDS[201]) == Concept(
            concept_id=IDS[201],
            course_id=IDS[101],
            name='Tracing value updates',
            description='Determine a stored value after successive changes.',
        )

    def test_fetch_attempts(self, temp_connection):
        t_attempt_id = repository.log_task_attempt(IDS[1], IDS[301])
        q_attempt_id = repository.log_question_attempt(
            t_attempt_id, IDS[501], STARTED_AT, True
        )

        t_attempt = repository.fetch_task_attempt(t_attempt_id)
        assert t_attempt == TaskAttempt(
            t_attempt_id=t_attempt_id,
            learner_id=IDS[1],
            task_id=IDS[301],
            started_at=t_attempt.started_at,
            completed_at=None,
            score=None,
        )
        assert t_attempt.started_at
        assert repository.fetch_question_attempts(t_attempt_id) == [
            repository.fetch_question_attempt(q_attempt_id)
        ]

    def test_fetch_task_questions(self, temp_connection):
        questions = repository.fetch_task_questions(IDS[301])

        assert [q.question_id for q in questions] == [IDS[501], IDS[502]]

    def test_fetch_task_questions_follows_order_idx(self, temp_connection):
        """Move the first question to the end, so insertion and id order are both wrong"""
        with repository.handle_connection() as con:
            con.execute(
                'UPDATE task_questions SET order_idx = 99 WHERE task_id = ? AND question_id = ?',
                (IDS[301], IDS[501]),
            )

        questions = repository.fetch_task_questions(IDS[301])

        assert [q.question_id for q in questions] == [IDS[502], IDS[501]]

    @pytest.mark.parametrize(
        'fetch',
        [
            repository.fetch_task,
            repository.fetch_courses,
            repository.fetch_concept,
            repository.fetch_question,
            repository.fetch_task_attempt,
            repository.fetch_question_attempt,
        ],
    )
    def test_fetch_by_unknown_id(self, temp_connection, fetch):
        with pytest.raises(EntityNotFoundError):
            fetch(UUID(int=432))


class TestTaskAttempts:
    def test_log_task_attempts(self, temp_connection):
        t_attempt_id = repository.log_task_attempt(IDS[1], IDS[301])

        attempts = repository.fetch_task_attempts(IDS[1], IDS[301])

        assert len(attempts) == 1
        assert attempts[0].t_attempt_id == t_attempt_id
        assert attempts[0].started_at
        assert attempts[0].completed_at is None
        assert attempts[0].score is None

    @pytest.mark.parametrize(
        'learner_id, task_id',
        [
            (UUID(int=4323), IDS[301]),
            (IDS[1], UUID(int=4393)),
        ],
    )
    def test_log_task_attempt_invalid(self, temp_connection, learner_id, task_id):
        with pytest.raises(sqlite3.IntegrityError):
            repository.log_task_attempt(learner_id, task_id)


class TestQuestionAttempts:
    @pytest.mark.parametrize('is_correct', [True, False])
    def test_log_question_attempt(self, temp_connection, is_correct):
        t_attempt_id = repository.log_task_attempt(IDS[1], IDS[301])

        q_attempt_id = repository.log_question_attempt(
            t_attempt_id, IDS[501], STARTED_AT, is_correct
        )
        attempts = repository.fetch_question_attempts(t_attempt_id)

        assert len(attempts) == 1
        assert attempts[0].q_attempt_id == q_attempt_id
        assert attempts[0].t_attempt_id == t_attempt_id
        assert attempts[0].question_id == IDS[501]
        assert attempts[0].started_at == STARTED_AT
        assert attempts[0].completed_at
        assert attempts[0].is_correct is is_correct
        assert attempts[0].flagged is False

    @pytest.mark.parametrize(
        't_attempt_id, question_id',
        [
            (IDS[701], IDS[501]),  # answered already
            (UUID(int=432), IDS[501]),  # unkown task attempt
            (IDS[701], UUID(int=432)),  # uknown qustion
        ],
    )
    def test_log_question_attempt_invalid(
        self,
        temp_connection,
        t_attempt_id,
        question_id,
    ):
        with pytest.raises(sqlite3.IntegrityError):
            repository.log_question_attempt(t_attempt_id, question_id, STARTED_AT, True)


class TestTaskCompletion:
    def test_update_task_attempt(self, temp_connection):
        learner_id = IDS[1]
        task_id = IDS[301]
        t_attempt_id = repository.log_task_attempt(learner_id, task_id)
        other_id = repository.log_task_attempt(learner_id, task_id)

        repository.update_task_attempt(t_attempt_id, COMPLETED_AT, 2)

        attempts = {
            a.t_attempt_id: (a.completed_at, a.score)
            for a in repository.fetch_task_attempts(learner_id, task_id)
        }

        assert attempts == {
            t_attempt_id: (COMPLETED_AT, 2),
            other_id: (None, None),  # other task attempts excluded
        }

    def test_is_task_finished(self, temp_connection):
        t_attempt_id = repository.log_task_attempt(IDS[1], IDS[301])
        assert repository.is_task_finished(t_attempt_id) is False

        repository.log_question_attempt(t_attempt_id, IDS[501], STARTED_AT, True)
        assert repository.is_task_finished(t_attempt_id) is False

        repository.log_question_attempt(t_attempt_id, IDS[502], STARTED_AT, False)
        assert repository.is_task_finished(t_attempt_id) is True

    def test_is_task_finished_unknown_attempt(self, temp_connection):
        assert repository.is_task_finished(UUID(int=4372)) is False


class TestLearnerHistory:
    @pytest.mark.parametrize(
        'learner_id, concept_id, expected',
        [
            (IDS[2], IDS[203], True),
            (IDS[2], IDS[205], False),
            (IDS[1], IDS[203], False),
        ],
    )
    def test_is_studied_concept(
        self,
        temp_connection,
        learner_id,
        concept_id,
        expected,
    ):
        assert repository.is_studied_concept(learner_id, concept_id) is expected

    def test_is_studied_concept_only_counts_lesson(self, temp_connection):
        learner_id = IDS[1]
        concept_id = IDS[201]
        repository.log_task_attempt(learner_id, IDS[302])  # review task
        assert repository.is_studied_concept(learner_id, IDS[201]) is False

        repository.log_task_attempt(learner_id, IDS[301])  # lesson
        assert repository.is_studied_concept(learner_id, IDS[201]) is True

    @pytest.mark.parametrize(
        'learner_id, concept_id, expected',
        [
            (IDS[2], IDS[201], False),  # 0.93 history
            (IDS[2], IDS[203], True),  # attempted, but stayed below mastery
            (IDS[1], IDS[201], True),  # no history
        ],
    )
    def test_is_never_mastered_concept(
        self,
        temp_connection,
        learner_id,
        concept_id,
        expected,
    ):
        assert repository.is_never_mastered_concept(learner_id, concept_id) is expected

    def test_is_never_mastered_concept_after_forgetting(self, temp_connection):
        repository.log_mastery(IDS[2], IDS[201], IDS[814], 0.3)

        assert repository.is_never_mastered_concept(IDS[2], IDS[201]) is False


class TestStruggling:
    @pytest.mark.parametrize(
        'learner_id, concept_id, expected',
        [
            (IDS[2], IDS[203], True),  # last three attempts, score 0
            (IDS[2], IDS[201], False),  # one attempt passed
            (IDS[1], IDS[203], False),  # no attempts
        ],
    )
    def test_is_struggling(self, temp_connection, learner_id, concept_id, expected):
        assert repository.is_struggling(learner_id, concept_id) is expected

    def test_is_struggling_stops_after_a_pass(self, temp_connection):
        learner_id = IDS[2]
        concept_id = IDS[203]
        t_attempt_id = repository.log_task_attempt(learner_id, IDS[308])

        assert repository.is_struggling(learner_id, IDS[203]) is True

        repository.update_task_attempt(t_attempt_id, COMPLETED_AT, 3)
        assert repository.is_struggling(learner_id, concept_id) is False

    def test_is_struggling_needs_three_failures(self, temp_connection):
        repository.log_task_attempt(IDS[1], IDS[308])

        for day, expected in ((6, False), (7, False), (8, True)):
            t_attempt_id = repository.log_task_attempt(IDS[1], IDS[308])
            repository.update_task_attempt(
                t_attempt_id, f'2026-12-0{day}T10:00:00.000000+00:00', 0
            )
            assert repository.is_struggling(IDS[1], IDS[203]) is expected
