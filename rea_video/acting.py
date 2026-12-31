"""What the faces visibly did in a shot, and the emotion read from it.

The movement is measured (face_track.py). The emotion is not: a raised brow can be fear, surprise or a question, so
it takes a reader. Readers differ in what they can take in, and all are asked the same question and answer in the same
form; only the material changes:

* sees pictures: close-ups of the moments the face differed most;
* watches video: the face cut out of the shot and slowed down, more so for a reader that takes few frames a second;
* neither: no question is asked, and the report gives the measured movement without an emotion.

Close-ups are only made where the face is small on the shot's contact sheet. Where it is already large there they add
nothing to the reading.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import cv2
import numpy as np

from .i18n import LangDict, T
from .util import LOG

WORDS = LangDict({
    "eyes_closed": "闭眼", "eyes_wide": "眼睛睁大", "squint": "眯眼", "brow_up": "眉毛抬高", "brow_down": "眉头压低收紧", "smile": "嘴角上提",
    "lips_pressed": "抿嘴", "corners_down": "嘴角下压", "upper_lip_up": "上唇抬起", "look_down": "视线向下", "look_up": "视线向上",
    "look_left": "视线转向自己左边", "look_right": "视线转向自己右边", "head_turn+": "转头", "head_turn-": "转头", "head_nod+": "低头", "head_nod-": "抬头",
    "head_tilt+": "歪头", "head_tilt-": "歪头"},
    en={"eyes_closed": "eyes close", "eyes_wide": "eyes widen", "squint": "eyes narrow", "brow_up": "brows rise", "brow_down": "brows lower and draw together",
        "smile": "mouth corners rise", "lips_pressed": "lips press together", "corners_down": "mouth corners drop", "upper_lip_up": "upper lip lifts",
        "look_down": "gaze drops", "look_up": "gaze lifts", "look_left": "gaze shifts to their left", "look_right": "gaze shifts to their right",
        "head_turn+": "head turns", "head_turn-": "head turns", "head_nod+": "head lowers", "head_nod-": "head lifts", "head_tilt+": "head tilts",
        "head_tilt-": "head tilts"})
HELD = LangDict({"smile": "嘴角一直上提"}, en={"smile": "mouth corners up throughout"})


def line(face: dict, start: float, limit: int = 8) -> str:
    """One face in one line, seconds from the shot's start. "" when nothing stood out or the face could not be read."""
    if not face.get("readable"):
        return ""
    ev = face.get("events") or []
    if len(ev) > limit:
        ev = sorted(sorted(ev, key=lambda e: -e["times"] - (0.5 if e["quick"] else 0))[:limit], key=lambda e: e["start"])
    bits = [HELD.get(h, h) for h in face.get("held") or []]
    bits += [f"{e['start'] - start:.1f}-{e['end'] - start:.1f}s {WORDS.get(e['what'], e['what'])}" + (T("（一闪而过）", " (brief)") if e["quick"] else "") for e in ev]
    return T("；", "; ").join(bits)


def sheet(looks: list[tuple[float, np.ndarray]], start: float, cols: int = 3) -> np.ndarray | None:
    """The close-ups in time order, each with its second."""
    if not looks:
        return None
    cells = []
    for t, im in looks:
        im = im.copy()
        for colour, thick in (((0, 0, 0), 4), ((255, 255, 255), 1)):
            cv2.putText(im, f"{t - start:.1f}s", (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, colour, thick, cv2.LINE_AA)
        cells.append(im)
    while len(cells) % cols:
        cells.append(np.zeros_like(cells[0]))
    return np.vstack([np.hstack(cells[i:i + cols]) for i in range(0, len(cells), cols)])


PEOPLE = ("live_action", "film_footage", "ai_video", "avatar", "cg_3d")  # whose faces the networks were made for
SHEET_CELL = 240     # pixels across one picture of the contact sheet (visual.shot_sheet)
LARGE_ON_SHEET = 80  # a face this wide there can be read without close-ups
MAX_ASKED = 16       # shots asked about in one video, the longest faces first
SLOW = 2             # a brief change is easy to miss at normal speed
SLOW_FEW = 6         # for a reader that looks at about one frame a second and cannot be asked for more


def main_face(rec: dict) -> dict | None:
    """The face seen longest in the shot, when it could be read."""
    return next((f for f in rec.get("face_track") or [] if f.get("readable")), None)


def is_person(rec: dict) -> bool:
    label = (rec.get("base") or {}).get("label")
    if label is None:
        probs = (rec.get("deterministic") or {}).get("probs") or {}
        return any(probs.get(k, 0.0) >= 0.15 for k in PEOPLE)
    return label in PEOPLE


def attach(rec: dict, faces: list[dict], width: int, out: Path) -> None:
    """The measured faces onto the shot's record, and close-ups of the main one where the contact sheet shows it small.
    ``width``: the picture the sizes were measured in."""
    looks = {id(f): f.pop("_looks", []) for f in faces}
    if not faces:
        return
    rec["face_track"] = faces
    f = main_face(rec)
    if f and f["size_px"] / max(1, width) * SHEET_CELL < LARGE_ON_SHEET:
        im = sheet(looks[id(f)], rec["start"])
        if im is not None:
            name = f"shots/{rec['id']}_face.jpg"
            cv2.imwrite(str(out / name), im, [1, 90])
            rec["assets"]["face"] = name


def facts(rec: dict) -> str:
    """The main face's movement in one line, or ""."""
    f = main_face(rec)
    return line(f, rec["start"]) if f and is_person(rec) else ""


def slow_for(reader) -> int:
    """How far to slow the face down for this reader."""
    return SLOW if getattr(reader, "takes_rate", False) else SLOW_FEW


def clip(video: Path, rec: dict, out: Path, slow: int = SLOW_FEW) -> Path:
    """The main face cut out of the shot, slowed down, for a reader that watches video."""
    f = main_face(rec)
    if f is None:
        raise ValueError(f"{rec.get('id')}: no readable face")
    if not out.is_file():
        out.parent.mkdir(parents=True, exist_ok=True)
        x, y, w, h = f["box"]
        part = out.with_name(f"{out.stem}.part.mp4")  # a clip cut short by an error is not taken for a finished one next time
        subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-ss", f"{rec['start']:.3f}", "-t", f"{min(rec['end'] - rec['start'], 12.0):.3f}",
                        "-i", str(video), "-map", "0:V:0", "-an", "-vf",
                        f"crop=trunc(iw*{w}/2)*2:trunc(ih*{h}/2)*2:trunc(iw*{x}):trunc(ih*{y}),setpts={slow}*PTS,scale=-2:'min(480,2*ih)'",
                        "-c:v", "libx264", "-crf", "20", "-preset", "fast", "-pix_fmt", "yuv420p", str(part)], check=True, capture_output=True)
        part.replace(out)
    return out


