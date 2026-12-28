"""Bayesian Knowledge Tracing (BKT) mastery updates using the PRD formulas."""


def update_mastery(
    previous_mastery: float,
    is_correct: bool,
    evidence_weight: float,
    config: dict,
) -> dict:
    """Update one sub-topic's mastery; all mastery values stay in [0, 1]."""
    if not 0.0 <= previous_mastery <= 1.0:
        raise ValueError("previous_mastery must be between 0 and 1")
    if not isinstance(is_correct, bool):
        raise TypeError("is_correct must be True or False")
    if not 0.0 <= evidence_weight <= 1.0:
        raise ValueError("evidence_weight must be between 0 and 1")

    p_t = float(config["p_t"])
    p_s = float(config["p_s"])
    p_g = float(config["p_g"])
    mastery_min = float(config.get("mastery_min", 0.0))
    mastery_max = float(config.get("mastery_max", 1.0))

    for name, value in (("p_t", p_t), ("p_s", p_s), ("p_g", p_g)):
        if not 0.0 <= value <= 1.0:
            raise ValueError(f"{name} must be between 0 and 1")
    if p_s + p_g >= 1.0:
        raise ValueError("p_s + p_g must be less than 1")
    if not 0.0 <= mastery_min < mastery_max <= 1.0:
        raise ValueError("mastery_min/max must define a valid range within 0..1")

    p_l = float(previous_mastery)

    if is_correct:
        numerator = p_l * (1.0 - p_s)
        denominator = numerator + (1.0 - p_l) * p_g
    else:
        numerator = p_l * p_s
        denominator = numerator + (1.0 - p_l) * (1.0 - p_g)

    if denominator == 0:
        raise ZeroDivisionError("BKT observation probability denominator is zero")

    p_obs = numerator / denominator
    p_new = p_obs + (1.0 - p_obs) * p_t
    p_final = p_l + evidence_weight * (p_new - p_l)
    p_final = min(mastery_max, max(mastery_min, p_final))

    return {
        "previous_mastery": p_l,
        "updated_mastery": p_final,
        "mastery_change": p_final - p_l,
        "observed_knowledge": p_obs,
        "unweighted_mastery": p_new,
    }


def get_mastery_status(mastery: float, attempts: int, config: dict) -> str:
    """Return the PRD mastery status using mastery in 0..1 and attempt count."""
    if not 0.0 <= mastery <= 1.0:
        raise ValueError("mastery must be between 0 and 1")
    if attempts < 0:
        raise ValueError("attempts cannot be negative")

    min_attempts = int(config["min_attempts"])
    weak_below = float(config["weak_below"])
    developing_below = float(config["developing_below"])
    strong_from = float(config["strong_from"])

    if not 0.0 <= weak_below < developing_below <= 1.0:
       raise ValueError("Invalid mastery status thresholds")

    if developing_below != strong_from:
       raise ValueError("developing_below and strong_from must match")

    if attempts < min_attempts:
        return "Not enough data"
    if mastery < weak_below:
        return "Weak"
    if mastery < strong_from:
        return "Developing"
    return "Strong"


def format_mastery_change(mastery_change: float) -> str:
    """Format a 0..1 mastery delta as signed percentage points for display only."""
    return f"{mastery_change * 100:+.0f}"
