"""Public localization regressions; no private videos or API credentials required."""
from __future__ import annotations

import ast
import copy
import hashlib
import json
import logging
from pathlib import Path
import re
import shutil
import subprocess

import pytest

from rea_video import aspects, cli, faces, pipeline, prompts_en, review, vlm
from rea_video.i18n import lang, set_lang, using

LOG = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parents[1]
CJK = re.compile(r"[\u3400-\u9fff]")


def _keys(value):
    if isinstance(value, dict):
        return {key: _keys(child) for key, child in value.items()}
    if isinstance(value, list):
        return [_keys(child) for child in value]
    return None


def _prompt_schema(name):
    text = vlm.prompt_template(name).format(hints="measured signals", shots="0, 3")
    return json.loads(text[text.index('{\n  "'):])


def test_call_time_prompts_preserve_schema_and_all_coded_values():
    LOG.info("Checking English and Chinese prompt contracts in one process")
    for name in ("SHOT_PROMPT", "WHOLE_PROMPT"):
        with using("zh"):
            chinese = _prompt_schema(name)
            before = vlm.prompt_template(name)
        with using("en"):
            english = _prompt_schema(name)
            text = vlm.prompt_template(name)
            assert not CJK.search(text)
            assert "<<" not in text
        with using("zh"):
            assert before == vlm.prompt_template(name)
        assert _keys(english) == _keys(chinese)
    with using("en"):
        shot = _prompt_schema("SHOT_PROMPT")
        whole = _prompt_schema("WHOLE_PROMPT")
    with using("zh"):
        original_shot = _prompt_schema("SHOT_PROMPT")
        original_whole = _prompt_schema("WHOLE_PROMPT")
    for key in ("image_source",):
        assert shot[key] == original_shot[key]
    for key, child in (("embedded_assets", "kind"), ("ai_edits", "kind")):
        assert shot[key][0][child] == original_shot[key][0][child]
    assert shot["performance"]["intensity"] == original_shot["performance"]["intensity"]
    for key, child in (("narration", "type"), ("music", "source_guess"), ("music", "ending")):
        assert whole[key][child] == original_whole[key][child]
    for key, child in (("segments", "role"), ("sfx", "type"), ("sfx", "sync_with"), ("characters", "kind")):
        assert whole[key][0][child] == original_whole[key][0][child]


def test_all_registered_aspect_questions_have_english_guidance():
    keys = {f"{aspect.key}.{field.key}" for aspect in aspects.REGISTRY
            for field in aspect.shot_fields + aspect.video_fields if field.question}
    assert keys == set(prompts_en.ASPECT_QUESTIONS)
    for locale in ("zh", "en", "zh"):
        with using(locale):
            guide = aspects.review_guide()
            blocks = aspects.prompt_block() + aspects.prompt_block(video=True)
            assert bool(CJK.search(guide + blocks)) == (locale == "zh")


@pytest.mark.parametrize("locale", ["zh", "en"])
def test_saved_report_language_controls_review_without_leaking_context(locale, tmp_path, monkeypatch):
    monkeypatch.setenv("REA_VIDEO_HOME", str(tmp_path / "state"))
    opposite = "en" if locale == "zh" else "zh"
    with using(opposite):
        tasks, answers = review.build_tasks({"lang": locale, "source": {"path": "source.mp4"}, "shots": []}, ".")
        assert bool(CJK.search(tasks["instructions"])) == (locale == "zh")
        assert lang() == opposite
        assert answers["shots"] == []
        result = review.apply_answers({"lang": locale, "shots": []}, {"shots": "invalid"})
        assert bool(CJK.search(result["problems"][0])) == (locale == "zh")
        assert lang() == opposite


def test_original_source_text_is_exempt_from_language_instruction():
    with using("en"):
        note = vlm.prompt_lang_note()
        assert "Preserve original spoken lines, OCR, captions" in note
        assert "copy, text, overlay_text and lyrics_excerpt" in note
        assert "do not translate source evidence" in note
        hints = vlm.shot_hints({}, {}, "code_render", 0.9)
        assert "deterministic_verdict" in hints
        assert "verdict" not in vlm.shot_hints({}, {}, "code_render", 0.9, include_verdict=False)


@pytest.mark.parametrize("pref,env,explicit,expected", [
    (None, "en", None, "zh"),
    ("en", "zh", None, "en"),
    ("en", "en", "zh", "zh"),
    ("zh", "zh", "en", "en"),
])
def test_cli_report_language_precedence_is_independent_of_ui(tmp_path, monkeypatch, capsys, pref, env, explicit, expected):
    state = tmp_path / "state"
    state.mkdir()
    (state / "prefs.json").write_text(json.dumps({"lang": pref} if pref else {}), encoding="utf-8")
    monkeypatch.setenv("REA_VIDEO_HOME", str(state))
    monkeypatch.setenv("REA_VIDEO_LANG", env)
    captured = {}

    def decompose(video, out, **options):
        captured.update(options)
        return {"summary": {"verdict": "fixture", "shots": 1, "confidence": 1, "vlm": "fixture"}}

    monkeypatch.setattr(pipeline, "decompose", decompose)
    args = ["decompose", "source.mp4", "--no-vlm", "--no-stems"]
    if explicit:
        args += ["--lang", explicit]
    assert cli.main(args) == 0
    assert captured["lang"] == expected
    capsys.readouterr()


