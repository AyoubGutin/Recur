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
    Concept,
    Course,
    Question,
    QuestionAttempt,
    Task,
    TaskAttempt,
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


# Builders (rows -> dataclasses)


def _to_bkt_params(row) -> BKTParams:
    return BKTParams(
        p_initial=row['p_initial'],
        p_transit=row['p_transit'],
        p_slip=row['p_slip'],
        p_guess=row['p_guess'],
    )


def _to_question(row, answer_rows, line_rows, option_rows) -> Question:
    return Question(
        question_id=UUID(row['question_id']),
        concept_id=UUID(row['concept_id']),
        prompt=row['prompt'],
        code=tuple(
            (line['line_idx'], ' ' * line['indentation_level'] * 4 + line['content'])
            for line in line_rows
        ),
        answer=tuple(answer['answer'] for answer in answer_rows),
        explanation=row['explanation'],
        type=row['type'],
        options=tuple(
            (option['order_idx'], option['content']) for option in option_rows
        ),
    )


def _to_course(row) -> Course:
    return Course(
        course_id=UUID(row['course_id']),
        name=row['name'],
        description=row['description'],
    )


def _to_concept(row) -> Concept:
    return Concept(
        concept_id=UUID(row['concept_id']),
        course_id=UUID(row['course_id']),
        name=row['name'],
        description=row['description'],
    )


def _to_task(row, concept_ids) -> Task:
    return Task(
        task_id=UUID(row['task_id']),
        type=row['type'],
        name=row['name'],
        description=row['description'],
        concept_id=tuple(UUID(concept_id) for concept_id in concept_ids),
    )


def _to_task_attempt(row) -> TaskAttempt:
    return TaskAttempt(
        t_attempt_id=UUID(row['t_attempt_id']),
        learner_id=UUID(row['learner_id']),
        task_id=UUID(row['task_id']),
        started_at=row['started_at'],
        completed_at=row['completed_at'],
        score=row['score'],
    )


def _to_question_attempt(row) -> QuestionAttempt:
    return QuestionAttempt(
        q_attempt_id=UUID(row['q_attempt_id']),
        t_attempt_id=UUID(row['t_attempt_id']),
        question_id=UUID(row['question_id']),
        started_at=row['started_at'],
        completed_at=row['completed_at'],
        is_correct=row['is_correct'] == 1,
        flagged=row['flagged'] == 1,
    )


# Fetches by direct id or all records


def fetch_courses(course_id=None) -> list[Course]:
    params = (course_id,)
    fetched_courses = []
    with handle_connection() as con:
        cur = con.cursor()
        if course_id:
            course_res = cur.execute(
                'SELECT * FROM course WHERE course_id = ?', params
            ).fetchall()
        else:
            course_res = cur.execute('SELECT * FROM course').fetchall()
        if not course_res:
            raise EntityNotFoundError(course_id, 'Course')

        for course in course_res:
            fetched_courses.append(_to_course(course))

        return fetched_courses


def fetch_concept(concept_id) -> Concept:
    params = (concept_id,)
    with handle_connection() as con:
        cur = con.cursor()
        concept = cur.execute(
            'SELECT * FROM concept WHERE concept_id = ?', params
        ).fetchone()
        if not concept:
            raise EntityNotFoundError(concept_id, 'Concept')

        return _to_concept(concept)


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

        return _to_question(
            res_question, res_question_answers, res_question_lines, res_question_options
        )


def fetch_task(task_id) -> Task:
    params = (task_id,)
    with handle_connection() as con:
        cur = con.cursor()
        task = cur.execute('SELECT * FROM task WHERE task_id = ?', params).fetchone()
        if not task:
            raise EntityNotFoundError(task_id, 'Task')

        concepts = cur.execute(
            'SELECT concept_id FROM task_concepts WHERE task_id = ? ORDER BY concept_id',
            params,
        ).fetchall()

        return _to_task(task, [concept['concept_id'] for concept in concepts])


def fetch_task_attempt(t_attempt_id) -> TaskAttempt:
    params = (t_attempt_id,)
    with handle_connection() as con:
        cur = con.cursor()
        t_attempt = cur.execute(
            'SELECT * FROM task_attempts WHERE t_attempt_id = ?', params
        ).fetchone()
        if not t_attempt:
            raise EntityNotFoundError(t_attempt_id, 'Task Attempt')

        return _to_task_attempt(t_attempt)


def fetch_question_attempt(q_attempt_id) -> QuestionAttempt:
    params = (q_attempt_id,)
    with handle_connection() as con:
        cur = con.cursor()
        q_attempt = cur.execute(
            'SELECT * FROM question_attempts WHERE q_attempt_id = ?', params
        ).fetchone()
        if not q_attempt:
            raise EntityNotFoundError(q_attempt_id, 'Question Attempt')

        return _to_question_attempt(q_attempt)


# Fetches by indirect id (via a related object)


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


def fetch_bkt_params(concept_id):
    params = (concept_id, CURRENT_BKT_MODEL)
    with handle_connection() as con:
        cur = con.cursor()
        bkt_params = cur.execute(
            'SELECT p_initial, p_transit, p_slip, p_guess FROM bkt_params WHERE concept_id = ? AND model_version = ?',
            params,
        ).fetchone()
        if bkt_params:
            return _to_bkt_params(bkt_params)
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


def fetch_random_task(concept_id, type):
    tasks = fetch_all_tasks(concept_id, type)
    if not tasks:
        raise EntityNotFoundError((concept_id, type), 'Task')

    selected_task = random.choice(tasks)

    return _to_task(selected_task, [selected_task['concept_id']])


def fetch_task_questions(task_id):
    params = (task_id,)
    fetched_questions = []
    with handle_connection() as con:
        cur = con.cursor()
        questions_in_task = cur.execute(
            'SELECT * FROM task_questions WHERE task_id = ? ORDER BY order_idx', params
        ).fetchall()
        if not questions_in_task:
            raise EntityNotFoundError(task_id, 'Task Questions')

        for question in questions_in_task:
            fetched_questions.append(fetch_question(question['question_id']))

    return fetched_questions


def fetch_task_attempts(learner_id, task_id) -> list[TaskAttempt]:
    params = (learner_id, task_id)
    with handle_connection() as con:
        cur = con.cursor()
        t_attempts = cur.execute(
            'SELECT * FROM task_attempts WHERE learner_id = ? AND task_id = ?', params
        ).fetchall()
        return [_to_task_attempt(t_attempt) for t_attempt in t_attempts]


def fetch_question_attempts(t_attempt_id):
    params = (t_attempt_id,)
    with handle_connection() as con:
        cur = con.cursor()
        res = cur.execute(
            'SELECT * FROM question_attempts WHERE t_attempt_id = ? ORDER BY completed_at ASC',
            params,
        ).fetchall()

        return [_to_question_attempt(r) for r in res]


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


def log_enrollment(learner_id, course_id):
    enrolled_at = now_utc()
    diagnostic_completed = 0
    params = (learner_id, course_id, enrolled_at, diagnostic_completed)
    with handle_connection() as con:
        cur = con.cursor()
        cur.execute(
            'INSERT INTO enrollment (learner_id, course_id, enrolled_at, diagnostic_completed) \
            VALUES (?, ?, ?, ?)',
            params,
        )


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
