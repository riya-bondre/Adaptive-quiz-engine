from engine.behaviour import (
    classify_response,
    cap_response_time,
    get_updated_expected_time,
    milliseconds_to_seconds,
    summarize_session_behaviour,
)

def test_rapid_guess_has_low_weight(behaviour_config):
    result = classify_response(True, 2, 20, "easy", 0.4, behaviour_config)
    assert result["behaviour"] == "Rapid guess"
    assert result["is_rapid"] is True
    assert result["evidence_weight"] == 0.25


def test_fluent_answer(behaviour_config):
    result = classify_response(True, 8, 20, "medium", 0.4, behaviour_config)
    assert result["behaviour"] == "Fluent"
    assert result["response_score"] == 1.0


def test_solid_answer(behaviour_config):
    result = classify_response(True, 15, 20, "medium", 0.4, behaviour_config)
    assert result["behaviour"] == "Solid"


def test_hesitant_answer(behaviour_config):
    result = classify_response(True, 31, 20, "hard", 0.4, behaviour_config)
    assert result["behaviour"] == "Hesitant"
    assert result["response_score"] == 0.85


def test_possible_slip_only_for_wrong_normal_easy_high_mastery(behaviour_config):
    result = classify_response(False, 10, 20, "easy", 0.85, behaviour_config)
    assert result["behaviour"] == "Possible slip"


def test_wrong_normal_low_mastery_is_struggling(behaviour_config):
    result = classify_response(False, 10, 20, "easy", 0.50, behaviour_config)
    assert result["behaviour"] == "Struggling"


def test_wrong_slow_is_struggling_not_slip(behaviour_config):
    result = classify_response(False, 31, 20, "easy", 0.90, behaviour_config)
    assert result["behaviour"] == "Struggling"


def test_ms_conversion():
    assert milliseconds_to_seconds(2500) == 2.5


def test_expected_time_updates_after_20_responses(behaviour_config):
    history = [
        {"is_correct": True, "response_time_sec": 10, "is_rapid": False}
        for _ in range(20)
    ]
    assert get_updated_expected_time(15, history, behaviour_config) == 10

def test_session_summary_warnings(behaviour_config):
    responses = [
        {"is_rapid": True, "selected_option": "A"},
        {"is_rapid": True, "selected_option": "A"},
        {"is_rapid": True, "selected_option": "A"},
        {"is_rapid": False, "selected_option": "A"},
    ]
    result = summarize_session_behaviour(responses, behaviour_config)
    assert result["effort_score"] == 0.25
    assert result["effort_reliable"] is False
    assert result["rapid_streak_warning"] is True
    assert result["pattern_guessing_warning"] is True


def test_classify_accepts_full_yaml_config_with_response_score_under_elo(behaviour_config, elo_config):
    full_config = {
        "behaviour": behaviour_config,
        "elo": {
            **elo_config,
            "response_score": {
                "correct_normal": 1.0,
                "correct_fast": 1.0,
                "correct_slow": 0.85,
                "wrong": 0.0,
            },
        },
    }
    result = classify_response(True, 31, 20, "hard", 0.4, full_config)
    assert result["response_score"] == 0.85

def test_response_time_is_capped(behaviour_config):
    result = cap_response_time(150, 20, behaviour_config)
    assert result == 100


def test_response_time_below_cap_remains_unchanged(behaviour_config):
    result = cap_response_time(50, 20, behaviour_config)
    assert result == 50