@pytest.fixture(scope="module")
def local_decomposition(tmp_path_factory):
    """Exercise real decode/measure/render locally; keep optional models offline."""
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        LOG.warning("Skipping media integration because ffmpeg/ffprobe are unavailable")
        pytest.skip("ffmpeg and ffprobe are required for the local media integration")
    root = tmp_path_factory.mktemp("english-workflow")
    video = root / "fixture.mp4"
    LOG.info("Generating a 2-second synthetic video for the local workflow")
    subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i",
        "testsrc2=size=320x180:rate=15:duration=2", "-f", "lavfi", "-i",
        "sine=frequency=440:sample_rate=16000:duration=2", "-c:v", "libx264",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", "-y", str(video),
    ], check=True, capture_output=True, timeout=30)
    original_lang = lang()
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("REA_VIDEO_HOME", str(root / "state"))
        patch.setattr(faces, "_DET", False)
        out = root / "output"
        try:
            data = pipeline.decompose(video, out, lang="en", use_vlm=False, ocr=False,
                                      stems=False, memory=False, packaging=False, asr=False,
                                      speakers=False, survey=False, moments=False)
            yield data, out
        finally:
            set_lang(original_lang)


@pytest.mark.parametrize("locale", ["en", "zh"])
def test_review_apply_and_report_round_trip(local_decomposition, tmp_path, monkeypatch, locale):
    data, generated = local_decomposition
    monkeypatch.setenv("REA_VIDEO_HOME", str(tmp_path / "state"))
    out = tmp_path / locale
    shutil.copytree(generated, out)
    data = copy.deepcopy(data)
    data["lang"] = locale
    quote = "原文台词保持不变"
    data["speech"] = {"lines": [{"start": 0.1, "end": 1.1, "text": quote}]}
    with using("zh" if locale == "en" else "en"):
        tasks, answers = review.build_tasks(data, str(out))
    assert tasks["shots"][0]["said"] == quote
    assert bool(CJK.search(tasks["instructions"])) == (locale == "zh")
    answer = answers["shots"][0]
    answer.update(label_probs={"code_render": 1.0}, evidence=[quote],
                  description="Colored geometric shapes move across a test-pattern background." if locale == "en" else "彩色几何图形在测试背景上运动。")
    answer["replication"].update(image_prompt="Colored geometric shapes", video_prompt="The shapes move laterally", video_prompt_en="The shapes move laterally")
    result = review.apply_answers(data, answers, by="localization regression")
    assert result["applied"] == [answer["id"]]
    assert not result["problems"]
    original_lang = lang()
    try:
        updated = pipeline.finalize(data, out)
        stored = json.loads((out / "breakdown.json").read_text(encoding="utf-8"))
        assert stored["lang"] == locale == updated["lang"]
        assert stored["shots"][0]["review"]["evidence"] == [quote]
        assert stored["shots"][0]["review"]["replication"]["image_prompt"] == "Colored geometric shapes"
        md = (out / "report.md").read_text(encoding="utf-8")
        html = (out / "report.html").read_text(encoding="utf-8")
        assert ("How this video was made" in md) == (locale == "en")
        assert ("Part one" in html) == (locale == "en")
        assert quote in md and quote in html
        tasks_again, _ = review.build_tasks(stored, str(out))
        assert tasks_again["instructions"] == tasks["instructions"]
    finally:
        set_lang(original_lang)


def test_whole_video_frames_only_prompt_is_localized_and_discards_unheard_audio(tmp_path):
    captured = []

    class Reader:
        media = "frames"

        def ask_json(self, prompt, media, **kwargs):
            captured.append(prompt)
            return {"summary": "Visible shapes", "music": {"present": True}, "narration": {},
                    "segments": [{"start": 0, "end": 2, "audio": "invented sound"}]}

    records = [{"index": 1, "start": 0, "end": 2, "assets": {"sheet": "sheet.jpg"}}]
    (tmp_path / "sheet.jpg").write_bytes(b"fixture; reader does not decode attachments")
    with using("en"):
        result, mode = pipeline.ask_whole(Reader(), Path("unused.mp4"), 2, records, tmp_path)
    assert mode == "frames"
    assert not CJK.search(captured[0])
    assert "No video or audio is attached" in captured[0]
    assert "music" not in result and "narration" not in result
    assert "audio" not in result["segments"][0]


def test_english_reference_pairs_are_complete_and_sources_have_not_drifted():
    skill = ROOT / "skills" / "rea-video"
    catalog = json.loads((skill / "references" / "localization.json").read_text(encoding="utf-8"))
    assert catalog["schema_version"] == 1
    expected = {"SKILL.md"} | {str(p.relative_to(skill)) for p in (skill / "references").glob("*.md")}
    assert {row["source"] for row in catalog["pairs"]} == expected
    for row in catalog["pairs"]:
        assert (skill / row["english"]).is_file(), row
        assert hashlib.sha256((skill / row["source"]).read_bytes()).hexdigest() == row["source_sha256"], row["source"]


def test_runtime_prompt_sources_have_not_drifted_since_translation_review():
    catalog = json.loads((ROOT / "verification" / "runtime_prompt_sources.json").read_text(encoding="utf-8"))
    for row in catalog["sources"]:
        source = (ROOT / row["path"]).read_text(encoding="utf-8")
        tree = ast.parse(source)
        node = next(node for node in tree.body if isinstance(node, ast.Assign)
                    and any(isinstance(target, ast.Name) and target.id == row["symbol"] for target in node.targets))
        digest = hashlib.sha256(ast.get_source_segment(source, node).encode()).hexdigest()
        assert digest == row["source_sha256"], f"Review English parity for {row['path']}:{row['symbol']}"
    questions = {f"{aspect.key}.{field.key}": field.question for aspect in aspects.REGISTRY
                 for field in aspect.shot_fields + aspect.video_fields if field.question}
    digest = hashlib.sha256(json.dumps(questions, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    assert digest == catalog["aspect_questions_sha256"], "Review translations of changed aspect questions"
