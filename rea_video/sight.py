"""What a reader really receives of a clip: how many frames a second, and whether the sound comes through.

An endpoint can take a video without error and hand its model one frame a second, a single still, or a picture with no
sound, and the model answers all the same. Names and documentation do not say which, and two models behind one address
can differ. So a reader is shown a four-second clip once, a new letter every tenth of a second and three beeps, and is
asked what it saw and heard. The letters it writes in the right order are the frames it got.

The result is kept per address and model ($REA_VIDEO_HOME/readers.json, KEEP_DAYS), so it costs one short question the
first time. When the question cannot be put (the service is down) nothing changes and it is asked again on the next run.
REA_VLM_PROBE=0 turns it off.

An agent that looks for itself (`rea-video sight`) is asked the same way, with letters drawn for the occasion: it says what
it can open, and one that says video shows what it got. `rea-video review --by` then hands it clips or pictures.
"""
from __future__ import annotations

import json
import os
import random
import re
import tempfile
import time
from pathlib import Path

import cv2
import numpy as np

from .util import LOG

LETTERS = "WJMZXTARHXBFDMSHNUDVHAGPJFNFCEWFREKALGUF"
SECONDS = 4.0
BEEPS = 3
ASK_FPS = 10.0    # the frame rate asked for, where a reader can be asked for one
SEES_MOTION = 0.5  # frames a second below which a clip is no better than its key frames
KEEP_DAYS = 30
KEEP_LOW_DAYS = 1  # a poor result may have been a bad moment of the service
QUESTION = ("视频里依次闪过一个个大写字母，声音里可能有几声短促的「滴」。按出现顺序写出你真正看到的每一个字母，看到几个写几个，不要编；"
            "再写听到几声「滴」，没有声音写 0。只输出 JSON：{\"letters\": \"...\", \"beeps\": 0}")


def enabled() -> bool:
    return os.getenv("REA_VLM_PROBE", "1").strip().lower() not in {"0", "false", "no", "off"}


def test_clip(out: Path, letters: str = LETTERS) -> Path:
    """The letters and the beeps as an mp4."""
    from .media import _run_ffmpeg

    with tempfile.TemporaryDirectory(prefix="rea-sight-") as tmp:
        for i, c in enumerate(letters):
            im = np.full((360, 360, 3), 40, np.uint8)
            cv2.putText(im, c, (90, 270), cv2.FONT_HERSHEY_SIMPLEX, 8, (255, 255, 255), 18)
            cv2.imwrite(f"{tmp}/{i:03d}.png", im)
        sr = 16000
        x = np.zeros(int(SECONDS * sr), np.float32)
        tone = 0.5 * np.sin(2 * np.pi * 880 * np.arange(int(0.18 * sr)) / sr)
        for k in range(BEEPS):
            a = int((0.35 + 0.7 * k) * sr)
            x[a:a + len(tone)] = tone
        x.tofile(f"{tmp}/s.f32")
        _run_ffmpeg(["ffmpeg", "-v", "error", "-nostdin", "-y", "-framerate", str(len(letters) / SECONDS), "-i", f"{tmp}/%03d.png",
                     "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", f"{tmp}/s.f32", "-r", "30", "-c:v", "libx264",
                     "-pix_fmt", "yuv420p", "-c:a", "aac", str(out)], "sight test clip")
    return out


def score(answer: dict, letters: str = LETTERS) -> dict:
    """{"fps": frames a second it received, "hears": bool}. Letters out of order are guesses and do not count."""
    said = re.sub(r"[^A-Z]", "", str(answer.get("letters") or "").upper())
    at = right = 0
    for c in said:
        k = letters.find(c, at)
        if k >= 0:
            right, at = right + 1, k + 1
    if len(said) > 2 * right:
        right = 0
    beeps = re.search(r"-?\d+", str(answer.get("beeps") or 0))
    return {"fps": round(right / SECONDS, 2), "hears": bool(beeps) and int(beeps.group()) > 0}


def _file() -> Path:
    from .memory import home

    return home() / "readers.json"


def _kept() -> dict:
    try:
        got = json.loads(_file().read_text(encoding="utf-8"))
        return got if isinstance(got, dict) else {}
    except (OSError, ValueError):
        return {}


