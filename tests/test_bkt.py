from random import Random

import pytest

from backend.bkt import BKTParams, bkt_update, log_likelihood, fit_params


def _simulate_sequences(
    params: BKTParams, n_students: int, n_questions: int, seed: int
) -> list[list[bool]]:
    """Holds the true binary state `knows` and flips weighted coins for slip, guess and transition learning for each student

    Generates a syntethic sequence of question results for students

    1) generates a binary value for knowing a concept, based on a random number being in the p_initial zone
    2) checks whether if a student knows it, is a random number out of the slip zone, if so append True
    3) checks whether if a student does not know it, is a random number in the guess zone, if so append True.
    4) checks whether if a student does not know it, have they learned it after the question

    Parameters
    ----------
    params : BKTParams
        The set of parameters the synthetic sequence is based on
    n_students : int
        Number of students wished to simulate on
    n_questions : int
        Number of questions wished to simulate on
    seed : int
        Reproducible seed for the random numbers

    Returns
    -------
    list[list[bool]]
        The synthetic sequence generated
    """

    rng = Random(seed)  # [0.0, 1.0]
    sequences = []
    for _ in range(n_students):
        knows = rng.random() < params.p_initial
        student_sequence = []
        for _ in range(n_questions):
            if knows:
                student_sequence.append(rng.random() >= params.p_slip)
            else:
                student_sequence.append(rng.random() < params.p_guess)
                knows = rng.random() < params.p_transit  # learning transition

        sequences.append(student_sequence)
    return sequences


def test_fit_params_recovers_synthetic_params():
    """A simulation of 500 students, with 10 questions each.

    Testing whether the parameter fitting is close to the true parameters
    """
    params = BKTParams(0.2, 0.25, 0.1, 0.2)
    sequences = _simulate_sequences(params, 500, 10, 42)
    fitted = fit_params(sequences)
    print(fitted)

    assert fitted.p_initial == pytest.approx(params.p_initial)
    assert fitted.p_transit == pytest.approx(params.p_transit)
    assert fitted.p_guess == pytest.approx(params.p_guess)
    assert fitted.p_slip == pytest.approx(params.p_slip)


# Log Likelihood
def test_happy_log_likelihood():
    params = BKTParams(0.3, 0.1, 0.1, 0.15)
    sequences = [[True, False], [False, True]]
    total_ll = -4.049285457
    assert log_likelihood(sequences, params) == pytest.approx(total_ll)


# BKT Update
def test_happy_bkt_update():
    params = BKTParams(0.2, 0.2, 0.1, 0.25)

    # learning for right/wrong questions
    p_t_right = 0.5789473684  # 11/19
    p_t_wrong = 0.2258064516  # 7/31

    assert bkt_update(params.p_initial, params, True) == pytest.approx(p_t_right)
    assert bkt_update(params.p_initial, params, False) == pytest.approx(p_t_wrong)


def test_sad_bkt_params_sg():
    with pytest.raises(ValueError):
        BKTParams(0.2, 0.2, 0.6, 0.5)


def test_sad_bkt_params_neg():
    with pytest.raises(ValueError):
        BKTParams(-0.3, 0.2, 0.1, 0.5)
