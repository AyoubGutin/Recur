"""
api router.

responsible for receiving HTTP requests, validatiion, invoking app logic, returning HTTP responses
"""

from fastapi import FastAPI
from backend.learning_orchestrator import Orchestrator
from backend import repository


app = FastAPI()
orchestrator = Orchestrator(repository)


@app.get('/')
async def root():
    return {'message': 'Helloe World'}


@app.post('/start_task')
def start_task(learner_id, task_id):
    t_attempt_id = orchestrator.start_task(learner_id, task_id)
    return t_attempt_id


@app.post('/receive_answer')
def receive_answer(t_attempt_id, question_id, learner_id, answer, started_at):
    marking_result, is_finished = orchestrator.receive_answer(
        t_attempt_id, question_id, learner_id, answer, started_at
    )
    return marking_result


@app.get('/queued_tasks')
def queued_tasks(course_id, learner_id):
    tasks = orchestrator.queue_tasks(course_id, learner_id)
    return tasks
