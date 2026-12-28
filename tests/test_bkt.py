import pytest
from engine.bkt import update_mastery, get_mastery_status, format_mastery_change


def test_correct_answer_increases_mastery(bkt_config):
    result = update_mastery(0.50, True, 1.0, bkt_config)
    assert result["updated_mastery"] > 0.50
    assert 0.0 <= result["updated_mastery"] <= 1.0


def test_wrong_answer_decreases_mastery_from_midpoint(bkt_config):
    result = update_mastery(0.50, False, 1.0, bkt_config)
    assert result["updated_mastery"] < 0.50


def test_rapid_weight_makes_smaller_change(bkt_config):
    normal = update_mastery(0.50, True, 1.0, bkt_config)
    rapid = update_mastery(0.50, True, 0.25, bkt_config)
    assert abs(rapid["mastery_change"]) < abs(normal["mastery_change"])


def test_mastery_statuses(bkt_config):
    assert get_mastery_status(0.30, 3, bkt_config) == "Weak"
    assert get_mastery_status(0.65, 3, bkt_config) == "Developing"
    assert get_mastery_status(0.85, 3, bkt_config) == "Strong"
    assert get_mastery_status(0.85, 2, bkt_config) == "Not enough data"


def test_mastery_change_display():
    assert format_mastery_change(0.06) == "+6"
    assert format_mastery_change(-0.06) == "-6"


def test_invalid_slip_guess_sum_is_rejected(bkt_config):
    bkt_config["p_s"] = 0.80
    bkt_config["p_g"] = 0.25
    with pytest.raises(ValueError):
        update_mastery(0.50, True, 1.0, bkt_config)
