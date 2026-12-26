"""scaled_size never returns a zero width for ffmpeg's scale filter."""
from rea_video.media import VideoInfo, scaled_size


def _info(width, height, rotation=0):
    return VideoInfo(path="x.mp4", width=width, height=height, fps=30.0, duration=1.0,
                     nb_frames=30, vcodec="h264", has_audio=False, rotation=rotation, raw={})


def test_one_pixel_wide_source_scales_to_two_not_zero():
    assert scaled_size(_info(1, 100), 480)[0] == 2


def test_ordinary_sizes_stay_even_and_keep_aspect():
    assert scaled_size(_info(1920, 1080), 480) == (480, 270)
    assert scaled_size(_info(1919, 1079), 480)[0] == 480