def _keep(name: str, row: dict) -> None:
    path = _file()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_file = path.with_name(f"{path.name}.{os.getpid()}.part")
    tmp_file.write_text(json.dumps({**_kept(), name: {**row, "at": int(time.time())}}, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp_file.replace(path)


def agent_sight(by: str) -> dict | None:
    """What the agent of this name can look at, {"sees": "video|pictures|none", "fps", "hears"}, or None when not known."""
    got = _kept().get(f"agent: {by}")
    if not isinstance(got, dict) or "sees" not in got or time.time() - float(got.get("at") or 0) > KEEP_DAYS * 86400:
        return None
    return {k: got.get(k) for k in ("sees", "fps", "hears")}


def agent_test(by: str, out: Path) -> Path:
    """The test clip for this agent, its letters kept until the answer comes."""
    letters: list[str] = []
    while len(letters) < len(LETTERS):
        c = random.choice("ABCDEFGHJKLMNPRSTUVWXYZ")
        if c not in letters[-3:]:
            letters.append(c)
    _keep(f"test: {by}", {"letters": "".join(letters)})
    out.parent.mkdir(parents=True, exist_ok=True)
    return test_clip(out, "".join(letters))


def agent_says(by: str, sees: str, letters: str = "", beeps: int = 0) -> dict:
    """Keep what the agent said it can open, or what the test showed when it says video. Raises LookupError without a test."""
    row = {"sees": sees, "fps": 0.0, "hears": False}
    if sees == "video":
        entry = _kept().get(f"test: {by}")
        shown = entry.get("letters") if isinstance(entry, dict) else None
        if not shown:
            raise LookupError(by)
        got = score({"letters": letters, "beeps": beeps}, shown)
        row = {"sees": "video" if got["fps"] >= SEES_MOTION else "pictures", **got}
    _keep(f"agent: {by}", row)
    return row


def measure(name: str, ask) -> dict | None:
    """The reader's sight, from the file or by asking. ``ask(question, clip)`` returns its answer. None: could not ask."""
    if not enabled():
        return None
    got = _kept().get(name)
    days = KEEP_DAYS if isinstance(got, dict) and (got.get("fps") or 0) >= SEES_MOTION else KEEP_LOW_DAYS
    if isinstance(got, dict) and "fps" in got and time.time() - float(got.get("at") or 0) < days * 86400:
        return got
    try:
        with tempfile.TemporaryDirectory(prefix="rea-sight-") as tmp:
            clip = test_clip(Path(tmp) / "test.mp4")
            for again in ("", "\n（请再仔细看一遍）"):  # a poor result is asked a second time before it counts
                answer = ask(QUESTION + again, clip)
                if not isinstance(answer, dict) or "letters" not in answer:
                    raise ValueError("it did not answer the question")
                sight = score(answer)
                if sight["fps"] >= SEES_MOTION:
                    break
    except Exception as exc:  # noqa: BLE001  the run goes on as if it had not been asked
        LOG.warning("could not check what %s receives of a clip: %s", name, str(exc)[:120])
        return None
    LOG.info("%s receives %.1f frames a second of a clip, %s", name, sight["fps"], "with sound" if sight["hears"] else "no sound")
    try:
        _keep(name, sight)
    except OSError as exc:
        LOG.debug("sight not kept: %s", exc)
    return sight


class WithBackup:
    """A named reader, and the one asked when it cannot answer. A reader that fails twice in a row before it ever answered
    (not signed in, not installed) is not asked again in this run."""

    def __init__(self, first, backup):
        self.first, self.backup = first, backup
        self.failed = 0
        self.answered = False

    @property
    def _dead(self) -> bool:
        return not self.answered and self.failed >= 2

    @property
    def media(self) -> str:
        return self.backup.media if self._dead else self.first.media

    @property
    def takes_rate(self) -> bool:
        return getattr(self.backup if self._dead else self.first, "takes_rate", False)

    @property
    def hears_sound(self) -> bool:
        return getattr(self.backup if self._dead else self.first, "hears_sound", True)

    def describe(self) -> str:
        return self.backup.describe() if self._dead else self.first.describe()

    def ask_json(self, prompt: str, media: list, max_tokens: int = 4096) -> dict:
        if not self._dead:
            try:
                got = self.first.ask_json(prompt, media, max_tokens=max_tokens)
                self.answered = True
                return got
            except Exception as exc:  # noqa: BLE001
                self.failed += 2 if getattr(exc, "signed_out", False) else 1
                LOG.warning("%s could not answer (%s); asking %s", self.first.describe(), str(exc)[:100], self.backup.describe())
        return self.backup.ask_json(prompt, media, max_tokens=max_tokens)
