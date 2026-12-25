"""
Module responsible for propagation of mastery

Responsibilities:

- Positive direction only
- Strongest cumulative relationship strength to each ancestor
- indirect mastery credit
"""

from collections.abc import Callable, Iterable


def mastery_gain(before: float, after: float):
    if after > before:
        return after - before
    else:
        return 0


def strongest_paths(
    concept,
    topological_sorted: Iterable,
    fetch_strength: Callable,
    fetch_prerequisites: Callable,
):
    """Maximum path strengths to ancestors using dynamic programming"""
    strongest = {concept: 1.0}

    for c in topological_sorted:
        if c not in strongest:
            continue

        prereqs = fetch_prerequisites(c)

        for prereq in prereqs:
            s = fetch_strength(c, prereq)
            cum_s = strongest[c] * s

            strongest[prereq] = max(strongest.get(prereq, 0.0), cum_s)


def propagation_heuristic(ancestor_mastery: float, mastery_gain: float, s: float):
    """
    Parameters
    ----------
    ancestor_mastery : float
        The ancestor's current mastery
    mastery_gain : float
        The concept's positive mastery gain
    s : float
        The strongest path strength
    """

    return ancestor_mastery + (1 - ancestor_mastery) * mastery_gain * s
