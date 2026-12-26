"""ASS Dialogue timestamps: H:MM:SS.cc, hours not truncated, centiseconds rounded."""
from rea_video.packaging import _ass_ts


def test_ten_hours_keeps_both_digits():
    assert _ass_ts(36000.0) == "10:00:00.00"


def test_centiseconds_round_instead_of_flooring():
    assert _ass_ts(1.999) == "0:00:02.00"
    assert _ass_ts(61.234) == "0:01:01.23"


def test_negative_clamps_to_zero():
    assert _ass_ts(-3.0) == "0:00:00.00"
