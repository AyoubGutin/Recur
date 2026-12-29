import pytest

from backend.dag import (
    MASTERY_THRESHOLD,
    classify_concept,
    classify_dag,
    get_ancestors,
    is_mastered,
    is_unlocked,
    validate,
)

DUMMY_PREREQ_UNMET = (0.9, 0.85, 0.2)
DUMMY_PREREQ_MET = (0.9, 0.85, 0.9)


def test_mastered():
    assert is_mastered(MASTERY_THRESHOLD)
    assert not is_mastered(MASTERY_THRESHOLD - 0.001)
    assert is_mastered(MASTERY_THRESHOLD + 0.001)


def test_is_unlocked():
    assert not is_unlocked(MASTERY_THRESHOLD - 0.001, DUMMY_PREREQ_UNMET)
    assert not is_unlocked(MASTERY_THRESHOLD, DUMMY_PREREQ_UNMET)
    assert not is_unlocked(MASTERY_THRESHOLD, DUMMY_PREREQ_MET)
    assert not is_unlocked(MASTERY_THRESHOLD, ())

    assert is_unlocked(MASTERY_THRESHOLD - 0.001, DUMMY_PREREQ_MET)
    assert is_unlocked(MASTERY_THRESHOLD - 0.001, ())


def test_classify_concept():

    assert classify_concept(MASTERY_THRESHOLD, DUMMY_PREREQ_UNMET) == 'm'
    assert classify_concept(MASTERY_THRESHOLD, DUMMY_PREREQ_MET) == 'm'

    assert classify_concept(MASTERY_THRESHOLD - 0.001, DUMMY_PREREQ_MET) == 'u'
    assert classify_concept(MASTERY_THRESHOLD - 0.001, ()) == 'u'

    assert classify_concept(MASTERY_THRESHOLD - 0.001, DUMMY_PREREQ_UNMET) == 'l'


def test_classify_dag():
    mastery = {'A': 0.8, 'B': 0.5, 'C': 0.3}
    prerequisites = {
        'A': (),
        'B': ('A',),
        'C': ('B',),
    }

    assert classify_dag(mastery, mastery.get, prerequisites.get) == {
        'A': 'm',
        'B': 'u',
        'C': 'l',
    }


def test_get_ancestors():
    prerequisites = {'A': (), 'B': ('A',), 'C': ('A',), 'D': ('B', 'C')}

    assert get_ancestors('D', prerequisites.get) == {'B', 'C', 'A'}
    assert get_ancestors('A', prerequisites.get) == set()
    assert get_ancestors('B', prerequisites.get) == {'A'}


def test_validate():
    valid_cycle = {'A': (), 'B': ('A',), 'C': ('A',), 'D': ('B', 'C')}  # diamond graph
    invalid_cycle = {'A': ('B',), 'B': ('A',), 'C': ('A',), 'D': ('B', 'C')}  # loop
    valid_cycle_2 = {
        'A': (),
        'B': ('A',),
        'C': ('A',),
        'D': ('B', 'C', 'A'),
    }  # redundant a -> d, but still valid. changes conditions of locked
    invalid_cycle_3 = {
        'A': (),
        'B': ('A'),
        'C': ('E'),
        'D': ('C'),
        'E': ('C'),
    }  # disconnected loop

    assert validate(valid_cycle, valid_cycle.get)
    assert not validate(invalid_cycle, invalid_cycle.get)
    assert validate(valid_cycle_2, valid_cycle_2.get)
    assert not validate(invalid_cycle_3, invalid_cycle_3.get)
