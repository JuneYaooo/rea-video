"""The shots of a video laid out for an agent that watches video itself.

A viewer that takes one frame a second gets nothing out of a one-second shot at normal speed, and one file per shot costs
a tool call each. So the shots are put one after another in a few short clips: every shot as the same steps in time, each
step held just long enough for this viewer to receive it, with the shot's number and the original second written above
the picture. The sound goes with the whole video at normal speed (``whole``), since a held picture has none.
"""
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

import cv2
import numpy as np

from .media import cut_clip, iter_frames, video_info

STEPS_A_SECOND = 6.0  # an act or a move shows at this rate
STEPS = (4, 16)       # steps shown of one shot, at least and at most
STEPS_A_REEL = 72     # a longer clip is watched less closely
MAX_HOLD = 2.0        # seconds one step is held for the slowest viewer that still sees motion
MIN_HOLD = 0.1
WIDTH, BAR = 480, 30


def steps_of(start: float, end: float) -> list[float]:
    """The original seconds shown of one shot, inside it (never the frame of the next one)."""
    n = int(np.clip(round((end - start) * STEPS_A_SECOND), *STEPS))
    return [start + (end - start) * (i + 0.5) / n for i in range(n)]


def _groups(shots: list[dict]) -> list[list[tuple[dict, list[float]]]]:
    groups: list[list] = [[]]
    for s in shots:
        steps = steps_of(float(s["start"]), float(s["end"]))
        if groups[-1] and sum(len(x[1]) for x in groups[-1]) + len(steps) > STEPS_A_REEL:
            groups.append([])
        groups[-1].append((s, steps))
    return [g for g in groups if g]


def build(video: Path, shots: list[dict], out: Path, fps: float, sound: bool) -> dict:
    """Writes the reels for a viewer that receives ``fps`` frames a second.
    -> {"whole": path, "reels": [{"file", "shots"}]}, paths relative to ``out``."""
    folder = out / "review_video"
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("reel_*.mp4"):
        old.unlink()
    info = video_info(video)
    cut_clip(video, 0.0, info.duration, folder / "whole.mp4", width=WIDTH, audio=sound)
    groups = _groups(shots)
    hold = float(np.clip(1.0 / max(fps, 0.01), MIN_HOLD, MAX_HOLD))
    wanted = sorted((t, g, i) for g, group in enumerate(groups) for i, t in enumerate([t for _, steps in group for t in steps]))
    names = [[(f"#{s['index']}  {t:.2f}s") for s, steps in group for t in steps] for group in groups]
    reels = []
    with tempfile.TemporaryDirectory(prefix="rea-reel-") as tmp:
        k, last = 0, None

        def put(frame: np.ndarray) -> None:
            _, g, i = wanted[k]
            bar = np.zeros((BAR, frame.shape[1], 3), np.uint8)
            cv2.putText(bar, names[g][i], (8, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.imwrite(f"{tmp}/{g:03d}_{i:04d}.jpg", np.vstack([bar, frame]), [cv2.IMWRITE_JPEG_QUALITY, 92])

        rate = min(info.fps or 30.0, 30.0)
        for n, frame in enumerate(iter_frames(video, info, WIDTH, fps=rate)):
            last = frame
            while k < len(wanted) and int(wanted[k][0] * rate + 1e-6) <= n:
                put(frame)
                k += 1
            if k == len(wanted):
                break
        while last is not None and k < len(wanted):  # the stream ended a little before its stated length
            put(last)
            k += 1
        if last is None:
            return {"whole": "review_video/whole.mp4", "reels": []}
        for g, group in enumerate(groups):
            file = folder / f"reel_{g + 1:02d}.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-framerate", f"{1 / hold:.4f}", "-i", f"{tmp}/{g:03d}_%04d.jpg",
                            "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", "-r", "10", "-c:v", "libx264", "-crf", "24", "-preset", "veryfast",
                            "-pix_fmt", "yuv420p", str(file)], check=True, capture_output=True)
            reels.append({"file": f"review_video/{file.name}", "shots": [s["index"] for s, _ in group]})
    return {"whole": "review_video/whole.mp4", "reels": reels}
