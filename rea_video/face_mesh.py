"""478 points on a face and 52 named expression strengths (brow, lid, lip, jaw), from Google's MediaPipe Face
Landmarker (Apache-2.0, ~3.8 MB, downloaded once to $REA_VIDEO_MODELS). Its two networks run in OpenCV, so nothing
else has to be installed. "Left" and "right" are the person's own.

The networks were trained on human faces. On an animal, a plush or a drawn face they still return numbers; those
numbers mean nothing, so callers must know the face is a person's (see face_track.py).
"""
from __future__ import annotations

import logging
import math
import os
import threading
import uuid
import zipfile
from pathlib import Path

import cv2
import numpy as np

from .faces import _models_dir
from .util import fetch, sha256_file

LOG = logging.getLogger(__name__)
MODEL_NAME = "face_landmarker.task"
MODEL_URL = "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task"
MODEL_SHA256 = "64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff"
SIDE = 256       # the point network's input
ROOM = 1.5       # the crop around the face, against the face's own size
SURE = 0.5       # below this the network itself says there is no face in the crop

# the points the expression network reads
_SUBSET = np.array([
    0, 1, 4, 5, 6, 7, 8, 10, 13, 14, 17, 21, 33, 37, 39, 40, 46, 52, 53, 54, 55, 58, 61, 63, 65, 66, 67, 70, 78, 80,
    81, 82, 84, 87, 88, 91, 93, 95, 103, 105, 107, 109, 127, 132, 133, 136, 144, 145, 146, 148, 149, 150, 152, 153, 154, 155, 157, 158, 159, 160,
    161, 162, 163, 168, 172, 173, 176, 178, 181, 185, 191, 195, 197, 234, 246, 249, 251, 263, 267, 269, 270, 276, 282, 283, 284, 285, 288, 291, 293, 295,
    296, 297, 300, 308, 310, 311, 312, 314, 317, 318, 321, 323, 324, 332, 334, 336, 338, 356, 361, 362, 365, 373, 374, 375, 377, 378, 379, 380, 381, 382,
    384, 385, 386, 387, 388, 389, 390, 397, 398, 400, 402, 405, 409, 415, 454, 466, 468, 469, 470, 471, 472, 473, 474, 475, 476, 477])
SHAPES = ("_neutral browDownLeft browDownRight browInnerUp browOuterUpLeft browOuterUpRight cheekPuff cheekSquintLeft cheekSquintRight "
          "eyeBlinkLeft eyeBlinkRight eyeLookDownLeft eyeLookDownRight eyeLookInLeft eyeLookInRight eyeLookOutLeft eyeLookOutRight "
          "eyeLookUpLeft eyeLookUpRight eyeSquintLeft eyeSquintRight eyeWideLeft eyeWideRight jawForward jawLeft jawOpen jawRight mouthClose "
          "mouthDimpleLeft mouthDimpleRight mouthFrownLeft mouthFrownRight mouthFunnel mouthLeft mouthLowerDownLeft mouthLowerDownRight "
          "mouthPressLeft mouthPressRight mouthPucker mouthRight mouthRollLower mouthRollUpper mouthShrugLower mouthShrugUpper mouthSmileLeft "
          "mouthSmileRight mouthStretchLeft mouthStretchRight mouthUpperUpLeft mouthUpperUpRight noseSneerLeft noseSneerRight").split()

_OWN = threading.local()  # .nets: (points, shapes) | False (unavailable); a network cannot serve two threads


def _ensure_model() -> Path | None:
    p = _models_dir() / MODEL_NAME
    if p.is_file() and sha256_file(p) == MODEL_SHA256:
        return p
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(f"{p.name}.{os.getpid()}.{uuid.uuid4().hex[:8]}.part")
    try:
        LOG.info("downloading face landmark model %s -> %s", MODEL_NAME, p)
        fetch(MODEL_URL, tmp)
        if sha256_file(tmp) != MODEL_SHA256:
            raise OSError("checksum mismatch")
        tmp.replace(p)
        return p
    except Exception as exc:
        LOG.warning("face landmark model download failed (%s); facial movement is not measured", str(exc)[:120])
        return None
    finally:
        tmp.unlink(missing_ok=True)


