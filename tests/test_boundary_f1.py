"""Cut matching in boundary_f1 is a maximum matching, not greedy in prediction order."""
from rea_video.evaluate import boundary_f1


def test_a_prediction_covering_two_cuts_does_not_steal_the_only_one_the_next_reaches():
    # 0.08 reaches both labelled cuts and is closer to 0.1; 0.19 only reaches 0.1.
    # Greedy matching gave tp=1, fp=1, fn=1 (F1 0.5) for two cuts that were both found.
    out = boundary_f1([0.08, 0.19], [0.0, 0.1], tol=0.1)
    assert out == {"precision": 1.0, "recall": 1.0, "f1": 1.0, "tp": 2, "fp": 0, "fn": 0}


def test_transition_spans_still_match_inside_the_span():
    out = boundary_f1([1.0], [1.4], tol=0.1, spans=[(0.8, 1.5)])
    assert out["tp"] == 1 and out["fp"] == 0


def test_ignored_boundary_is_neither_right_nor_wrong():
    out = boundary_f1([5.0], [0.0], tol=0.1, ignore=[5.05])
    assert out["tp"] == 0 and out["fp"] == 0 and out["fn"] == 1


def test_unmatched_prediction_is_a_false_positive():
    out = boundary_f1([0.0, 5.0], [0.0], tol=0.1)
    assert out["tp"] == 1 and out["fp"] == 1 and out["fn"] == 0
