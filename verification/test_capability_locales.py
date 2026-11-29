"""Public, offline parity checks for capability output and supporting translations."""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import logging
import re
import shutil
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LOG = logging.getLogger("verification.capability_locales")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
SPEC = importlib.util.spec_from_file_location("capability_validator", ROOT / "scripts/validate_capabilities.py")
assert SPEC and SPEC.loader
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)


@pytest.fixture(scope="module")
def catalog():
    primitive_doc = validator.load_yaml(validator.CAP / "primitives.yaml")
    primitives = {p["id"]: p for p in primitive_doc["primitives"]}
    models = {}
    for path in sorted((validator.CAP / "models").glob("*.yaml")):
        models.update((m["id"], m) for m in validator.load_yaml(path)["models"])
    by_primitive = {
        pid: [mid for mid, model in models.items()
              if model.get("status") != "shutdown" and pid in model.get("primitives", [])]
        for pid in primitives
    }
    LOG.info("Loaded %d primitives and %d models for locale parity", len(primitives), len(models))
    return primitives, models, by_primitive, primitive_doc["metrics"]


def table_rows(text: str) -> list[list[str]]:
    """Read simple Markdown table rows while preserving escaped pipes in cells."""
    rows = []
    for line in text.splitlines():
        if not line.startswith("|") or re.fullmatch(r"[|\s:\-]+", line):
            continue
        rows.append([cell.strip() for cell in re.split(r"(?<!\\)\|", line)[1:-1]])
    return rows


def test_translation_catalog_covers_current_authored_text(catalog):
    primitives, models, _, metrics = catalog
    translations = validator.load_translations()
    assert validator.validate_translations(primitives, models, metrics, translations) == []
    LOG.debug("All authored names, descriptions, and probe guidance have English translations")


def test_new_source_prose_requires_review_instead_of_chinese_fallback(catalog):
    primitives, models, by_primitive, metrics = catalog
    changed = copy.deepcopy(primitives)
    pid = next(iter(changed))
    changed[pid]["probe"] = "新增探针说明，必须核对英文翻译"
    translations = validator.load_translations()
    assert validator.validate_translations(changed, models, metrics, translations)
    with pytest.raises(KeyError):
        validator.render_matrix(changed, models, by_primitive, metrics, "en", translations)
    LOG.warning("Expected rejection confirmed for a new untranslated source description")


def test_translation_catalog_rejects_untranslated_english_value(catalog):
    primitives, models, _, metrics = catalog
    translations = validator.load_translations()
    source = next(iter(translations))
    translations[source] = "尚未翻译"
    assert validator.validate_translations(primitives, models, metrics, translations)


@pytest.mark.parametrize("lang", ["en", "zh"])
def test_committed_generated_matrix_is_current(catalog, lang):
    primitives, models, by_primitive, metrics = catalog
    expected = validator.render_matrix(primitives, models, by_primitive, metrics, lang)
    assert validator.matrix_path(lang).read_text(encoding="utf-8") == expected, (
        "Run python3 scripts/validate_capabilities.py --matrix after reviewing translations"
    )


def test_both_matrices_preserve_inventory_and_machine_values(catalog):
    primitives, models, _, metrics = catalog
    en = validator.matrix_path("en").read_text(encoding="utf-8")
    zh = validator.matrix_path("zh").read_text(encoding="utf-8")
    en_primitives = table_rows(en.split("## Model inventory", 1)[0])[1:]
    zh_primitives = table_rows(zh.split("## 模型一览", 1)[0])[1:]
    assert [row[0] for row in en_primitives] == [f"`{pid}`" for pid in primitives]
    assert [row[0] for row in en_primitives] == [row[0] for row in zh_primitives]
    for en_row, zh_row in zip(en_primitives, zh_primitives):
        pid = en_row[0].strip("`")
        expected = {mid for mid, model in models.items()
                    if model["status"] != "shutdown" and pid in model["primitives"]}
        assert set(re.findall(r"`([^`]+)`", en_row[2])) == expected
        assert re.findall(r"[●◐○] `[^`]+`", en_row[2]) == re.findall(r"[●◐○] `[^`]+`", zh_row[2])

    en_models = table_rows(en.split("## Model inventory", 1)[1].split("## Primitive reference", 1)[0])[1:]
    zh_models = table_rows(zh.split("## 模型一览", 1)[1])[1:]
    assert len(en_models) == len(zh_models) == len(models)
    canonical = sorted(models.values(), key=lambda model: (model["category"], model["id"]))
    for en_row, zh_row, model in zip(en_models, zh_models, canonical):
        assert en_row[2:5] == zh_row[2:5]
        assert en_row[2:4] == [model["category"], model["status"]]
        assert en_row[4] == str((model.get("limits", {}).get("duration_s") or {}).get("max", ""))
        assert en_row[7] == zh_row[7] == f"{model['verified']['basis']} {model['verified']['date']}"
        assert en_row[5] == {"是": "Yes", "否": "No", "": ""}[zh_row[5]]
        assert en_row[6] == {"是": "Yes", "否": "No", "有条件": "Conditional"}[zh_row[6]]

    assert set(re.findall(r"^### `([^`]+)`", en, re.MULTILINE)) == set(primitives)
    metric_rows = table_rows(en.split("## Verification metrics", 1)[1])[1:]
    assert {row[0].strip("`") for row in metric_rows} == set(metrics)
    assert not validator.CJK.search(en.replace("[中文](MATRIX.md)", ""))


