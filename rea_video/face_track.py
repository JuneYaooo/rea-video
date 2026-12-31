"""Each face in a shot, followed frame by frame."""
from __future__ import annotations

import math
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np

from . import face_mesh as mesh
from .faces import detect, new_detector
from .media import VideoInfo, iter_frames

LOOK = 0.4        # seconds between searches for new faces
PIC, PIC_EVERY = 256, 0.1  # a close-up this wide (pixels) is kept this often (seconds), for looks()
FACES = 3         # followed at once, the largest first
SMALL_PX = 56     # eye corner to eye corner spans less than ~half of this: too few pixels to read a lid or a brow


class Follow:
    """Fed frames in order; ``tracks`` holds one list of readings per face."""

    def __init__(self, det=None) -> None:
        self.det = det
        self.tracks: list[dict] = []
        self.next_look = -1.0

    def add(self, t: float, frame: np.ndarray) -> None:
        h, w = frame.shape[:2]
        live = [k for k in self.tracks if k["where"] is not None]
        for k in live:
            self._read(k, t, frame)
        if t >= self.next_look:
            self.next_look = t + LOOK
            k = min(1.0, 640 / max(h, w))
            small = cv2.resize(frame, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k < 1 else frame
            for f in detect(small, min_area=0.0015, det=self.det):
                live = [q for q in self.tracks if q["where"] is not None]
                x, y, bw, bh = f["box"]
                cx, cy = (x + bw / 2) * w, (y + bh / 2) * h
                if len(live) >= FACES or f["score"] < 0.7 or max(bw * w, bh * h) < SMALL_PX:
                    continue
                if any(math.hypot(cx - q["where"][0], cy - q["where"][1]) < q["where"][2] / mesh.ROOM / 2 for q in live):
                    continue
                q = {"where": mesh.region_from_box(f["box"], f["landmarks"], w, h), "t": [], "v": [], "form": [], "pose": [], "size": [], "at": [], "span": [], "pics": []}
                if self._read(q, t, frame, twice=True):
                    self.tracks.append(q)

    def _read(self, k: dict, t: float, frame: np.ndarray, twice: bool = False) -> bool:
        got = mesh.read(frame, k["where"])
        if got and twice and got[2] >= mesh.SURE:
            got = mesh.read(frame, mesh.region(got[0]))
        if not got or got[2] < mesh.SURE:
            k["where"] = None
            return False
        p, v, _ = got
        k["where"] = mesh.region(p)
        k["t"].append(t)
        k["v"].append(v)
        k["form"].append(form(p))
        k["pose"].append(pose(p))
        k["size"].append(k["where"][2] / mesh.ROOM)
        if not k["pics"] or t - k["t"][k["pics"][-1][0]] >= PIC_EVERY - 1e-3:
            k["pics"].append((len(k["t"]) - 1, cv2.imencode(".jpg", mesh.cut(frame, k["where"], PIC), [1, 90])[1]))
        h, w = frame.shape[:2]
        k["at"].append((k["where"][0] / w, k["where"][1] / h))
        k["span"].append((k["size"][-1] / w, k["size"][-1] / h))
        return True


def pose(p: np.ndarray) -> tuple[float, float, float]:
    """Head turn, nod and tilt in degrees, from the face's own axes (ear to ear, brow to chin)."""
    x = p[454] - p[234]
    y = p[152] - p[10]
    x, y = x / (np.linalg.norm(x) + 1e-9), y / (np.linalg.norm(y) + 1e-9)
    return (math.degrees(math.atan2(x[2], x[0])), math.degrees(math.atan2(y[2], y[1])), math.degrees(math.atan2(x[1], x[0])))


FORM = ("brow", "brow_gap", "eye", "corner", "wide", "lip", "teeth", "iris_x", "iris_y")


def form(p: np.ndarray) -> list[float]:
    """Distances on the face itself, in its own axes and in shares of its width, so that a bigger or a tilted face
    gives the same numbers: brow above the eye, between the brows, lid opening, mouth corners above the lips' middle,
    mouth width, red of the lips, upper lip below the nose, and the irises within the eyes."""
    x = p[454] - p[234]
    size = np.linalg.norm(x) + 1e-9
    x = x / size
    y = p[152] - p[10]
    y = y - x * (y @ x)
    y = y / (np.linalg.norm(y) + 1e-9)
    q = np.stack([p @ x, p @ y], 1) / size
    eye = [(q[33], q[133], q[159], q[145], q[468]), (q[263], q[362], q[386], q[374], q[473])]
    mid = (q[33] + q[133] + q[263] + q[362]) / 4
    open_ = float(np.mean([b[1] - t[1] for _, _, t, b, _ in eye]))
    return [float(mid[1] - q[[105, 66, 107, 334, 296, 336], 1].mean()), float(q[336, 0] - q[107, 0]), open_,
            float((q[13, 1] + q[14, 1]) / 2 - (q[61, 1] + q[291, 1]) / 2), float(q[291, 0] - q[61, 0]),
            float((q[13, 1] - q[0, 1]) + (q[17, 1] - q[14, 1])), float(q[0, 1] - q[2, 1]),
            float(np.mean([i[0] - (o[0] + n[0]) / 2 for o, n, _, _, i in eye])), float(np.mean([i[1] - (o[1] + n[1]) / 2 for o, n, _, _, i in eye]))]


# ---- what the face did -------------------------------------------------------------------------------------------
# strength from which a change against the person's own usual face in this shot can be seen; the networks answer on
# very different scales, and nose wrinkling and cheek raising hardly answer at all, so those two are not reported
MOVES = {
    "blink": (("eyeBlinkLeft", "eyeBlinkRight"), 0.30), "eyes_wide": (("eyeWideLeft", "eyeWideRight"), 0.05),
    "squint": (("eyeSquintLeft", "eyeSquintRight"), 0.20), "brow_up": (("browInnerUp", "browOuterUpLeft", "browOuterUpRight"), 0.25),
    "brow_down": (("browDownLeft", "browDownRight"), 0.20), "smile": (("mouthSmileLeft", "mouthSmileRight"), 0.25),
    "lips_pressed": (("mouthPressLeft", "mouthPressRight"), 0.20), "corners_down": (("mouthFrownLeft", "mouthFrownRight"), 0.08),
    "upper_lip_up": (("mouthUpperUpLeft", "mouthUpperUpRight"), 0.25), "look_down": (("eyeLookDownLeft", "eyeLookDownRight"), 0.30),
    "look_up": (("eyeLookUpLeft", "eyeLookUpRight"), 0.20), "look_left": (("eyeLookOutLeft", "eyeLookInRight"), 0.30),
    "look_right": (("eyeLookInLeft", "eyeLookOutRight"), 0.30)}
# the strength has to come with the feature really moving that way on the face: reading of ``form``, least change
# (shares of the face's width) from just before the move to its peak
SEEN = {"brow_up": (("brow", 0.008),), "brow_down": (("brow", -0.010), ("brow_gap", -0.008)), "eyes_wide": (("eye", 0.008),),
        "squint": (("eye", -0.008),), "smile": (("corner", 0.012),), "corners_down": (("corner", -0.010),),
        "lips_pressed": (("lip", -0.018),), "upper_lip_up": (("teeth", -0.006),), "look_up": (("iris_y", -0.006),),
        "look_down": (("iris_y", 0.006),), "look_left": (("iris_x", 0.008),), "look_right": (("iris_x", -0.008),)}
SHUT = 0.5        # lids open less than this share of the usual: the eye is closed, and says nothing about the gaze
SPOKEN = {"smile", "lips_pressed", "corners_down", "upper_lip_up"}  # shapes that talking makes by itself
LIDS = {"eyes_wide", "squint", "brow_up", "brow_down", "look_down", "look_up", "look_left", "look_right"}
HEAD = {"turn": (0, 12.0), "nod": (1, 8.0), "tilt": (2, 8.0)}  # degrees away from the usual pose
STILL = 6.0       # degrees: with the head turned further than this during the move, brow and gaze readings are the turn
QUICK = 0.5       # seconds; a change this brief is easy to miss at normal speed
TURNED = 35.0     # degrees from facing the camera: the far half of the face is no longer seen
MIN_FACE = 90     # pixels across the face: below this a lid or a brow is a handful of pixels
LONG = 8.0        # seconds a "usual face" is taken over
# a blink lasts 0.1 to 0.4 s; below this rate brief changes fall between frames
MIN_FPS = 20.0


def _usual(x: np.ndarray, fps: float) -> np.ndarray:
    n = int(LONG * fps)
    if len(x) <= n:
        return np.full(len(x), np.median(x))
    at = np.arange(0, len(x), max(1, int(fps / 2)))
    return np.interp(np.arange(len(x)), at, [np.median(x[max(0, i - n // 2):i + n // 2]) for i in at])


def _med3(x: np.ndarray) -> np.ndarray:
    p = np.pad(x, 1, mode="edge")
    return np.median(np.stack([p[:-2], p[1:-1], p[2:]]), 0)


def _peaks(d: np.ndarray, floor: float) -> list[tuple[int, int, int]]:
    """Stretches where d rises past floor: (first, peak, last), taken out to where it falls below 40% of its peak."""
    out, i = [], 0
    while i < len(d):
        if d[i] < floor:
            i += 1
            continue
        j = i
        while j + 1 < len(d) and d[j + 1] >= floor * 0.6:
            j += 1
        k = i + int(np.argmax(d[i:j + 1]))
        a, b = k, k
        while a > 0 and d[a - 1] >= 0.4 * d[k]:
            a -= 1
        while b + 1 < len(d) and d[b + 1] >= 0.4 * d[k]:
            b += 1
        out.append((a, k, b))
        i = max(j, b) + 1
    return out


def talking(v: np.ndarray, fps: float) -> np.ndarray:
    """Per frame: are the lips opening and closing the way speech does (several turns within a second)?"""
    x = _med3(v[:, mesh.SHAPES.index("jawOpen")] + v[:, mesh.SHAPES.index("mouthFunnel")] + v[:, mesh.SHAPES.index("mouthLowerDownLeft")])
    n = max(3, int(0.6 * fps))
    move = np.abs(np.gradient(x)) * fps
    k = np.ones(2 * n + 1) / (2 * n + 1)
    return np.convolve(np.pad(move, n, mode="edge"), k, "valid") > 0.45


def summarize(track: dict, fps: float) -> dict | None:
    """One face's movements in the shot, or None when it was seen too briefly. ``readable`` false = too small, too far
    turned or too few frames a second for anything but head movement."""
    t, v, pose_ = np.array(track["t"]), np.array(track["v"]), np.array(track["pose"])
    if not math.isfinite(fps) or fps <= 0 or len(t) < max(6, 0.3 * fps):
        return None
    size = float(np.median(track["size"]))
    facing = (np.abs(pose_[:, 0]) < TURNED) & (np.abs(pose_[:, 1]) < TURNED)
    readable = size >= MIN_FACE and facing.mean() >= 0.5 and fps >= MIN_FPS
    out = {"start": round(float(t[0]), 3), "end": round(float(t[-1]), 3), "size_px": round(size), "readable": bool(readable),
           "at": [round(float(a), 3) for a in np.median(np.array(track["at"]), 0)], "box": _reach(track), "events": [], "held": [], "blinks": 0}
    smooth = np.stack([_med3(pose_[:, i]) for i in range(3)], 1)
    turning = np.abs(np.gradient(smooth[:, :2], axis=0)).max(1) * fps  # degrees a second
    for name, (c, floor) in HEAD.items():
        d = smooth[:, c] - _usual(smooth[:, c], fps)
        for sign in (1, -1):
            for a, k, b in _peaks(sign * d, floor):
                if (b - a + 1) / fps < 0.15 or k == 0 or k == len(d) - 1:  # a jolt, or a move cut off by the shot's edge
                    continue
                out["events"].append(_event(f"head_{name}{'+' if sign > 0 else '-'}", t, a, k, b, abs(float(d[k])) / floor, fps))
    if readable:
        speech = talking(v, fps)
        out["talking"] = round(float(speech.mean()), 2)
        shut = v[:, [mesh.SHAPES.index(n) for n in MOVES["blink"][0]]].mean(1)
        lid = shut - _usual(shut, fps)
        fm = np.array(track["form"])
        fm = np.stack([_med3(fm[:, i]) for i in range(fm.shape[1])], 1)
        raw_eye = np.array(track["form"])[:, FORM.index("eye")]
        eye = raw_eye / np.maximum(_usual(raw_eye, fps), 1e-4)
        for name, (parts, floor) in MOVES.items():
            x = v[:, [mesh.SHAPES.index(p) for p in parts]].mean(1)
            x = x if name == "blink" else _med3(x)
            base = _usual(x, fps)
            if name == "smile" and np.median(x) >= 1.2 * floor:  # brows and lids held one way may just be how the person looks
                out["held"].append(name)
            d = x - base
            for a, k, b in _peaks(d, floor):
                if not facing[k]:
                    continue
                if name != "blink" and (b - a + 1 < 3 or a == 0 and k == 0):
                    continue
                if name == "blink" and eye[a:b + 1].min() > SHUT:
                    continue
                if name in LIDS and eye[k] < SHUT + 0.1:
                    continue
                was = max(0, a - max(1, round(0.08 * fps)))
                if any((fm[k, FORM.index(n)] - fm[was, FORM.index(n)]) * np.sign(least) < abs(least) for n, least in SEEN.get(name, ())):
                    continue
                if name in LIDS and (lid[max(0, a):b + 1].max() > 0.25 and (b - a + 1) / fps < 0.5):
                    continue  # the lid closing drags brow, squint and gaze readings along
                if name in LIDS and (turning[was:k + 2].max() > 40 or np.abs(smooth[k, :2] - smooth[was, :2]).max() > STILL):
                    continue  # the head swinging moves them too
                if name in SPOKEN and speech[a:b + 1].mean() > 0.3:
                    continue
                e = _event(name, t, a, k, b, float(d[k]) / floor, fps)
                if name == "blink":
                    if e["end"] - e["start"] <= QUICK:
                        out["blinks"] += 1
                        continue
                    e["what"] = "eyes_closed"
                out["events"].append(e)
    out["events"].sort(key=lambda e: e["start"])
    return out


def _reach(track: dict) -> list[float]:
    """The part of the frame the face stayed in, with room around it: x, y, w, h in 0..1."""
    (x0, y0), (x1, y1) = np.min(track["at"], 0), np.max(track["at"], 0)
    w, h = np.max(track["span"], 0) * 0.8
    x0, y0, x1, y1 = max(0.0, x0 - w), max(0.0, y0 - h), min(1.0, x1 + w), min(1.0, y1 + h)
    return [round(float(v), 4) for v in (x0, y0, x1 - x0, y1 - y0)]


def looks(track: dict, n: int = 6) -> list[tuple[float, np.ndarray]]:
    """(time, close-up) of the n most different expressions in time order, the usual face among them: what a reader
    needs to see, where evenly spaced frames miss a brief change and repeat the same face."""
    if not track["pics"]:
        return []
    keep = [i for i, name in enumerate(mesh.SHAPES) if name != "_neutral" and not name.startswith(("eyeBlink", "jaw", "mouthFunnel", "mouthPucker", "mouthClose"))]
    v = np.array([np.array(track["v"][max(0, i - 1):i + 2])[:, keep].mean(0) for i, _ in track["pics"]])
    shut = np.array([track["v"][i][mesh.SHAPES.index("eyeBlinkLeft")] for i, _ in track["pics"]])
    pick = [int(np.argmin(np.linalg.norm(v - np.median(v, 0), axis=1) + (shut > 0.4)))]
    while len(pick) < min(n, len(v)):
        far = np.min([np.linalg.norm(v - v[p], axis=1) for p in pick], axis=0) * np.where(shut > 0.4, 0.5, 1.0)
        far[pick] = -1
        pick.append(int(np.argmax(far)))
    return [(track["t"][track["pics"][p][0]], cv2.imdecode(track["pics"][p][1], 1)) for p in sorted(pick)]


def _event(what: str, t, a: int, k: int, b: int, times: float, fps: float) -> dict:
    """``times`` = how far past the visible floor it went."""
    s, z = float(t[a]), float(t[b]) + 1 / fps
    whole = a > 0 and b < len(t) - 1  # it both began and ended in view, so its length is known
    return {"what": what, "start": round(s, 3), "peak": round(float(t[k]), 3), "end": round(z, 3), "times": round(times, 2),
            "quick": bool(whole and z - s <= QUICK)}


# ---- the whole video ---------------------------------------------------------------------------------------------
LOOK_PX = 1280    # the picture's long side while reading
PART_S = 20.0     # shots are read in stretches about this long, several at once


def look_width(info: VideoInfo) -> int:
    w, h = info.display_size
    return max(2, int(w * min(1.0, LOOK_PX / max(w, h, 1))) // 2 * 2)


def _faces(f: Follow, fps: float) -> list[dict]:
    got = []
    for q in f.tracks:
        s = summarize(q, fps)
        if s:
            got.append({**s, "_looks": looks(q) if s["readable"] else []})
    return sorted(got, key=lambda s: s["start"] - s["end"])


def measure(path: str, info: VideoInfo, shots: list, workers: int = 3) -> dict[int, list[dict]]:
    """{shot index: faces, the longest seen first; ``_looks`` holds each one's close-ups}. Empty when the models cannot be had."""
    if not shots or not new_detector() or not mesh.nets():
        return {}
    width = look_width(info)
    parts: list[list] = []
    for s in shots:
        if parts and s.start_frame == parts[-1][-1].end_frame and s.end - parts[-1][0].start <= PART_S:
            parts[-1].append(s)
        else:
            parts.append([s])

    def run(part: list) -> dict[int, list[dict]]:
        det, out = new_detector(), {}
        look, k = Follow(det), 0
        first = part[0].start_frame
        for i, frame in enumerate(iter_frames(path, info, width, start=part[0].start, duration=part[-1].end - part[0].start)):
            g = first + i
            while k < len(part) and g >= part[k].end_frame:
                out[part[k].index], look, k = look, Follow(det), k + 1
            if k == len(part):
                break
            look.add(part[k].t(g), frame)
        if k < len(part):
            out[part[k].index] = look
        return {i: _faces(f, info.fps) for i, f in out.items()}

    got: dict[int, list[dict]] = {}
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        for r in pool.map(run, parts):
            got.update(r)
    return got
