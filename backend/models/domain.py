"""
Internal dataclasses
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Literal
from uuid import UUID

MASTERY_THRESHOLD = 0.8
FAIL_TASK_CUTOFF = 0.2
STRUGGLING_THRESHOLD = 3
CURRENT_BKT_MODEL = 'Version 1'

QuestionType = Literal['predict', 'diagnose', 'fill-in-gaps']
TaskType = Literal['lesson', 'review', 'quick_review']


@dataclass(frozen=True)
class Question:
    question_id: UUID
    concept_id: UUID
    prompt: str
    code: tuple[tuple[int, str], ...]
    answer: tuple[str, ...]
    explanation: str
    type: QuestionType
    options: tuple[tuple[int, str], ...] | None = None


@dataclass(frozen=True)
class MarkResult:
    question_id: UUID
    question: str
    is_correct: bool
    explanation: str | None


@dataclass(frozen=True)
class Course:
    course_id: UUID
    name: str
    description: str


@dataclass(frozen=True)
class Concept:
    concept_id: UUID
    course_id: UUID
    name: str
    description: str


@dataclass(frozen=True)
class ConceptHierarchy:
    concept_h_id: UUID
    concept_id: UUID
    prereq_concept_id: UUID
    strength: float


@dataclass(frozen=True)
class Task:
    task_id: UUID
    type: TaskType
    name: str
    description: str
    concept_id: tuple[UUID, ...]


@dataclass(frozen=True)
class TaskAttempt:
    t_attempt_id: UUID
    learner_id: UUID
    task_id: UUID
    started_at: str  # ISO 8601
    completed_at: str | None  # None until the task is finished
    score: int | None


@dataclass(frozen=True)
class QuestionAttempt:
    q_attempt_id: UUID
    t_attempt_id: UUID
    question_id: UUID
    started_at: datetime | None
    completed_at: datetime | None
    is_correct: bool
    flagged: bool | None


@dataclass(frozen=True)
class BKTParams:
    p_initial: float
    p_transit: float
    p_slip: float
    p_guess: float

    def __post_init__(self) -> None:
        if not (0.0 <= self.p_initial <= 1.0 and 0.0 <= self.p_transit <= 1.0):
            raise ValueError('p_initial and p_transit must be in [0, 1]')
        if not (0.0 < self.p_slip < 1.0 and 0.0 < self.p_guess < 1.0):
            raise ValueError('p_slip and p_guess must be in (0, 1)')
        if self.p_slip + self.p_guess >= 1.0:
            raise ValueError(
                'p_slip and p_guess result in degenerate params: p_slip + p_guess must be < 1'
            )
