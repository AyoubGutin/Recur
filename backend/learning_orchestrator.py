"""
Module responsible for orchestrating the services Recur relies on for the backend.

It is estabilished as the main endpoint the router uses to propagate actions from

Key responsbilities

- should provide an endpoint for reciving an answer and propagating it w/ the services
"""

from backend.bkt import bkt_update
from backend.dag import classify_dag, topological_sort
from backend.marking import mark_answer
from backend.models.domain import BKTParams, MarkResult, Question, QuestionAttempt
from backend.propagation import propagate
from backend.scheduling import task_selection


class Orchestrator:
    def __init__(self, repository):
        self.repository = repository

    def list_courses(self):
        return self.repository.fetch_courses()

    def enrol(self, learner_id, course_id):
        self.repository.log_enrollment(learner_id, course_id)

    def start_task(self, learner_id, task_id):
        t_attempt_id = self.repository.log_task_attempt(learner_id, task_id)
        return t_attempt_id

    def receive_answer(
        self,
        t_attempt_id,
        question_id,
        learner_id,
        answer,
        started_at,
    ):
        question: Question = self.repository.fetch_question(question_id)

        marking_result: MarkResult = mark_answer(question_id, answer, question)

        q_attempt_id = self.repository.log_question_attempt(
            t_attempt_id,
            question_id,
            started_at,
            marking_result.is_correct,
        )

        self.process_individual_bkt(
            question.concept_id, learner_id, marking_result.is_correct, q_attempt_id
        )

        if self.repository.is_task_finished(t_attempt_id):
            self.finalise_task(t_attempt_id)
            return marking_result, True

        return marking_result, False

    def process_individual_bkt(self, concept_id, learner_id, is_correct, q_attempt_id):
        bkt_params: BKTParams = self.repository.fetch_bkt_params(concept_id)
        p_prior = self.repository.fetch_mastery(
            learner_id, concept_id
        )  # will get latest by default via recorded_at or fallback to p_initial
        p_posterior = bkt_update(p_prior, bkt_params, is_correct)
        updated_prior = {concept_id: p_posterior}

        course_id = self.repository.fetch_course_id(concept_id)
        dag = self.repository.fetch_dag(course_id)
        t_s = topological_sort(
            dag,
            dag.get,
        )
        ancestor_priors = propagate(
            concept_id,
            p_prior,
            p_posterior,
            lambda c: self.repository.fetch_mastery(learner_id, c),
            t_s,
            self.repository.fetch_strength,
            dag.get,
        )
        masteries = updated_prior | ancestor_priors

        for c, p in masteries.items():
            self.repository.log_mastery(learner_id, c, q_attempt_id, p)

        return masteries

    def queue_tasks(self, course_id, learner_id):
        """
        based on a classified dag
        """

        dag = self.repository.fetch_dag(course_id)

        def fetch_mastery(c):
            return self.repository.fetch_mastery(learner_id, c)

        dag_classified = classify_dag(dag, fetch_mastery, dag.get)

        queued_tasks = task_selection(
            dag_classified,
            fetch_mastery,
            self.repository.fetch_random_task,
            lambda c: self.repository.is_studied_concept(learner_id, c),
            lambda c: self.repository.is_never_mastered_concept(learner_id, c),
            lambda c: self.repository.is_struggling(learner_id, c),
            dag.get,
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
        return score, completed_at

    def retrieve_task_questions(self, task_id):
        questions = self.repository.fetch_task_questions(task_id)
        return questions
