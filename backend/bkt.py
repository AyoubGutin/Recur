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
"""

from dataclasses import dataclass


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


def predict(p_prior: float, BKTPARAMS, is_correct: bool) -> float:

    def predict_correct() -> float:
        return (BKTPARAMS.p_guess * (1 - p_prior)) + ((1 - BKTPARAMS.p_slip) * p_prior)

    def predict_incorrect() -> float:
        return ((1 - BKTPARAMS.p_guess) * (1 - p_prior)) + (BKTPARAMS.p_slip * p_prior)

    if is_correct:
        return predict_correct()
    else:
        return predict_incorrect()


def bkt_update(p_prior: float, BKTPARAMS, is_correct: bool) -> float:
    """Takes in 4 parameters for the knowledge tracing - equation 1

    Parameters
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
        p_right = predict(p_prior, BKTPARAMS, is_correct)
        p_posterior = ((1 - BKTPARAMS.p_slip) * p_prior) / p_right
    else:
        # If a user got the answer wrong, they either know it and slipped, or do not know it and answered wrong
        p_wrong = predict(p_prior, BKTPARAMS, is_correct)
        p_posterior = (BKTPARAMS.p_slip * p_prior) / p_wrong

    # New mastery is probability they mastered it + probability they haven't and learned it due to attempting the question
    return p_posterior + (1 - p_posterior) * BKTPARAMS.p_transit
