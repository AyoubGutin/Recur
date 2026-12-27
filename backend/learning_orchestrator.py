"""
Module responsible for orchestrating the services Recur relies on for the backend.

It is estabilished as the main endpoint the router uses to propagate actions from

Key responsbilities

- should provide an endpoint for reciving an answer and propagating it w/ the services
"""

from collections.abc import Callable
from uuid import UUID

from backend.marking import mark_answer
from backend.models.domain import MarkResult, Question


def start_task(
    learner_id,
    log_task_attempt: Callable,
    task_id,
    task_start_time,
    update_task_attempt: Callable,
):
    t_attempt = log_task_attempt(learner_id, task_id, task_start_time)
    t_attempt_id = t_attempt.id
    correct = 0

    def receive_answer(
        question_id: UUID,
        answer: str,
        fetch_question: Callable[[UUID], Question],
        log_question_attempt: Callable,
        started_at,
        completed_at,
        is_task_finished: bool,
    ):
        """

        i receive:
        - question_id
        - answer
        - fetch_question

        i get:
        1) MarkResult payload

        then i:
        - log the question attempt

        """
        nonlocal correct

        marking_result: MarkResult = mark_answer(question_id, answer, fetch_question)
        log_question_attempt(
            t_attempt_id,
            question_id,
            started_at,
            completed_at,
            marking_result.is_correct,
        )
        if marking_result.is_correct:
            correct += 1

        if is_task_finished:
            update_task_attempt(
                t_attempt_id, completed_at=completed_at - task_start_time, score=correct
            )
            start_bkt()

    return receive_answer


def start_bkt():
    pass