ASK = """看这个镜头里的一张脸，读它表现出来的情绪。{material}
工具量出来的表情变化（秒从镜头开头算；没列的不代表没有，和画面对不上以画面为准）：{facts}
先看清眼睛、眉毛、嘴各自怎么动，再说情绪。只写脸上表现出来的，不猜心里真实想法，也不把一闪而过的动作说成「掩饰」。看不出就写平静或把 sure 写 low，不要硬凑。
只输出 JSON：{{"emotion": "一个主情绪词", "maybe": "拿不准时第二可能的情绪，否则空", "sure": "high|mid|low", "intensity": "low|mid|high",
"face": "看得见的面部动作，不写情绪词", "arc": [{{"t": 秒, "state": "这一刻看得见的表情"}}]}}
arc 只在表情中途有变化时写，没变化写 []。"""
PICTURES = "图是这张脸的特写，挑的是差别最大的几个瞬间，左上角是镜头里的第几秒。"
FILM = "视频是把这张脸裁出来、放慢 {slow} 倍的片段，片段里的秒数除以 {slow} 才是镜头里的秒数。"
FULL = "图是这个镜头的几张关键帧，按时间从左到右、从上到下。"


def material(rec: dict, media: str, video: Path, out: Path, slow: int = SLOW_FEW) -> tuple[list[tuple[Path, str]], str]:
    """What this reader is handed, and the words that introduce it."""
    files, words = [], []
    if media in ("both", "video"):
        try:
            files.append((clip(video, rec, out / "clips" / f"{rec['id']}_face{slow}.mp4", slow), "video/mp4"))
            words.append(FILM.format(slow=slow))
        except (OSError, subprocess.SubprocessError) as exc:
            LOG.warning("%s: no face clip (%s)", rec["id"], str(exc)[:120])
    if media == "frames" or not files:  # the pictures add nothing to the clip
        close = rec["assets"].get("face")
        files.append((out / (close or rec["assets"]["sheet"]), "image/jpeg"))
        words.append(PICTURES if close else FULL)
    return files, "".join(words)


def tasks(reader, video: Path, shots: list[dict], out: Path, note: str = ""):
    """One read per shot with a person's face that is small on the contact sheet or moved, each setting ``rec["face_read"]``, and a function giving
    the counts once they have run."""
    ask = [r for r in shots if main_face(r) and is_person(r) and (r["assets"].get("face") or main_face(r)["events"])]
    ask = sorted(ask, key=lambda r: main_face(r)["start"] - main_face(r)["end"])[:MAX_ASKED]
    errors: list[str] = []

    def one(rec: dict) -> None:
        try:
            files, words = material(rec, reader.media, video, out, slow_for(reader))
            text = ASK.format(material=words, facts=facts(rec) or "没有明显变化") + note
            try:
                raw = reader.ask_json(text, files)
            except Exception:  # noqa: BLE001  a reader that turns out not to take video still gets the pictures
                if not any(m.startswith("video/") for _, m in files):
                    raise
                files, words = material(rec, "frames", video, out)
                raw = reader.ask_json(ASK.format(material=words, facts=facts(rec) or "没有明显变化") + note, files)
        except Exception as exc:  # noqa: BLE001  the breakdown goes on without it
            errors.append(f"{rec['id']}: {str(exc)[:160]}")
            return
        if isinstance(raw, dict) and str(raw.get("emotion") or "").strip():
            rec["face_read"] = {k: raw.get(k) for k in ("emotion", "maybe", "sure", "intensity", "face", "arc")}

    def summary() -> dict:
        return {"asked": len(ask), "ok": sum(1 for r in ask if r.get("face_read")), "by": reader.describe(), "media": reader.media, "errors": errors}

    return [lambda r=r: one(r) for r in ask], summary


REVIEW_GUIDE = """有 face_facts 的镜头里有人脸，填 performance 时：
- 能看图：images.face 是这张脸差别最大的几个瞬间的特写（没有这张图说明脸在 sheet 里已经够大），连同 sheet 一起看。
- 还能直接看视频：再运行 face_clip_cmd（把 {id} 换成镜头 id），得到这张脸裁出来放慢 6 倍的片段，一闪而过的表情在这里看。
- 图和视频都看不了：performance 留空，报告会直接用实测的表情动作，不写情绪。
三种情况填的是同一组字段。face_facts 是量出来的眼、眉、嘴、头的动作和时间，arc 的时间照它写；和画面对不上以画面为准。它只说动作，不说情绪。
另外填 sure（high|mid|low，对情绪有几分把握）和 maybe（拿不准时第二可能的情绪）。只写脸上表现出来的，不猜心里真实想法。"""
