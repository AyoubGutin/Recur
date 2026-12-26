import pytest
from backend.scheduling import unlocking_potential, task_selection


PREREQS = {
    'A': ('B',),
    'B': (
        'C',
        'D',
    ),
    'C': ('E',),
    'D': ('E',),
    'E': ('F',),
    'F': (),
    'G': ('H',),
    'H': (),
}

PREREQS_NO_DEPENDENT = {
    'A': (),
    'B': (),
    'C': (),
}

tasks = {
    'F': {
        'lesson': 'LessonTaskF',
        'review': 'ReviewTaskF',
        'quick_review': 'QuickReviewTaskF',
    },
    'E': {
        'lesson': 'LessonTaskE',
        'review': 'ReviewTaskE',
        'quick_review': 'QuickReviewTaskE',
    },
    'H': {
        'lesson': 'LessonTaskH',
        'review': 'ReviewTaskH',
        'quick_review': 'QuickReviewTaskH',
    },
}


# tests for unlocking_potential


@pytest.mark.parametrize(
    'dag, fetch_prerequisites',
    [({}, {}.get), ({c: 'm' for c in PREREQS}, PREREQS.get)],
)
def test_no_unlocked_candidates(dag, fetch_prerequisites):
    assert unlocking_potential(dag, fetch_prerequisites) == {}


def test_independent_candidates():
    assert unlocking_potential(
        {c: 'u' for c in PREREQS_NO_DEPENDENT}, PREREQS_NO_DEPENDENT.get
    ) == {c: 0 for c in PREREQS_NO_DEPENDENT}


def test_unlocked_candidates():
    dag_classified = {
        'A': 'l',
        'B': 'l',
        'C': 'l',
        'D': 'l',
        'E': 'u',
        'F': 'm',
        'G': 'l',
        'H': 'u',
    }

    assert unlocking_potential(
        dag_classified,
        PREREQS.get,
    ) == {'E': 2, 'H': 1}


# tests for task_selection


@pytest.mark.parametrize(
    'consec_failures, expected',
    [
        ({'E': 0, 'H': 4}, [tasks['H']['lesson']]),
        ({'E': 3, 'H': 2}, [tasks['F']['review']]),
    ],
)
def test_task_selection_struggling(consec_failures, expected):
    """covers struggling concepts. prereq and lesson fallback"""

    potential_concepts = {'E': 2, 'H': 1}

    is_studied = {'E': True, 'H': True}
    is_never_mastered = {'E': True, 'H': True}
    mastery = {'E': 0.6, 'H': 0.2}

    assert (
        task_selection(
            potential_concepts,
            mastery.get,
            lambda concept, t: tasks[concept][t],
            is_studied.get,
            is_never_mastered.get,
            consec_failures.get,
            PREREQS.get,
        )
        == expected
    )


def test_task_selection_normal():
    """normal branch of the task selection"""
    potential_concepts = {'E': 2, 'H': 1}
    is_studied = {'E': True, 'H': False}
    consec_failures = {'E': 0, 'H': 0}
    is_never_mastered = {'E': True, 'H': False}
    mastery = {'E': 0.6, 'H': 0.5}

    assert task_selection(
        potential_concepts,
        mastery.get,
        lambda concept, t: tasks[concept][t],
        is_studied.get,
        is_never_mastered.get,
        consec_failures.get,
        PREREQS.get,
    ) == [tasks['E']['review'], tasks['H']['quick_review']]
