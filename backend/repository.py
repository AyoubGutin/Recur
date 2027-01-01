"""
Data access layer using sqlite 3


sqllite is a C library -> local database

notes:

- python combines sql and variables into one string when using f string. sqllite receives it, and interprets everything as sql -> malicious input potentially.
- with placehoilders, sqllite receives SQL structure containing ? placeholders. sqllite prepares, and params are bound as data separtely, then is executed - even if supplied data is sql instructions, it is still data
"""

import random
import sqlite3
from contextlib import contextmanager
from uuid import UUID, uuid4

from backend.exceptions import EntityNotFoundError
from backend.models.domain import (
    CURRENT_BKT_MODEL,
    FAIL_TASK_CUTOFF,
    MASTERY_THRESHOLD,
    STRUGGLING_THRESHOLD,
    BKTParams,
    Question,
    QuestionAttempt,
    Task,
)
from backend.utils import now_utc

DB = 'recur.db'


def gen_id():
    return uuid4()


def adapt_uuid(id: UUID):
    return str(id)


sqlite3.register_adapter(UUID, adapt_uuid)


@contextmanager
def handle_connection():
    con = sqlite3.connect(DB)  # connect to db
    try:
        con.row_factory = sqlite3.Row
        con.execute('PRAGMA foreign_keys = ON')
        yield con
        con.commit()
    finally:
        con.close()


# Fetches


def fetch_bkt_params(concept_id):
    params = (concept_id, CURRENT_BKT_MODEL)
    with handle_connection() as con:
        cur = con.cursor()
        bkt_params = cur.execute(
            'SELECT p_initial, p_transit, p_slip, p_guess FROM bkt_params WHERE concept_id = ? AND model_version = ?',
            params,
        ).fetchone()
        if bkt_params:
            return BKTParams(
                p_initial=bkt_params['p_initial'],
                p_transit=bkt_params['p_transit'],
                p_slip=bkt_params['p_slip'],
                p_guess=bkt_params['p_guess'],
            )
        else:
            raise EntityNotFoundError(concept_id, 'BKT (via concept id)')


def fetch_mastery(learner_id, concept_id):
    params = (learner_id, concept_id)
    with handle_connection() as con:
        cur = con.cursor()
        cur.execute(
            'SELECT probability FROM mastery WHERE learner_id = ? AND concept_id = ? ORDER BY recorded_at desc LIMIT 1',  # ISO 8601
            params,
        )
        mastery = cur.fetchone()

        if not mastery:
            params = (concept_id, CURRENT_BKT_MODEL)
            cur.execute(
                'SELECT p_initial FROM bkt_params WHERE concept_id = ? AND model_version = ? ',
                params,
            )
            mastery = cur.fetchone()

        if mastery:
            return mastery[0]
        else:
            raise EntityNotFoundError(concept_id, 'BKT_Params')


def fetch_question(question_id):
    params = (question_id,)
    with handle_connection() as con:
        cur = con.cursor()
        res_question = cur.execute(
            'SELECT * FROM question where question_id = ?', params
        ).fetchone()
        res_question_answers = cur.execute(
            'SELECT answer FROM question_answers where question_id = ?', params
        ).fetchall()
        res_question_lines = cur.execute(
            'SELECT line_idx, content, indentation_level FROM question_lines WHERE question_id = ? ORDER BY line_idx',
            params,
        ).fetchall()
        res_question_options = cur.execute(
            'SELECT content, order_idx FROM question_options WHERE question_id = ? ORDER BY order_idx',
            params,
        ).fetchall()

        if not res_question:
            raise EntityNotFoundError(question_id, 'Question')

        answer = tuple(answer[0] for answer in res_question_answers)
        options = tuple(
            (option['order_idx'], option['content']) for option in res_question_options
        )
        code = tuple(
            (line['line_idx'], (' ' * line['indentation_level'] * 4 + line['content']))
            for line in res_question_lines
        )

        res = Question(
            question_id=UUID(res_question['question_id']),
            concept_id=UUID(res_question['concept_id']),
            prompt=res_question['prompt'],
            code=code,
            answer=answer,
            explanation=res_question['explanation'],
            type=res_question['type'],
            options=options,
        )

        return res


def fetch_course_id(concept_id) -> UUID:
    params = (concept_id,)
    with handle_connection() as con:
        cur = con.cursor()
        course = cur.execute(
            'SELECT course_id FROM concept WHERE concept_id = ?', params
        ).fetchone()
        if not course:
            raise EntityNotFoundError(concept_id, 'Concept')

        return UUID(course['course_id'])


