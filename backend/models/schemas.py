"""
Pydantic API request/response schemas
"""

from typing import Literal
from uuid import UUID

from domain import QuestionType
from pydantic import BaseModel, ConfigDict


class QuestionOut(BaseModel):
    """Sent before answering"""

    model_config = ConfigDict(frozen=True)

    question_id: UUID
    concept_id: UUID
    question: str
    options: tuple[str, ...] | None = None
    type: QuestionType


class MarkResultOut(BaseModel):
    """Sent after server-side marking"""

    model_config = ConfigDict(frozen=True)

    question_id: UUID
    concept_name: str
    question: str
    is_correct: bool
    explanation: str | None
