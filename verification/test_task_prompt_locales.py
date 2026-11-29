"""Offline checks for localized survey/moment tasks and preserved source evidence."""
from __future__ import annotations

import copy
import hashlib
import json
import logging
import re
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from rea_video import moments, survey, task_prompts_en
from rea_video.i18n import T, using
from rea_video.media import VideoInfo
from rea_video.shots import FrameTrack, Shot
from rea_video.util import read_json, write_json

ROOT = Path(__file__).resolve().parents[1]
LOG = logging.getLogger("verification.task_prompt_locales")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
CJK = re.compile(r"[\u3400-\u9fff]")


@pytest.fixture
def generated_tasks(tmp_path, monkeypatch):
    """Exercise task builders while replacing only media extraction/rendering."""
    info = VideoInfo("source.mp4", 320, 180, 30.0, 2.0, 60, "h264", True, 0, {})
    values = np.zeros(60)
    track = FrameTrack(30.0, values.copy(), values.copy(), values.copy(), values.copy())
    shots = [Shot(1, 0, 30, 30.0), Shot(2, 30, 60, 30.0)]
    monkeypatch.setattr(survey, "_grab", lambda *args, **kwargs: [])
    monkeypatch.setattr(survey, "_grid", lambda *args, **kwargs: Image.new("RGB", (100, 60)))
    monkeypatch.setattr(survey, "_save", lambda image, path: path)
    monkeypatch.setattr(survey, "_sheet", lambda rows, path: path)
    monkeypatch.setattr(survey, "overview_times", lambda *args: [0.0, 0.5, 1.0, 1.5])
    monkeypatch.setattr(survey, "_zoom_frames", lambda *args: [0, 15, 30, 45])
    monkeypatch.setattr(survey, "_candidates", lambda track, start, end, busy: [start, (start + end) // 2, end - 1])
    monkeypatch.setattr(moments, "overview_times", lambda *args: [0.0, 0.5, 1.0, 1.5])
    monkeypatch.setattr(moments, "_blocks_sheets", lambda *args, **kwargs: ["moments/look/synthetic.jpg"])
    monkeypatch.setattr(moments, "_tile_w", lambda *args: 160)
    source = {
        "source": {"path": "source.mp4", "duration": 2.0, "fps": 30.0},
        "speech": {"lines": [{"start": 0.2, "end": 0.8, "speaker": "S1", "text": "原话保留"}]},
        "packaging": {"text_cues": [{"t0": 0.3, "text": "字幕不变", "kind": "subtitle"}]},
        "moments": {
            "genre": "magic",
            "hints": [],
            "measured": {
                "cuts": [0.5],
                "sudden": [{"t": 0.6, "box": [0.1, 0.2, 0.3, 0.4], "area": 0.04}],
            },
        },
    }
    found = [{"id": "M1", "kind": "reveal", "t0": 0.0, "t1": 1.5, "what": "Quoted source: 原话保留"}]
    items = [{
        "id": "M1", "kind": "reveal", "t": 0.5,
        "what": "Quoted source: 原话保留", "how": "Not established",
        "frames": {"setup": 0.1, "method": 0.4, "reveal": 0.5, "reaction": 1.2},
    }]

    def build():
        sdir = tmp_path / "survey"
        survey_tasks = [
            survey.overview_task("source.mp4", info, track, shots, sdir),
            *survey.zoom_tasks("source.mp4", info, track, shots, sdir, [(0.0, 1.5, "unsure")], 2),
            *survey.detail_tasks("source.mp4", info, track, sdir, [(0, 30), (30, 60)], []),
        ]
        moment_tasks = [
            moments.find_task(source, tmp_path, info),
            moments.pin_task(source, tmp_path, info, found, 1),
            moments.pin_task(source, tmp_path, info, found, 2, dense=True),
            moments.explain_task(source, tmp_path, info, items),
        ]
        return survey_tasks, moment_tasks

    return build, source, info


@pytest.mark.parametrize("locale", ["en", "zh"])
def test_generated_survey_tasks_select_locale_without_changing_protocol(generated_tasks, locale):
    build, _, _ = generated_tasks
    with using(locale):
        tasks, _ = build()
    assert [task["id"] for task in tasks] == ["overview", "r2_s01", "kf_01"]
    for task in tasks:
        authored = json.dumps({"instructions": task["instructions"], "questions": task["questions"]}, ensure_ascii=False)
        assert bool(CJK.search(authored)) == (locale == "zh")
        assert task["lang"] == locale
    assert set(tasks[0]["questions"]["gaps"]["criteria"]) == set(survey.GAP_CRITERIA)
    assert set(tasks[1]["questions"]["gaps"]["kinds"]) == set(survey.KINDS)
    assert set(tasks[2]["questions"]["look"]["criteria"]) == set(survey.SOURCE_CRITERIA)
    assert set(tasks[2]["questions"]["shots"]["frames"]["criteria"]) == set(survey.KEY_ROLES)
    assert tasks[0]["answer_template"] == {"shots_estimate": {"answer": None, "range": [None, None]}, "gaps": {}}
    assert tasks[1]["answer_template"] == {"scenes": {}, "gaps": {}}
    assert tasks[2]["answer_template"] == {"look": None, "shots": {}}
    LOG.info("Generated all three survey stages in %s", locale)


@pytest.mark.parametrize("locale", ["en", "zh"])
@pytest.mark.parametrize("genre", ["magic", "drama", ""])
def test_generated_moment_tasks_preserve_source_quotes(generated_tasks, locale, genre):
    build, source, _ = generated_tasks
    source["moments"]["genre"] = genre
    before = copy.deepcopy(source)
    with using(locale):
        _, tasks = build()
    assert [task["id"] for task in tasks] == ["find", "pin_r1", "pin_r2", "explain"]
    for task in tasks:
        authored = json.dumps({"instructions": task["instructions"], "questions": task["questions"]}, ensure_ascii=False)
        assert bool(CJK.search(authored)) == (locale == "zh")
        assert task["lang"] == locale
        assert "原话保留" in json.dumps(task["state"], ensure_ascii=False)
        assert "字幕不变" in json.dumps(task["state"], ensure_ascii=False)
    assert source == before
    assert set(tasks[0]["questions"]["moments"]["kinds"]) == set(moments.KIND_CRITERIA)
    assert set(tasks[1]["questions"]["roles"]) == set(moments.ROLE_CRITERIA)
    if locale == "en":
        assert "62.0-70.0 reveal .9" in tasks[0]["instructions"]
        assert 'reveal as "before" or "after"' in tasks[1]["instructions"]
        assert 'write "after"' in tasks[2]["instructions"]
        assert "@full" in tasks[3]["instructions"]
        assert "frame immediately BEFORE" in tasks[3]["instructions"]
        assert "convert @x,y back to the full image" in tasks[3]["instructions"]
        assert "unknown" in tasks[3]["instructions"]
        assert not CJK.search(json.dumps(tasks[0]["state"]["measured"], ensure_ascii=False))
        assert not CJK.search(json.dumps(tasks[3]["state"]["M1"]["measured"], ensure_ascii=False))
        assert not CJK.search(tasks[0]["state"]["overview"])
    LOG.info("Generated all four moment stages in %s for genre %r; source text preserved", locale, genre)


@pytest.mark.parametrize("family,index", [("survey", 0), ("survey", 1), ("survey", 2),
                                          ("moments", 0), ("moments", 1), ("moments", 2), ("moments", 3)])
def test_cached_task_locale_refresh_preserves_answers_and_times(generated_tasks, tmp_path, family, index):
    build, source, _ = generated_tasks
    with using("zh"):
        survey_tasks, moment_tasks = build()
        task = (survey_tasks if family == "survey" else moment_tasks)[index]
        if family == "survey":
            survey._write_task(tmp_path / "survey", task)
            tp, ap = survey._task_paths(tmp_path / "survey", task["id"])
        else:
            moments._put(tmp_path, task)
            tp, ap = moments._paths(tmp_path, task["id"])
    answer = {"filled": True, "by": "human", "source_quote": "原话保留", "gaps": {"g00": "same .9"}}
    write_json(ap, answer)
    answer_bytes = ap.read_bytes()
    before = read_json(tp)
    for locale in ("en", "zh", "en"):
        with using(locale):
            localized = (survey._load_task(tmp_path / "survey", task["id"]) if family == "survey"
                         else moments._load_task(tmp_path, task["id"], source))
        assert localized["lang"] == locale
        assert bool(CJK.search(localized["instructions"])) == (locale == "zh")
        assert ap.read_bytes() == answer_bytes
        assert localized["answer_template"] == before["answer_template"]
        assert localized["images"] == before["images"]
        if family == "survey":
            assert localized["state"] == before["state"]
            assert localized["_gaps"] == (before.get("gap_times") or {})
            assert localized["_frames"] == (before.get("frame_index") or {})
        else:
            state_before = copy.deepcopy(before["state"])
            state_after = copy.deepcopy(localized["state"])
            for state in (state_before, state_after):
                state.pop("overview", None)
                state.pop("measured", None)
                for item in state.values():
                    if isinstance(item, dict):
                        item.pop("measured", None)
            assert state_after == state_before
        assert read_json(tp)["lang"] == locale
    LOG.info("Refreshed cached %s task %s across locales without changing answers", family, task["id"])


class CaptureClient:
    video_ok = True

    def __init__(self):
        self.calls = []

    def ask_json(self, prompt, media, max_tokens):
        self.calls.append((prompt, media, max_tokens))
        return {"captured": True}


@pytest.mark.parametrize("locale", ["en", "zh"])
def test_vlm_wrappers_use_current_locale_and_keep_quotes(generated_tasks, tmp_path, monkeypatch, locale):
    build, _, _ = generated_tasks
    client = CaptureClient()
    # Create callbacks before choosing the locale to catch import/creation-time language freezing.
    ask_survey = survey.vlm_asker(client)
    ask_moment = moments.vlm_asker(client)
    monkeypatch.setattr(moments, "_task_clips", lambda task, directory: [
        (tmp_path / "clip.mp4", T("整片 0 秒起", "whole video, starting at 0 seconds")),
    ])
    with using(locale):
        survey_tasks, moment_tasks = build()
        assert ask_survey(survey_tasks[0], []) == {"captured": True}
        assert ask_moment(moment_tasks[0], [tmp_path / "sheet.jpg"]) == {"captured": True}
    survey_prompt, _, _ = client.calls[0]
    moment_prompt, media, _ = client.calls[1]
    if locale == "en":
        assert not CJK.search(survey_prompt)
        without_quotes = moment_prompt.replace("原话保留", "").replace("字幕不变", "")
        assert not CJK.search(without_quotes)
        assert "Return JSON only" in moment_prompt
        assert "convert them to seconds in the whole video" in moment_prompt
        assert "Request:" in survey_prompt
    else:
        assert "请求：" in survey_prompt and "另外附了视频" in moment_prompt
    assert "原话保留" in moment_prompt and "字幕不变" in moment_prompt
    assert [mime for _, mime in media] == ["video/mp4", "image/jpeg"]


@pytest.mark.parametrize("locale", ["en", "zh"])
def test_attached_clip_labels_follow_locale(tmp_path, monkeypatch, locale):
    from rea_video import media

    video = tmp_path / "source.mp4"
    video.write_bytes(b"synthetic input; decoding is mocked")
    monkeypatch.setattr(media, "cut_clip", lambda *args, **kwargs: None)
    monkeypatch.setattr(media, "video_info", lambda path: type("Info", (), {"duration": 2.0})())
    tasks = [
        {"id": "find", "state": {"video": str(video)}},
        {"id": "pin_r1", "state": {"video": str(video), "M1": {"times": [0.7, 1.2]}}},
    ]
    with using(locale):
        labels = [moments._task_clips(task, tmp_path / "clips")[0][1] for task in tasks]
    assert all(bool(CJK.search(label)) == (locale == "zh") for label in labels)
    assert "0.20" in labels[1]


def test_english_whole_frame_step_keeps_existing_parser_protocol():
    steps = moments.parse_steps(["*0.50 The walnut is visible @.36,.73", "1.20 The audience reacts @full"], 2.0)
    assert steps[0]["key"] is True
    assert steps[0]["at"] == [0.36, 0.73]
    assert steps[1]["whole"] is True


def test_task_prompt_sources_and_dictionary_keys_are_reviewed():
    manifest = json.loads((ROOT / "verification/task_prompt_sources.json").read_text(encoding="utf-8"))
    assert manifest["schema_version"] == 1
    modules = {"survey": survey, "moments": moments}
    for row in manifest["pairs"]:
        source = getattr(modules[row["module"]], row["source"])
        english = getattr(task_prompts_en, row["english"])
        canonical = json.dumps(source, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
        actual = hashlib.sha256(canonical).hexdigest()
        if actual != row["source_sha256"]:
            LOG.error("Source task prompt changed: %s.%s", row["module"], row["source"])
        assert actual == row["source_sha256"], (
            f"Review {row['english']} against {row['module']}.{row['source']} before refreshing its hash"
        )
        if isinstance(source, dict):
            assert set(source) == set(english)
        assert english and not CJK.search(json.dumps(english, ensure_ascii=False))

