"""Elo-style dual rating updates for learners and questions."""
from math import isfinite

def update_ratings(
    learner_rating: float,
    question_rating: float,
    response_score: float,
    evidence_weight: float,
    learner_answer_count: int,
    question_response_count: int,
    config: dict,
) -> dict:
    """Update learner and item ratings using the PRD's dual Elo equations.

    Counts are the number of responses BEFORE the current response:
    learner_answer_count=0 means this is the learner's first answer in the topic.
    """
    if learner_answer_count < 0 or question_response_count < 0:
        raise ValueError("Response counts cannot be negative")
    if not 0.0 <= response_score <= 1.0:
        raise ValueError("response_score must be between 0 and 1")
    if not 0.0 <= evidence_weight <= 1.0:
        raise ValueError("evidence_weight must be between 0 and 1")
    if not isfinite(learner_rating) or not isfinite(question_rating):
        raise ValueError("Ratings must be finite numbers")

    previous_learner_rating = float(learner_rating)
    previous_question_rating = float(question_rating)

    scale = float(config["scale"])
    if scale <= 0:
        raise ValueError("Elo scale must be greater than zero")

    expected_probability = 1.0 / (
        1.0 + 10.0 ** ((previous_question_rating - previous_learner_rating) / scale)
    )

    k_cfg = config["k_learner"]
    if learner_answer_count < 5:
        k_learner = float(k_cfg["first5"])
    elif learner_answer_count < 15:
        k_learner = float(k_cfg["until15"])
    else:
        k_learner = float(k_cfg["after"])

    item_cfg = config["k_item"]
    k_item = (
        float(item_cfg["early"])
        if question_response_count < 30
        else float(item_cfg["mature"])
    )

    difference = response_score - expected_probability
    updated_learner_rating = (
        previous_learner_rating + k_learner * evidence_weight * difference
    )

    update_item_ratings = bool(config.get("update_item_ratings", True))
    updated_question_rating = previous_question_rating
    if update_item_ratings:
        updated_question_rating = (
            previous_question_rating - k_item * evidence_weight * difference
        )

    return {
        "previous_learner_rating": previous_learner_rating,
        "updated_learner_rating": updated_learner_rating,
        "previous_question_rating": previous_question_rating,
        "updated_question_rating": updated_question_rating,
        "expected_probability": expected_probability,
        "k_learner": k_learner,
        "k_item": k_item,
    }