@pytest.mark.parametrize("lang", ["en", "zh"])
def test_check_matrix_reports_stale_output_without_rewriting(catalog, tmp_path, monkeypatch, lang):
    copied = tmp_path / "capabilities"
    shutil.copytree(validator.CAP, copied)
    monkeypatch.setattr(validator, "CAP", copied)
    monkeypatch.setattr(validator, "ROOT", tmp_path)
    path = validator.matrix_path(lang)
    stale = path.read_text(encoding="utf-8") + "\nStale generated content.\n"
    path.write_text(stale, encoding="utf-8")
    before = {p.name: p.read_bytes() for p in copied.glob("MATRIX*.md")}
    assert validator.main(["--check-matrix", "--lang", lang]) == 1
    assert before == {p.name: p.read_bytes() for p in copied.glob("MATRIX*.md")}
    LOG.info("The %s stale-matrix check failed as required and left both files untouched", lang)


def test_english_validation_diagnostics(catalog, caplog):
    with caplog.at_level(logging.INFO, logger="rea_video.capabilities"):
        assert validator.main(["--check-matrix", "--lang", "en"]) == 0
    records = [record.getMessage() for record in caplog.records if record.name == "rea_video.capabilities"]
    assert records and any("Validation passed" in message for message in records)
    assert not any(validator.CJK.search(message) for message in records)


def test_supporting_translation_sources_have_been_reviewed():
    manifest = json.loads((ROOT / "verification/supporting_doc_sources.json").read_text(encoding="utf-8"))
    expected = {
        "rea_video/capabilities/README.md": "rea_video/capabilities/README.en.md",
        "eval/RESULTS.md": "docs/en/evaluation.md",
        "docs/cases/v11/report.md": "docs/cases/v11/report_en.md",
        "docs/cases/v12/report.md": "docs/cases/v12/report_en.md",
    }
    assert manifest["source_language"] == "zh" and manifest["target_language"] == "en"
    assert {pair["source"]: pair["english"] for pair in manifest["pairs"]} == expected
    assert len(manifest["pairs"]) == len(expected)
    for pair in manifest["pairs"]:
        source = ROOT / pair["source"]
        english = ROOT / pair["english"]
        assert english.is_file() and english.read_text(encoding="utf-8").strip()
        actual = hashlib.sha256(source.read_bytes()).hexdigest()
        if actual != pair["source_sha256"]:
            LOG.error("Source changed after translation review: %s", pair["source"])
        assert actual == pair["source_sha256"], (
            f"Review {pair['english']} against changed source {pair['source']} before refreshing its hash"
        )


def test_evaluation_tables_preserve_reported_numbers():
    source = table_rows((ROOT / "eval/RESULTS.md").read_text(encoding="utf-8"))
    english = table_rows((ROOT / "docs/en/evaluation.md").read_text(encoding="utf-8"))
    assert len(source) == len(english)
    for index, (source_row, english_row) in enumerate(zip(source, english)):
        assert len(source_row) == len(english_row)
        # Match numbers even inside unchanged dataset/model IDs, as well as table measurements.
        assert re.findall(r"\d+(?:\.\d+)?", " ".join(source_row)) == re.findall(
            r"\d+(?:\.\d+)?", " ".join(english_row)
        ), f"Numeric mismatch in evaluation table row {index}: {source_row} vs {english_row}"


@pytest.mark.parametrize("case, count", [("v11", 14), ("v12", 8)])
def test_case_translations_keep_every_shot_measurement_and_frame(case, count):
    directory = ROOT / "docs/cases" / case
    source = (directory / "report.md").read_text(encoding="utf-8")
    english = (directory / "report_en.md").read_text(encoding="utf-8")
    pattern = r'<details class="ref"><summary>#(\d+) ([^<]+)</summary>(.*?)</details>'
    source_shots = re.findall(pattern, source, re.DOTALL)
    english_shots = re.findall(pattern, english, re.DOTALL)
    assert len(source_shots) == len(english_shots) == count
    for source_shot, english_shot in zip(source_shots, english_shots):
        assert source_shot[0] == english_shot[0]
        # Exact times, scores, noise, colors, light ratios, and frame-rate clues survive translation.
        assert re.findall(r"\d+(?:\.\d+)?", " ".join(source_shot)) == re.findall(
            r"\d+(?:\.\d+)?", " ".join(english_shot)
        ), f"Shot {source_shot[0]} in {case} changed a recorded number"
        assert re.findall(r"!\[[^]]*\]\(([^)]+)\)", source_shot[2]) == re.findall(
            r"!\[[^]]*\]\(([^)]+)\)", english_shot[2]
        )
        assert "**Visible observations**" in english_shot[2]
        assert "**Inferred production method**" in english_shot[2]
        assert "First-frame image prompt:" in english_shot[2] and "Video prompt:" in english_shot[2]
    assert re.findall(r"!\[[^]]*\]\(([^)]+)\)", source) == re.findall(r"!\[[^]]*\]\(([^)]+)\)", english)


def test_english_cases_route_to_all_seven_english_reports():
    page = (ROOT / "docs/en/cases.md").read_text(encoding="utf-8")
    expected = {"v11", "v12", "dual_role", "salted_egg", "v10", "qing_mv", "unboxing"}
    assert set(re.findall(r"\.\./cases/([^/]+)/report_en\.md", page)) == expected
    assert not re.search(r"\.\./cases/[^/]+/report\.md", page)
    for case in expected:
        assert (ROOT / "docs/cases" / case / "report_en.md").is_file()