def fetch_dag(course_id) -> dict[UUID, list[UUID]]:
    params = (course_id,)
    dag = {}
    with handle_connection() as con:
        cur = con.cursor()
        concepts_and_prereqs = cur.execute(
            'SELECT concept.concept_id, prereq_concept_id FROM concept LEFT JOIN concept_hierarchy \
                ON concept.concept_id = concept_hierarchy.concept_id WHERE concept.course_id = ?',
            params,
        ).fetchall()  # [(concept, prerq), ...]
        if not concepts_and_prereqs:
            raise EntityNotFoundError(course_id, 'Course (with concepts)')

        for concept, prereq in concepts_and_prereqs:
            concept = UUID(concept)
            if concept not in dag:
                dag[concept] = []

            prereq = UUID(prereq) if prereq else None
            if prereq:
                dag[concept].append(prereq)
        return dag


def fetch_strength(c, prereq):
    params = (c, prereq)
    with handle_connection() as con:
        cur = con.cursor()
        strength = cur.execute(
            'SELECT strength FROM concept_hierarchy WHERE concept_id = ? AND prereq_concept_id = ?',
            params,
        ).fetchone()
        if not strength:
            raise EntityNotFoundError(params, 'Concept hierarchy')

        return strength[0]


def fetch_all_tasks(concept_id, type=None):
    params = (concept_id, type) if type else (concept_id,)
    with handle_connection() as con:
        cur = con.cursor()
        if type:
            tasks = cur.execute(
                'SELECT * FROM task INNER JOIN task_concepts ON task.task_id = task_concepts.task_id\
                    WHERE task_concepts.concept_id = ? AND task.type = ?',
                params,
            ).fetchall()
        else:
            tasks = cur.execute(
                'SELECT * FROM task INNER JOIN task_concepts ON task.task_id = task_concepts.task_id\
                    WHERE task_concepts.concept_id = ?',
                params,
            ).fetchall()
        return tasks


def fetch_task(concept_id, type):
    tasks = fetch_all_tasks(concept_id, type)
    if not tasks:
        raise EntityNotFoundError((concept_id, type), 'Task')

    selected_task = random.choice(tasks)

    res = Task(
        task_id=UUID(selected_task['task_id']),
        type=selected_task['type'],
        name=selected_task['name'],
        description=selected_task['description'],
        concept_id=(UUID(selected_task['concept_id']),),
    )
    return res


def fetch_task_attempts(learner_id, task_id):
    params = (learner_id, task_id)
    with handle_connection() as con:
        cur = con.cursor()
        t_attempts = cur.execute(
            'SELECT * FROM task_attempts WHERE learner_id = ? AND task_id = ?', params
        ).fetchall()
        return t_attempts


def fetch_question_attempts(t_attempt_id):
    params = (t_attempt_id,)
    with handle_connection() as con:
        cur = con.cursor()
        res = cur.execute(
            'SELECT * FROM question_attempts WHERE t_attempt_id = ? ORDER BY completed_at ASC',
            params,
        ).fetchall()

        question_attempts = [
            QuestionAttempt(
                q_attempt_id=UUID(r['q_attempt_id']),
                t_attempt_id=UUID(r['t_attempt_id']),
                question_id=UUID(r['question_id']),
                started_at=r['started_at'],
                completed_at=r['completed_at'],
                is_correct=r['is_correct'] == 1,
                flagged=r['flagged'] == 1,
            )
            for r in res
        ]

        return question_attempts


def fetch_remediated_at(learner_id, concept_id) -> str:
    """when every prereq has been reviewed or if any prereq hasnt been"""
    params = (learner_id, concept_id)
    with handle_connection() as con:
        cur = con.cursor()
        reviews = cur.execute(
            "SELECT MAX(task_attempts.completed_at) AS reviewed_at FROM concept_hierarchy \
                LEFT JOIN task_concepts ON task_concepts.concept_id = concept_hierarchy.prereq_concept_id \
                LEFT JOIN task ON task.task_id = task_concepts.task_id AND task.type = 'review' \
                LEFT JOIN task_attempts ON task_attempts.task_id = task.task_id AND task_attempts.learner_id = ? \
                    WHERE concept_hierarchy.concept_id = ? \
                    GROUP BY concept_hierarchy.prereq_concept_id",
            params,
        ).fetchall()

        reviewed_at = [review['reviewed_at'] for review in reviews]
        if not reviewed_at or None in reviewed_at:
            return ''
        return min(reviewed_at)


# Logs (inserts)


def log_mastery(learner_id, concept_id, q_attempt_id, probability):
    mastery_id = gen_id()
    recorded_at = now_utc()
    params = (
        mastery_id,
        learner_id,
        concept_id,
        q_attempt_id,
        probability,
        recorded_at,
    )
    with handle_connection() as con:
        cur = con.cursor()
        cur.execute(
            'INSERT INTO mastery (mastery_id, learner_id, concept_id, q_attempt_id, probability, recorded_at) VALUES (?, ?, ?, ?, ?, ?)',
            params,
        )
        return mastery_id


