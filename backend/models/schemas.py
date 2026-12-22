"""
Pydantic API request/response schemas
"""

from uuid import UUID

from pydantic import BaseModel, ConfigDict

from backend.models.domain import QuestionType


class QuestionOut(BaseModel):
    """Sent before answering"""

    model_config = ConfigDict(frozen=True)

    question_id: UUID
    concept_id: UUID
    prompt: str
    code: tuple[str, ...]
    options: tuple[str, ...] | None = None
    type: QuestionType


class MarkResultOut(BaseModel):
    """Sent after server-side marking"""

    model_config = ConfigDict(frozen=True)

    question_id: UUID
    question: str
    is_correct: bool
    explanation: str | None
