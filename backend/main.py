"""
api router.

responsible for receiving HTTP requests, validatiion, invoking app logic, returning HTTP responses

- list courses - done
- allow user to enrol into a course - done
- start a diagnostic test (pending)
- get reccomended tasks - done
- start a task  - done
- recieve an answer - done
-

to-do:

- start on pydantic response (response_model) and typing params
"""

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from backend import repository
from backend.exceptions import EntityNotFoundError
from backend.learning_orchestrator import Orchestrator

app = FastAPI()
orchestrator = Orchestrator(repository)


@app.post('/start_task')
def start_task(body):
    t_attempt_id = orchestrator.start_task(body.learner_id, body.task_id)
    return t_attempt_id


@app.get('/tasks/{task_id}/questions')
def get_task_questions(task_id):
    questions = orchestrator.retrieve_task_questions(task_id)
    # convert to QuestionOut, todo
    return questions


@app.post('/receive_answer')
def receive_answer(body):
    marking_result, is_finished = orchestrator.receive_answer(
        body.t_attempt_id,
        body.question_id,
        body.learner_id,
        body.answer,
        body.started_at,
    )
    return marking_result, is_finished


@app.get('/queued_tasks')
def queued_tasks(course_id, learner_id):
    tasks = orchestrator.queue_tasks(course_id, learner_id)
    return tasks


@app.get('/courses')
def list_courses():
    return repository.fetch_courses()


@app.post('/enrollments', status_code=201)
def enrol(body):
    repository.log_enrollment(body.learner_id, body.course_id)
    return body


@app.exception_handler(EntityNotFoundError)
def not_found(_request, exc):
    return JSONResponse(status_code=404, content={'detail': str(exc)})
