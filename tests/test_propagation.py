import pytest
from backend.propagation import (
    mastery_gain,
    propagation_heuristic,
    strongest_paths,
    propagate,
)

TOPOLOGICAL_SORTED_1 = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']
TOPOLOGICAL_SORTED_2 = ['A', 'B', 'D', 'C', 'E', 'F', 'G', 'H']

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

STRENGTHS = {
    ('A', 'B'): 0.8,
    ('B', 'C'): 0.9,
    ('B', 'D'): 0.7,
    ('C', 'E'): 0.4,
    ('D', 'E'): 0.6,
    ('E', 'F'): 0.3,
    ('G', 'H'): 0.8,
}


def fetch_strength(concept, prereq):
    return STRENGTHS[(concept, prereq)]


def test_mastery_gain():
    assert mastery_gain(0.5, 0.8) == pytest.approx(0.3)
    assert mastery_gain(0.8, 0.5) == pytest.approx(0)


def test_strongest_paths():
    assert strongest_paths(
        'A', TOPOLOGICAL_SORTED_1, fetch_strength, PREREQS.get
    ) == pytest.approx(
        {
            'A': 1.0,
            'B': 0.8,
            'C': 0.72,
            'D': 0.56,
            'E': 0.336,  # other path is 0.288
            'F': 0.1008,
        }
    )

    assert strongest_paths(
        'A', TOPOLOGICAL_SORTED_2, fetch_strength, PREREQS.get
    ) == pytest.approx(
        {
            'A': 1.0,
            'B': 0.8,
            'C': 0.72,
            'D': 0.56,
            'E': 0.336,  # other path is 0.288
            'F': 0.1008,
        }
    )


def test_propagation_heuristic():
    assert propagation_heuristic(0.5, 0.2, 0.3) == pytest.approx(0.53)
    assert propagation_heuristic(0, 0.5, 1.0) == pytest.approx(0.5)


def test_propagate():
    mastery = {
        'A': 0.4,
        'B': 0.8,
        'C': 0.86,
        'D': 0.8,
        'E': 0.84,
        'F': 0.9,
        'H': 0.6,
        'G': 0.4,
    }

    updated_mastery = {
        'B': 0.848,
        'C': 0.89024,
        'D': 0.8336,
        'E': 0.856128,
        'F': 0.903024,
    }

    assert propagate(
        'A', 0.1, 0.4, mastery.get, TOPOLOGICAL_SORTED_1, fetch_strength, PREREQS.get
    ) == pytest.approx(updated_mastery)
