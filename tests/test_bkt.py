from backend.bkt import bkt_update
import pytest


def test_happy_bkt_update():
    p_init = 0.2
    p_slip = 0.1
    p_guess = 0.25
    p_transit = 0.2

    # learning for right/wrong questions
    p_t_right = 0.5789473684  # 11/19
    p_t_wrong = 0.2258064516  # 7/31

    assert bkt_update(p_init, p_transit, p_slip, p_guess, True) == pytest.approx(
        p_t_right
    )
    assert bkt_update(p_init, p_transit, p_slip, p_guess, False) == pytest.approx(
        p_t_wrong
    )


def test_sad_bkt_update_sg():
    with pytest.raises(ValueError):
        bkt_update(0.2, 0.2, 0.6, 0.5, True)  # slip + guess >= invariant


def test_sad_bkt_update_neg():
    with pytest.raises(ValueError):
        bkt_update(-0.3, 0.2, 0.1, 0.5, True)
