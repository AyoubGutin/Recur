"""
Data access layer using sqlite 3


sqllite is a C library -> local database

notes:

- python combines sql and variables into one string when using f string. sqllite receives it, and interprets everything as sql -> malicious input potentially.
- with placehoilders, sqllite receives SQL structure containing ? placeholders. sqllite prepares, and params are bound as data separtely, then is executed - even if supplied data is sql instructions, it is still data
"""

from contextlib import contextmanager
import sqlite3
from exceptions import EntityNotFoundError
from uuid import uuid4
from datetime import datetime
from dataclasses import dataclass
from backend.models.domain import Question
from uuid import UUID


def gen_id():
    return uuid4()


@contextmanager
def handle_connection():
    con = sqlite3.connect('schema.sql.db')  # connect to db
    try:
        con.row_factory = sqlite3.Row
        yield con
        con.commit()
    finally:
        con.close()


def fetch_bkt_params():
    pass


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
            params = (concept_id, 'Version 1')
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


def log_mastery(learner_id, concept_id, q_attempt_id, probability):
    mastery_id = gen_id()
    recorded_at = datetime.now()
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
            'INSERT INTO mastery (mastery_id, learner_id, concept_id, q_attempt_id, probability, recorded_at) VALUES (? ? ? ? ? ?)',
            params,
        )
        return mastery_id


def log_task_attempt(learner_id, task_id):
    started_at = datetime.now()
    t_attempt_id = gen_id()
    params = (t_attempt_id, learner_id, task_id, started_at)
    with handle_connection() as con:
        cur = con.cursor()
        cur.execute(
            'INSERT INTO task_attempts (t_attempt_id, learner_id, task_id, started_at) VALUES (? ? ? ?)',
            params,
        )
        return t_attempt_id
