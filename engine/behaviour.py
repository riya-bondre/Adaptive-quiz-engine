from statistics import median


def milliseconds_to_seconds(response_time_ms: float) -> float:
    """Convert the FR-3 response time (milliseconds) to seconds."""
    if response_time_ms < 0:
        raise ValueError("response_time_ms cannot be negative")
    return response_time_ms / 1000.0

def cap_response_time(
    response_time_sec: float,
    expected_time_sec: float,
    config: dict,
) -> float:

    if response_time_sec < 0:
        raise ValueError("response_time_sec cannot be negative")

    if expected_time_sec <= 0:
        raise ValueError("expected_time_sec must be greater than zero")

    multiplier = float(config["response_time_cap_multiplier"])

    if multiplier <= 0:
        raise ValueError("response_time_cap_multiplier must be greater than zero")

    maximum_time = expected_time_sec * multiplier

    return min(response_time_sec, maximum_time)

def classify_response(
    is_correct: bool,
    response_time_sec: float,
    expected_time_sec: float,
    question_difficulty: str,
    current_mastery: float,
    config: dict,
) -> dict:
    """Classify one response and return behaviour, evidence weight and Elo score."""
    if not isinstance(is_correct, bool):
        raise TypeError("is_correct must be True or False")
    if response_time_sec < 0:
        raise ValueError("response_time_sec cannot be negative")
    if expected_time_sec <= 0:
        raise ValueError("expected_time_sec must be greater than zero")
    if not 0.0 <= current_mastery <= 1.0:
        raise ValueError("current_mastery must be between 0 and 1")

    difficulty = question_difficulty.strip().lower()
    if difficulty not in {"easy", "medium", "hard"}:
        raise ValueError("question_difficulty must be easy, medium, or hard")

    # Accept either the full YAML dictionary or just config["behaviour"].
    # In the user's current YAML, response_score is nested under config["elo"].
    behaviour_config = config.get("behaviour", config)
    if "behaviour" in config:
        score_config = config.get("elo", {}).get("response_score", {})
    else:
        score_config = config.get("response_score", {})

    rapid_min_sec = float(behaviour_config["rapid_min_sec"])
    rapid_fraction = float(behaviour_config["rapid_fraction"])
    slow_multiplier = float(behaviour_config["slow_multiplier"])
    fluent_fraction = float(behaviour_config.get("fluent_fraction", 0.60))
    rapid_weight = float(behaviour_config["rapid_weight"])
    normal_weight = float(behaviour_config.get("normal_weight", 1.0))

    rapid_threshold = max(rapid_min_sec, rapid_fraction * expected_time_sec)
    is_rapid = response_time_sec < rapid_threshold
    is_slow = response_time_sec > slow_multiplier * expected_time_sec
    is_normal = not is_rapid and not is_slow

    # FR-3: flag responses over five minutes as distracted and exclude from
    # response-time statistics. The PRD does not prescribe a separate Elo/BKT
    # weight for distracted answers, so this flag does not invent one.
    distracted_limit = float(behaviour_config.get("distracted_time_sec", 300))
    is_distracted = response_time_sec > distracted_limit

    if is_rapid:
        behaviour = "Rapid guess"
        evidence_weight = rapid_weight
    elif is_correct and is_slow:
        behaviour = "Hesitant"
        evidence_weight = normal_weight
    elif is_correct and is_normal and response_time_sec < fluent_fraction * expected_time_sec:
        behaviour = "Fluent"
        evidence_weight = normal_weight
    elif is_correct and is_normal:
        behaviour = "Solid"
        evidence_weight = normal_weight
    elif (
        not is_correct
        and is_normal
        and difficulty == "easy"
        and current_mastery > 0.80
    ):
        behaviour = "Possible slip"
        evidence_weight = normal_weight
    else:
        behaviour = "Struggling"
        evidence_weight = normal_weight

    if is_correct and is_slow:
        response_score = float(score_config.get("correct_slow", 0.85))
    elif is_correct:
        # PRD assigns S=1.0 to correct normal OR fast answers.
        response_score = float(score_config.get("correct_normal", score_config.get("correct_fast", 1.0)))
    else:
        response_score = float(score_config.get("wrong", 0.0))

    return {
        "behaviour": behaviour,
        "is_rapid": is_rapid,
        "is_slow": is_slow,
        "is_normal": is_normal,
        "is_distracted": is_distracted,
        "evidence_weight": evidence_weight,
        "response_score": response_score,
        "rapid_threshold_sec": rapid_threshold,
    }

def get_updated_expected_time(
    author_expected_time_sec: float,
    response_history: list,
    config: dict,
) -> float:
    """Update expected time using capped, correct, non-rapid responses."""

    if author_expected_time_sec <= 0:
        raise ValueError("author_expected_time_sec must be greater than zero")

    eligible_times = [
        cap_response_time(
            float(item["response_time_sec"]),
            author_expected_time_sec,
            config,
        )
        for item in response_history
        if item["is_correct"]
        and not item["is_rapid"]
        and not item.get("is_distracted", False)
    ]

    if len(eligible_times) < int(config.get("expected_time_update_after", 20)):
        return float(author_expected_time_sec)

    return float(median(eligible_times))

def summarize_session_behaviour(responses: list, config: dict) -> dict:
    """Calculate effort score and PRD rapid/same-option streak warnings.

    Each response should contain is_rapid and may contain selected_option.
    """
    total = len(responses)
    rapid_count = sum(bool(item.get("is_rapid", False)) for item in responses)
    effort_score = 1.0 if total == 0 else 1.0 - (rapid_count / total)

    rapid_limit = int(config.get("rapid_streak_limit", 3))
    option_limit = int(config.get("same_option_streak_limit", 4))

    longest_rapid_streak = 0
    current_rapid_streak = 0
    longest_option_streak = 0
    current_option_streak = 0
    previous_option = None

    for item in responses:
        if item.get("is_rapid", False):
            current_rapid_streak += 1
            longest_rapid_streak = max(longest_rapid_streak, current_rapid_streak)
        else:
            current_rapid_streak = 0

        option = item.get("selected_option")
        if option is not None and option == previous_option:
            current_option_streak += 1
        elif option is not None:
            current_option_streak = 1
        else:
            current_option_streak = 0
        previous_option = option
        longest_option_streak = max(longest_option_streak, current_option_streak)

    effort_warning_below = float(config.get("effort_warning_below", 0.70))
    return {
        "total_responses": total,
        "rapid_responses": rapid_count,
        "effort_score": effort_score,
        "effort_reliable": effort_score >= effort_warning_below,
        "rapid_streak_warning": longest_rapid_streak >= rapid_limit,
        "pattern_guessing_warning": longest_option_streak >= option_limit,
        "longest_rapid_streak": longest_rapid_streak,
        "longest_same_option_streak": longest_option_streak,
    }
