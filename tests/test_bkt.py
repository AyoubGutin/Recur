from backend.bkt import BKTParams, bkt_update, log_likelihood
import pytest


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