def nets():
    if getattr(_OWN, "nets", None) is None:
        _OWN.nets = False
        p = _ensure_model() if hasattr(cv2.dnn, "readNetFromTFLite") else None
        if p:
            try:
                with zipfile.ZipFile(p) as z:
                    _OWN.nets = tuple(cv2.dnn.readNetFromTFLite(np.frombuffer(z.read(n), np.uint8))
                                      for n in ("face_landmarks_detector.tflite", "face_blendshapes.tflite"))
            except Exception as exc:  # an OpenCV build without the TFLite importer
                LOG.warning("face landmark model failed to load (%s); facial movement is not measured", str(exc)[:120])
    return _OWN.nets


def region(points: np.ndarray) -> tuple[float, float, float, float]:
    """Where to look for the face next, from the points just found: centre x, y, side (pixels), tilt (radians)."""
    (ax, ay), (bx, by) = points[33, :2], points[263, :2]
    a = math.atan2(by - ay, bx - ax)
    return _box(points[:, :2], a)


def region_from_box(box: list[float], landmarks: list | None, w: int, h: int) -> tuple[float, float, float, float]:
    """The same from a detected face (shares of the frame), tilted by its two eyes."""
    x, y, bw, bh = box[0] * w, box[1] * h, box[2] * w, box[3] * h
    a = 0.0
    if landmarks and len(landmarks) >= 2:
        (ax, ay), (bx, by) = sorted(landmarks[:2])
        a = math.atan2((by - ay) * h, (bx - ax) * w)
    return x + bw / 2, y + bh / 2, max(bw, bh) * ROOM, a


def _box(p: np.ndarray, a: float) -> tuple[float, float, float, float]:
    c, s = math.cos(a), math.sin(a)
    q = p @ np.array([[c, -s], [s, c]])
    lo, hi = q.min(0), q.max(0)
    m = (lo + hi) / 2 @ np.array([[c, s], [-s, c]])
    return float(m[0]), float(m[1]), float((hi - lo).max()) * ROOM, a


def _back(where: tuple[float, float, float, float], out: int) -> np.ndarray:
    """From a square picture of the face, out x out, to the frame."""
    if out <= 0:
        raise ValueError(f"out must be positive, got {out}")
    cx, cy, side, a = where
    k, c, s = side / out, math.cos(a), math.sin(a)
    return np.array([[k * c, -k * s, cx - (k * c - k * s) * out / 2], [k * s, k * c, cy - (k * s + k * c) * out / 2]])


def cut(frame: np.ndarray, where: tuple[float, float, float, float], out: int) -> np.ndarray:
    return cv2.warpAffine(frame, _back(where, out), (out, out), flags=(cv2.INTER_AREA if where[2] > out else cv2.INTER_LINEAR) | cv2.WARP_INVERSE_MAP,
                          borderMode=cv2.BORDER_REPLICATE)


def read(frame: np.ndarray, where: tuple[float, float, float, float]) -> tuple[np.ndarray, np.ndarray, float] | None:
    """(478 points as x, y, z in frame pixels, 52 strengths 0..1, how sure there is a face) or None."""
    n = nets()
    if not n:
        return None
    if where[2] < 8:
        return None
    back, k = _back(where, SIDE), where[2] / SIDE
    crop = cut(frame, where, SIDE)
    n[0].setInput(cv2.dnn.blobFromImage(crop, 1 / 255.0, swapRB=True))
    names = list(n[0].getUnconnectedOutLayersNames())
    outs = n[0].forward(names)
    raw = next(o for o in outs if o.size == 478 * 3).reshape(478, 3)
    logit = float(outs[names.index("Identity_1")].ravel()[0]) if "Identity_1" in names else 0.0
    sure = 1 / (1 + math.exp(-max(-50.0, min(50.0, logit))))
    pts = np.empty((478, 3))
    pts[:, :2] = raw[:, :2] @ back[:, :2].T + back[:, 2]
    pts[:, 2] = raw[:, 2] * k
    n[1].setInput(pts[_SUBSET, :2][None].astype(np.float32))
    return pts, n[1].forward().ravel().copy(), sure
