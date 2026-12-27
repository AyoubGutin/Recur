"""
Module responsible for orchestrating the services Recur relies on for the backend.

It is estabilished as the main endpoint the router uses to propagate actions from

Key responsbilities

- should provide an endpoint for reciving an answer and propagating it w/ the services
"""

from collections.abc import Callable
from uuid import UUID

from backend.marking import mark_answer
from backend.models.domain import MarkResult, Question, BKTParams
from backend.bkt import bkt_update
from backend.dag import classify_dag, validate, topological_sort
from backend.propagation import propagate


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

    def task_selections(self, concept_id):
        pass
