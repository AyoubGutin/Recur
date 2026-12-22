"""
Data access layer

Iteration 1 - backed by in-memory dicts. Wanted to build the services reliant on the objects, without implementing the db first to test everything.

EVERYTHING BRLOW IS TEMP

"""

from uuid import UUID

from backend.MOCK_DATA import CONCEPT_HIERARCHY, QUESTIONS
from backend.models.domain import ConceptHierarchy, Question


def fetch_prerequisites(concept_id: UUID) -> tuple[ConceptHierarchy, ...]:
    """Fetches prerequisites of a given concept, based on the concept hierarchy."""
    return tuple(
        row for row in CONCEPT_HIERARCHY.values() if row.concept_id == concept_id
    )


def fetch_question(question_id: UUID) -> Question | None:
    """This would be changed to merge with questoinAsnwer table, but fine for now"""

    return QUESTIONS.get(question_id)