def log_task_attempt(learner_id, task_id):
    started_at = now_utc()
    t_attempt_id = gen_id()
    params = (t_attempt_id, learner_id, task_id, started_at)
    with handle_connection() as con:
        cur = con.cursor()
        cur.execute(
            'INSERT INTO task_attempts (t_attempt_id, learner_id, task_id, started_at) VALUES (?, ?, ?, ?)',
            params,
        )
        return t_attempt_id


def log_question_attempt(t_attempt_id, question_id, started_at, is_correct):
    completed_at = now_utc()
    q_attempt_id = gen_id()
    params = (
        q_attempt_id,
        t_attempt_id,
        question_id,
        started_at,
        completed_at,
        is_correct,
    )
    with handle_connection() as con:
        cur = con.cursor()
        cur.execute(
            'INSERT INTO question_attempts (q_attempt_id, t_attempt_id, question_id, started_at, completed_at, is_correct)\
                VALUES (?, ?, ?, ?, ?, ?)',
            params,
        )
        return q_attempt_id


# Updates


def update_task_attempt(t_attempt_id, completed_at, score):
    params = (completed_at, score, t_attempt_id)
    with handle_connection() as con:
        cur = con.cursor()
        cur.execute(
            'UPDATE task_attempts SET completed_at = ?, score = ?\
            WHERE t_attempt_id = ?',
            params,
        )
        if cur.rowcount == 0:
            raise EntityNotFoundError(t_attempt_id, 'Task Attempt')


# Predicates


def is_studied_concept(learner_id, concept_id):
    with handle_connection() as con:
        cur = con.cursor()
        potential_tasks = cur.execute(
            'SELECT task.task_id, type from task INNER JOIN task_concepts ON task.task_id = task_concepts.task_id\
                WHERE task_concepts.concept_id = ? AND task.type = "lesson"',
            (concept_id,),
        ).fetchall()
        for task in potential_tasks:
            task_id = task['task_id']
            task_attempts = fetch_task_attempts(learner_id, task_id)
            if task_attempts:
                return True
        return False


def is_never_mastered_concept(learner_id, concept_id):
    params = (learner_id, concept_id)
    with handle_connection() as con:
        cur = con.cursor()
        mastery_log = cur.execute(
            'SELECT * FROM mastery WHERE learner_id = ? AND concept_id = ? ORDER BY recorded_at',
            params,
        )
        for mastery in mastery_log:
            if mastery['probability'] >= MASTERY_THRESHOLD:
                return False
        return True


def is_struggling(learner_id, concept_id):
    """get latest three task attempts for a concept

    task_attempts: score and competion time
    task_concepts; which tasks belong to the given concept
    task_questions: how many questoins in each task


    """
    remediated_at = fetch_remediated_at(learner_id, concept_id)
    params = (learner_id, concept_id, remediated_at, STRUGGLING_THRESHOLD)

    with handle_connection() as con:
        cur = con.cursor()
        res = cur.execute(
            'SELECT t_attempt_id, score, COUNT(t_attempt_id) AS total_questions FROM task_concepts \
                INNER JOIN task_attempts ON task_concepts.task_id = task_attempts.task_id \
                INNER JOIN task_questions ON task_concepts.task_id = task_questions.task_id \
                    WHERE learner_id = ? AND concept_id = ? AND completed_at > ? \
                    GROUP BY t_attempt_id \
                    ORDER BY completed_at \
                    DESC LIMIT ?',
            params,
        ).fetchall()  # latest three question attempts

        if len(res) < STRUGGLING_THRESHOLD:
            return False

        for attempt in res:
            score = attempt['score']
            question_count = attempt['total_questions']
            failed = score / question_count <= FAIL_TASK_CUTOFF
            if not failed:
                return False

        return True


def is_task_finished(t_attempt_id):
    params = (t_attempt_id,)
    with handle_connection() as con:
        cur = con.cursor()
        total_questions = cur.execute(
            'SELECT COUNT(task_attempts.task_id) as total_questions FROM task_attempts\
                INNER JOIN task_questions ON task_attempts.task_id = task_questions.task_id\
                    WHERE task_attempts.t_attempt_id = ?',
            params,
        ).fetchone()[0]

        if total_questions == 0:
            return False

        total_question_attempts = cur.execute(
            'SELECT count(q_attempt_id) FROM question_attempts WHERE t_attempt_id = ?',
            params,
        ).fetchall()[0]

        return total_question_attempts[0] == total_questions
