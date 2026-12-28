import pytest
from engine.elo import update_ratings


def test_prd_worked_example(elo_config):
    result = update_ratings(
        learner_rating=1000,
        question_rating=1150,
        response_score=1.0,
        evidence_weight=1.0,
        learner_answer_count=0,
        question_response_count=0,
        config=elo_config,
    )
    assert result["expected_probability"] == pytest.approx(0.296, abs=0.002)
    assert result["updated_learner_rating"] == pytest.approx(1028.16, abs=0.1)
    assert result["updated_question_rating"] == pytest.approx(1135.92, abs=0.1)


def test_wrong_answer_decreases_learner_rating(elo_config):
    result = update_ratings(1000, 1000, 0.0, 1.0, 0, 0, elo_config)
    assert result["updated_learner_rating"] < 1000
    assert result["updated_question_rating"] > 1000


def test_slow_correct_uses_085_score(elo_config):
    result = update_ratings(1000, 1000, 0.85, 1.0, 0, 0, elo_config)
    assert result["updated_learner_rating"] > 1000


def test_k_factors_change_after_count_thresholds(elo_config):
    early = update_ratings(1000, 1000, 1.0, 1.0, 0, 0, elo_config)
    later = update_ratings(1000, 1000, 1.0, 1.0, 5, 30, elo_config)
    assert early["k_learner"] == 40
    assert early["k_item"] == 20
    assert later["k_learner"] == 24
    assert later["k_item"] == 10


def test_rapid_weight_reduces_rating_change(elo_config):
    normal = update_ratings(1000, 1150, 1.0, 1.0, 0, 0, elo_config)
    rapid = update_ratings(1000, 1150, 1.0, 0.25, 0, 0, elo_config)
    assert rapid["updated_learner_rating"] - 1000 < normal["updated_learner_rating"] - 1000


def test_item_rating_can_be_disabled(elo_config):
    elo_config["update_item_ratings"] = False
    result = update_ratings(1000, 1150, 1.0, 1.0, 0, 0, elo_config)
    assert result["updated_question_rating"] == 1150
