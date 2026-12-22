"""
Module responsible for operations on the knowledge graph (DAG)

Responsibilities:

- Determine whether a concept is mastered
- Determine whether a concept is unlocked
- Classify a concept as mastered, unlocked, or locked
- Classify entire knowledge graph
- Traverse prerequisites of a given concept
- Validate the graph does not violate DAG properties.
"""

from collections import deque
from collections.abc import Generator

# Predicates

MASTERY_THRESHOLD = 0.8


def is_mastered(score: float) -> bool:
    """A concept is mastered if it has a score greater or equal to 0.8"""
    return score >= MASTERY_THRESHOLD


def is_unlocked(score: float, prereq_scores: Generator[float]) -> bool:
    """A concept is unlocked if all prerequisites are mastered, and concept itself is unmastered"""
    return not is_mastered(score) and all(
        is_mastered(p_score) for p_score in prereq_scores
    )


def classify_concept(score: float, prereq_scores: Generator[float]) -> str:
    if is_mastered(score):
        return 'm'
    elif is_unlocked(score, prereq_scores):
        return 'u'
    else:
        return 'l'  # at least one prereq is not mastered


def classify_dag(DAG, fetch_mastery, fetch_prerequisites):
    dag_mapping = {}
    for concept in DAG:
        score = fetch_mastery(concept)
        prerequisites = fetch_prerequisites(concept)
        prereq_scores = (fetch_mastery(prereq) for prereq in prerequisites)

        dag_mapping[concept] = classify_concept(score, prereq_scores)
    return dag_mapping


# to-do:
# - traversal
# - validatoin
# - tests


def get_ancestors(concept, fetch_prerequisites):
    """Implements BFS  -> explores graph one level at a time. Invariant: Every concept in the queue has been marked visisted."""
    visited = {concept}  # concepts discovered already
    queue = deque([concept])  # cocnepts discovered but not finished

    while queue:
        oldest = queue.popleft()
        prereqs = fetch_prerequisites(oldest)
        for prereq in prereqs:
            if prereq not in visited:
                visited.add(prereq)
                queue.append(prereq)

    return visited - {concept}
