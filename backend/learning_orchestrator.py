"""
Module responsible for orchestrating the services Recur relies on for the backend.

It is estabilished as the main endpoint the router uses to propagate actions from

Key responsbilities

- should provide an endpoint for reciving an answer and propagating it w/ the services
"""

from collections.abc import Callable
from uuid import UUID

from backend.bkt import bkt_update
from backend.dag import classify_dag, topological_sort
from backend.marking import mark_answer
from backend.models.domain import BKTParams, MarkResult, Question, QuestionAttempt
from backend.propagation import propagate
from backend.scheduling import task_selection


class Orchestrator:
    def __init__(self, repository):
        self.repository = repository

    def start_task(self, learner_id, task_id, task_start_time):
        t_attempt = self.repository.log_task_attempt(
            learner_id, task_id, task_start_time
        )
        return t_attempt.id

    def receive_answer(
        self, t_attempt_id, question_id, learner_id, answer, started_at, completed_at
    ):
        question: Question = self.repository.fetch_question(question_id)

        marking_result: MarkResult = mark_answer(question_id, answer, question)

        self.repository.update_question_attempt(
            t_attempt_id,
            question_id,
            started_at,
            completed_at,
            marking_result.is_correct,
        )

        self.process_individual_bkt(
            question.concept_id, learner_id, marking_result.is_correct, t_attempt_id
        )

        if self.repository.is_task_finished(t_attempt_id):
            self.finalise_task(t_attempt_id)
            return marking_result, True

        return marking_result, False

    def process_individual_bkt(self, concept_id, learner_id, is_correct, t_attempt_id):
        bkt_params: BKTParams = self.repository.fetch_bkt_params(concept_id)

        p_prior = self.repository.fetch_mastery(
            learner_id, concept_id
        )  # will get latest by default via recorded_at
        if p_prior is None:
            p_prior = bkt_params.p_initial

        p_posterior = bkt_update(p_prior, bkt_params, is_correct)
        updated_prior = {concept_id: p_posterior}

        topological_sorted = topological_sort(
            self.repository.fetch_dag(concept_id), self.repository.fetch_prerequisites
        )
        ancestor_priors = propagate(
            concept_id,
            p_prior,
            p_posterior,
            lambda c: self.repository.fetch_mastery(learner_id, c),
            topological_sorted,
            self.repository.fetch_strength,
            self.repository.fetch_prerequisites,
        )
        masteries = updated_prior | ancestor_priors

        for c, p in masteries.items():
            self.repository.update_mastery(learner_id, c, t_attempt_id, p)

        return masteries

    def queue_tasks(self, concept_id, learner_id):
        """
        based on a classified dag
        """

        def fetch_mastery(c):
            return self.repository.fetch_mastery(learner_id, c)

        dag_classified = classify_dag(
            self.repository.fetch_dag(concept_id),
            fetch_mastery,
            self.repository.fetch_prerequisites,
        )

        queued_tasks = task_selection(
            dag_classified,
            fetch_mastery,
            self.repository.fetch_task,
            lambda c: self.repository.is_studied_concept(learner_id, c),
            lambda c: self.repository.is_never_mastered_concept(learner_id, c),
            lambda c: self.repository.consec_failures_concept(learner_id, c),
            self.repository.fetch_prerequisites,
        )

        return queued_tasks

    def finalise_task(self, t_attempt_id):
        question_attempts: list[QuestionAttempt] = (
            self.repository.fetch_question_attempts(t_attempt_id)
        )  # will be ordered
        completed_at = question_attempts[-1].completed_at
        score = 0
        for question in question_attempts:
            score += 1 if question.is_correct else 0

        self.repository.update_task_attempt(
            t_attempt_id, completed_at=completed_at, score=score
        )
