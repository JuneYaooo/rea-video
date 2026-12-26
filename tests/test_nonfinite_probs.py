"""Non-finite label probabilities from an agent / VLM answer must not reach the breakdown.

JSON has no infinity literal, but ``1e999`` parses to ``inf`` in Python, and a model or an
agent writing the answers file can produce it. Left in, ``inf / inf`` stored NaN as a
probability: invalid JSON in breakdown.json and NaN through every fused verdict.
"""
import json
import math

from rea_video.classify import _norm
from rea_video.review import _clean, _clean_split
from rea_video.vlm import normalize_shot_result


def test_review_answer_with_infinite_probability_is_reported_not_stored():
    clean, err = _clean({"label_probs": {"ai_video": float("inf"), "live_action": 1.0}})
    assert clean is None and err


def test_review_answer_with_huge_integer_probability_is_reported_not_raised():
    clean, err = _clean({"label_probs": {"ai_video": 10**400, "live_action": 1.0}})
    assert clean is None and err


def test_split_suggestion_with_infinite_cut_is_reported():
    clean, err = _clean_split({"cuts": [float("inf")], "labels": ["ai_video", "live_action"]})
    assert clean is None and err


def test_vlm_result_with_infinite_probability_normalises_to_finite():
    out = normalize_shot_result({"label_probs": {"ai_video": 1e999, "live_action": 1.0}})
    assert all(math.isfinite(v) for v in out["label_probs"].values())
    assert out["label_probs"]["live_action"] == 1.0
    json.dumps(out["label_probs"], allow_nan=False)  # what breakdown.json must stay


def test_norm_treats_non_finite_weights_as_no_vote():
    out = _norm({"a": float("inf"), "b": float("nan"), "c": 2.0, "d": 1.0})
    assert out == {"a": 0.0, "b": 0.0, "c": 2 / 3, "d": 1 / 3}
