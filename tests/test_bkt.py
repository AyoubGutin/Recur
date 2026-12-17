from backend.bkt import BKTParams, predict, bkt_update
import pytest


def test_happy_bkt_update():
    params = BKTParams(0.2, 0.2, 0.1, 0.25)

    # learning for right/wrong questions
    p_t_right = 0.5789473684  # 11/19
    p_t_wrong = 0.2258064516  # 7/31

    assert bkt_update(params.p_initial, params, True) == pytest.approx(p_t_right)
    assert bkt_update(params.p_initial, params, False) == pytest.approx(p_t_wrong)


def test_sad_bkt_update_sg():
    with pytest.raises(ValueError):
        BKTParams(0.2, 0.2, 0.6, 0.5)


def test_sad_bkt_update_neg():
    with pytest.raises(ValueError):
        BKTParams(-0.3, 0.2, 0.1, 0.5)
