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
