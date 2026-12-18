"""
Module responsible for holding the BKT engine.

Updates a users mastery given existing mastery, and new evidence.

https://doi.org/10.1007/BF01099821

Invariants:

- slip + guess < 1
- slip and guess (0, 1)
- other parameters [0, 1]

Structure of file

- predict: predictors for a student getting an answer correct or incorrect.
- bkt_update: updates a belief about the users mastery
- log_likelihood: scores candidate parameters
"""

import math
from dataclasses import dataclass
from itertools import product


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


def log_likelihood(sequences: list[list[bool]], params: BKTParams) -> float:
    """
    Scoring a learners parameters against the real student observations.

    For example, [False, False, True, True]. A bad set of parameters could claim students already know it -> log penalty is high.
    Good set of parameters would have a tiny penalty.

    log P(Q1 = True, Q2 = False) = log P(Q1 = True) + log P(Q2 = False | Q1 = True)
    """
    total_ll = 0.0
    for observations in sequences:
        p_prior = params.p_initial
        for obs in observations:
            p_obs = predict(p_prior, params, obs)  # predict
            ll = math.log(p_obs)
            total_ll += ll
            p_prior = bkt_update(p_prior, params, obs)

    return total_ll


def predict(p_prior: float, params: BKTParams, is_correct: bool) -> float:
    """
    Proability of one ovservation ([0, 1]), given a prior belief and other parameters.

    finish docstring
    """

    def predict_correct() -> float:
        return (params.p_guess * (1 - p_prior)) + ((1 - params.p_slip) * p_prior)

    def predict_incorrect() -> float:
        return ((1 - params.p_guess) * (1 - p_prior)) + (params.p_slip * p_prior)

    if is_correct:
        return predict_correct()
    else:
        return predict_incorrect()


def fit_params(sequences: list[list[bool]]) -> BKTParams:
    """
    finds the parameters that most likely represent pooled learners sequences for a concept, using grid search
    """
    if not sequences or all(not s for s in sequences):
        raise ValueError('Sequence is empty.')

    best_ll = -math.inf
    best_params = BKTParams(0, 0, 0, 0)

    if not sequences or all(not s for s in sequences):
        raise ValueError('Sequence is empty.')

    p_initials = [i / 10 for i in range(1, 10)]
    p_transits = [i / 100 for i in range(5, 100, 5)]
    p_slips = [i / 100 for i in range(5, 50, 5)]
    p_guesses = [i / 100 for i in range(5, 50, 5)]

    for p_initial, p_transit, p_slip, p_guess in product(
        p_initials, p_transits, p_slips, p_guesses
    ):
        params = BKTParams(p_initial, p_transit, p_slip, p_guess)
        ll = log_likelihood(sequences, params)
        if ll > best_ll:
            best_ll = ll
            best_params = params

    print(best_ll)
    return best_params


def bkt_update(p_prior: float, params: BKTParams, is_correct: bool) -> float:
    """Takes in 4 parameters for the knowledge tracing - equation 1

    Parameters (update to do)
    ----------
    p_initial : float
        The probability a concept is in the mastered state prior to new evidence
    p_transit: float
        The probability a concept will make the transition from unmastered to mastered,
        following the new evidence
    p_slip: float
        The probability a student will make a mistake if a concept is mastered
    p_guess: float
        The probability a student will guess correctly if a concept is unmastered
    is_correct: bool
        Whether the student has answered the question right

    Returns
    -------
    float
        The new posterior, the probability a student has learned the concept,
        following the new evidence

    Raises
    ------
    ValueError
        If the invariants are violated
    """

    # Checking invariant
    if not (0.0 <= p_prior <= 1.0):
        raise ValueError('p_prior must be [0, 1]')

    if is_correct:
        # If a user got the answer right, they either don't know it and guessed, or know it and answered right
        p_right = predict(p_prior, params, is_correct)
        p_posterior = ((1 - params.p_slip) * p_prior) / p_right
    else:
        # If a user got the answer wrong, they either know it and slipped, or do not know it and answered wrong
        p_incorrect = predict(p_prior, params, is_correct)
        p_posterior = (params.p_slip * p_prior) / p_incorrect

    # New mastery is probability they mastered it + probability they haven't and learned it due to attempting the question
    return p_posterior + (1 - p_posterior) * params.p_transit
