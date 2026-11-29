#!/usr/bin/env python3
"""Validate the shared capability data and generate or check both language matrices.

Examples:
  python3 scripts/validate_capabilities.py
  python3 scripts/validate_capabilities.py --matrix
  python3 scripts/validate_capabilities.py --check-matrix --lang en

Validate model schemas, unique IDs, primitive/route/metric references, preferred
model support, stale verification dates, prompting metadata, and English display
coverage. Model IDs, enum values, dates, and numeric data are shared by both locales.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import logging
import re
import sys
from pathlib import Path

import yaml
try:
    from jsonschema import Draft202012Validator as SchemaValidator
except ImportError:  # Compatibility with older jsonschema releases.
    from jsonschema import Draft7Validator as SchemaValidator

ROOT = Path(__file__).resolve().parent.parent
CAP = ROOT / "rea_video" / "capabilities"
STALE_DAYS = 90
LOG = logging.getLogger("rea_video.capabilities")
CJK = re.compile(r"[\u3400-\u9fff]")
MESSAGE_LANG = "zh"


def message(zh: str, en: str) -> str:
    return en if MESSAGE_LANG == "en" else zh


def _normalize(x):
    """Normalize YAML date objects to ISO strings before schema validation."""
    if isinstance(x, (dt.date, dt.datetime)):
        return x.isoformat()
    if isinstance(x, dict):
        return {k: _normalize(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_normalize(v) for v in x]
    return x


def load_yaml(p: Path):
    with p.open(encoding="utf-8") as f:
        return _normalize(yaml.safe_load(f))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--matrix", action="store_true", help="Regenerate the selected language matrices")
    output.add_argument("--check-matrix", action="store_true", help="Check generated matrices without writing files")
    parser.add_argument("--lang", choices=("zh", "en", "all"), default="all",
                        help="Matrix language; all preserves Chinese diagnostics and checks both outputs (default)")
    parser.add_argument("--verbose", action="store_true", help="Include DEBUG diagnostics")
    args = parser.parse_args(argv)
    global MESSAGE_LANG
    MESSAGE_LANG = "en" if args.lang == "en" else "zh"
    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.INFO,
                        format="%(asctime)s %(levelname)s [capabilities] %(message)s")
    errors: list[str] = []
    warnings: list[str] = []

    schema = json.loads((CAP / "schema.json").read_text(encoding="utf-8"))
    validator = SchemaValidator(schema)

    prim_doc = load_yaml(CAP / "primitives.yaml")
    metrics = set(prim_doc["metrics"].keys())
    primitives = {p["id"]: p for p in prim_doc["primitives"]}
    if len(primitives) != len(prim_doc["primitives"]):
        errors.append(message("primitives.yaml 中存在重复的原语 id", "Duplicate primitive IDs in primitives.yaml"))
    for p in prim_doc["primitives"]:
        for m in p.get("metrics", []):
            if m not in metrics:
                errors.append(message(f"原语 {p['id']} 引用了未定义的指标 {m}",
                                      f"Primitive {p['id']} references undefined metric {m}"))

    models: dict[str, dict] = {}
    model_file: dict[str, str] = {}
    for f in sorted((CAP / "models").glob("*.yaml")):
        doc = load_yaml(f) or {}
        for m in doc.get("models", []):
            mid = m.get("id", "<missing id>")
            LOG.debug("Validating model %s from %s", mid, f.name)
            for e in validator.iter_errors(m):
                loc = "/".join(str(x) for x in e.absolute_path)
                errors.append(message(f"{f.name}:{mid}: schema 错误 {loc}: {e.message}",
                                      f"{f.name}:{mid}: schema error {loc}: {e.message}"))
            if mid in models:
                errors.append(message(f"模型 id 重复: {mid}（{model_file[mid]} 与 {f.name}）",
                                      f"Duplicate model ID: {mid} ({model_file[mid]} and {f.name})"))
            models[mid] = m
            model_file[mid] = f.name
            for pid in m.get("primitives", []):
                if pid not in primitives:
                    errors.append(message(f"{f.name}:{mid}: 未知原语 {pid}", f"{f.name}:{mid}: unknown primitive {pid}"))
            d = m.get("verified", {}).get("date")
            if d:
                age = (dt.date.today() - dt.date.fromisoformat(d)).days
                if age > STALE_DAYS:
                    warnings.append(message(f"{mid}: 验证日期 {d} 已超过 {STALE_DAYS} 天，需要复核",
                                            f"{mid}: verification date {d} is older than {STALE_DAYS} days; review needed"))

    live = {k: v for k, v in models.items() if v.get("status") != "shutdown"}
    by_prim: dict[str, list[str]] = {p: [] for p in primitives}
    for mid, m in live.items():
        for pid in m.get("primitives", []):
            if pid in by_prim:
                by_prim[pid].append(mid)
    for pid, ms in by_prim.items():
        if not ms:
            warnings.append(message(f"原语 {pid} 目前没有可用模型", f"Primitive {pid} currently has no available model"))

    routing = load_yaml(CAP / "routing.yaml")
    signals = set(routing.get("signals", {}).keys())
    for sname, s in routing.get("signals", {}).items():
        for pid in s.get("detected_by", []):
            if pid not in primitives:
                errors.append(message(f"signal {sname}: 未知原语 {pid}", f"Signal {sname}: unknown primitive {pid}"))

    def check_rule(r: dict, kind: str) -> None:
        rid = r.get("id", "<no id>")
        for s in (r.get("when") if isinstance(r.get("when"), list) else []):
            if s not in signals:
                errors.append(message(f"{kind} {rid}: 未知 signal {s}", f"{kind} {rid}: unknown signal {s}"))
        route = r.get("route", [])
        for pid in route:
            if pid not in primitives:
                errors.append(message(f"{kind} {rid}: 未知原语 {pid}", f"{kind} {rid}: unknown primitive {pid}"))
        for mid in r.get("prefer", []):
            if mid not in models:
                errors.append(message(f"{kind} {rid}: 未知模型 {mid}", f"{kind} {rid}: unknown model {mid}"))
                continue
            if models[mid].get("status") == "shutdown":
                errors.append(message(f"{kind} {rid}: 引用了已关停模型 {mid}", f"{kind} {rid}: references shut-down model {mid}"))
            if not set(models[mid]["primitives"]) & set(route):
                errors.append(message(f"{kind} {rid}: 模型 {mid} 不支持 route 中任何原语 {route}",
                                      f"{kind} {rid}: model {mid} supports none of the route primitives {route}"))
        for met in r.get("verify", []):
            if met not in metrics:
                errors.append(message(f"{kind} {rid}: 未知指标 {met}", f"{kind} {rid}: unknown metric {met}"))
        for pid in route:
            if pid in by_prim and not by_prim[pid]:
                errors.append(message(f"{kind} {rid}: 原语 {pid} 没有任何可用模型", f"{kind} {rid}: primitive {pid} has no available model"))

    for key in ("rules", "audio_rules", "post_rules"):
        ids = [r.get("id") for r in routing.get(key, [])]
        if len(ids) != len(set(ids)):
            errors.append(message(f"routing.{key} 中存在重复 id", f"Duplicate IDs in routing.{key}"))
        for r in routing.get(key, []):
            check_rule(r, key)

    # Validate prompting guidance without changing its analysis contract.
    notes = load_yaml(CAP / "prompting.yaml") or {}
    text_keys = {"structure", "language", "length", "multi_shot", "references", "dialogue", "negatives", "camera", "frame_mode", "frames", "rewriter"}
    list_keys = {"pitfalls", "unverified", "sources"}
    if not all(isinstance(x, str) for x in notes.get("keyframes", [])):
        errors.append(message("prompting.yaml: keyframes 每一条都应是字符串", "prompting.yaml: every keyframes entry must be a string"))
    for mid, n in (notes.get("models") or {}).items():
        if mid not in models:
            errors.append(message(f"prompting.yaml: 未知模型 {mid}", f"prompting.yaml: unknown model {mid}"))
        if n.get("basis") not in ("probe", "user", "vendor", "third-party", "knowledge"):
            errors.append(message(f"prompting.yaml:{mid}: basis 缺失或取值不对", f"prompting.yaml:{mid}: missing or invalid basis"))
        if not n.get("sources") or not all(str(u).startswith("http") for u in n["sources"]):
            errors.append(message(f"prompting.yaml:{mid}: sources 至少一个 http(s) 链接", f"prompting.yaml:{mid}: sources must include an http(s) link"))
        for k, x in n.items():
            if k == "basis":
                continue
            if k == "lint":  # machine-checked format rules for final prompts (rea_video/generation.py lint_prompt)
                ok = isinstance(x, dict) and set(x) <= {"language", "max_chars", "max_cjk", "require", "forbid"} and all(
                    isinstance(f, dict) and f.get("re") and f.get("why") and set(f) <= {"re", "why", "when", "level"}
                    and f.get("when") in (None, "refs") and f.get("level") in (None, "error", "warn") for f in x.get("forbid") or [])
                if not ok:
                    errors.append(message(f"prompting.yaml:{mid}: lint 格式不对", f"prompting.yaml:{mid}: invalid lint structure"))
                continue
            if k == "draft":  # the layout of the tool's prompt draft for this model (rea_video/generation.py _draft)
                keys = {"lang", "head", "shot", "first_shot", "remix_shot", "join", "image_tag", "video_tag",
                        "negatives_line", "camera_brackets", "dialogue_fmt", "sfx_fmt", "tail"}
                ok = isinstance(x, dict) and set(x) <= keys and x.get("lang") in (None, "zh", "en")
                for f in ("shot", "first_shot", "remix_shot"):
                    for v in ((x or {}).get(f).values() if isinstance((x or {}).get(f), dict) else [(x or {}).get(f)]):
                        try:
                            v and v.format(i=1, I_WORD="ONE", text="", a="", z="", at="", s0=0, s1=1, d=1)
                        except (KeyError, IndexError, ValueError):
                            ok = False
                for f in ("dialogue_fmt", "sfx_fmt"):
                    for v in ((x or {}).get(f).values() if isinstance((x or {}).get(f), dict) else [(x or {}).get(f)]):
                        try:
                            v and v.format(speaker="S1", lang="English", text="", emotion="")
                        except (KeyError, IndexError, ValueError):
                            ok = False
                if not ok:
                    errors.append(message(f"prompting.yaml:{mid}: draft 格式不对", f"prompting.yaml:{mid}: invalid draft structure"))
                continue
            if k in text_keys and not isinstance(x, str) or k in list_keys and not (isinstance(x, list) and all(isinstance(i, str) for i in x)):
                errors.append(message(f"prompting.yaml:{mid}: 字段 {k} 类型不对", f"prompting.yaml:{mid}: incorrect type for field {k}"))
            elif k not in text_keys | list_keys:
                errors.append(message(f"prompting.yaml:{mid}: 未知字段 {k}", f"prompting.yaml:{mid}: unknown field {k}"))
        if mid in models:
            m_aud = (models[mid].get("audio") or {}).get("native")
            dlg = str(n.get("dialogue") or "")
            if m_aud is True and ("没有音频" in dlg or "没有原生音频" in dlg):
                errors.append(message(f"{mid}: models 标了 audio.native=true，但 prompting.yaml 写无原生音频",
                                      f"{mid}: audio.native=true conflicts with prompting.yaml's no-native-audio guidance"))
            if m_aud is False and "video.native_audio" in (models[mid].get("primitives") or []):
                errors.append(message(f"{mid}: audio.native=false 但 primitives 含 video.native_audio",
                                      f"{mid}: audio.native=false conflicts with primitive video.native_audio"))
    for mid, m in live.items():
        if m.get("category") == "video" and mid not in (notes.get("models") or {}):
            warnings.append(message(f"{mid}: 还没有提示词写法（prompting.yaml）", f"{mid}: no prompting guidance in prompting.yaml yet"))

    translations = load_translations()
    errors.extend(validate_translations(primitives, models, prim_doc["metrics"], translations))
    LOG.info(message(
        f"原语 {len(primitives)} 个，指标 {len(metrics)} 个，模型 {len(models)} 个（可用 {len(live)}），"
        f"画面规则 {len(routing.get('rules', []))} 条，音频规则 {len(routing.get('audio_rules', []))} 条",
        f"{len(primitives)} primitives, {len(metrics)} metrics, {len(models)} models ({len(live)} available), "
        f"{len(routing.get('rules', []))} visual rules, {len(routing.get('audio_rules', []))} audio rules"))
    for w in warnings:
        LOG.warning("%s", w)
    for e in errors:
        LOG.error("%s", e)

    if (args.matrix or args.check_matrix) and not errors:
        for lang in (("zh", "en") if args.lang == "all" else (args.lang,)):
            path = matrix_path(lang)
            rendered = render_matrix(primitives, models, by_prim, prim_doc["metrics"], lang, translations)
            if args.check_matrix:
                if not path.is_file() or path.read_text(encoding="utf-8") != rendered:
                    errors.append(message(f"能力矩阵已过期：{path.relative_to(ROOT)}，请运行 --matrix",
                                          f"Generated matrix is stale: {path.relative_to(ROOT)}; run --matrix"))
                    LOG.error("%s", errors[-1])
                else:
                    LOG.info(message(f"能力矩阵已同步：{path.relative_to(ROOT)}", f"Generated matrix is current: {path.relative_to(ROOT)}"))
            else:
                path.write_text(rendered, encoding="utf-8")
                LOG.info(message(f"已写出 {path.relative_to(ROOT)}", f"Wrote {path.relative_to(ROOT)}"))

    if errors:
        LOG.error(message(f"校验失败：{len(errors)} 个错误", f"Validation failed: {len(errors)} errors"))
        return 1
    LOG.info(message("校验通过", "Validation passed"))
    return 0


def load_translations() -> dict[str, str]:
    doc = json.loads((CAP / "matrix.en.json").read_text(encoding="utf-8"))
    if doc.get("source_language") != "zh" or doc.get("target_language") != "en":
        raise ValueError("matrix.en.json must translate zh to en")
    translations = doc.get("translations")
    if not isinstance(translations, dict) or not all(isinstance(k, str) and isinstance(v, str) and v.strip()
                                                      for k, v in translations.items()):
        raise ValueError("matrix.en.json translations must map source strings to nonempty English strings")
    return translations


def display_text(value: str, lang: str, translations: dict[str, str]) -> str:
    """Never silently leak untranslated authored Chinese into the English matrix."""
    if lang == "zh":
        return value
    if CJK.search(value):
        value = translations[value]
    return value.replace("（", " (").replace("）", ")").replace("，", ", ")


def validate_translations(primitives: dict, models: dict, metrics: dict, translations: dict[str, str]) -> list[str]:
    required: set[str] = set()
    for item in primitives.values():
        required.update(item[k] for k in ("name", "use_when", "probe") if item.get(k))
    for item in models.values():
        required.update(item[k] for k in ("name", "vendor"))
    for item in metrics.values():
        required.update(item[k] for k in ("name", "desc"))
    missing = sorted(s for s in required if CJK.search(s) and s not in translations)
    invalid = sorted(s for s, translated in translations.items() if CJK.search(translated))
    errors = [message(f"matrix.en.json 缺少翻译：{s}", f"matrix.en.json is missing a translation for: {s}") for s in missing]
    errors.extend(message(f"matrix.en.json 英文译文仍含中文：{s}", f"matrix.en.json English translation still contains Chinese: {s}") for s in invalid)
    return errors


def matrix_path(lang: str) -> Path:
    if lang not in ("zh", "en"):
        raise ValueError(f"Unsupported matrix language: {lang}")
    return CAP / ("MATRIX.en.md" if lang == "en" else "MATRIX.md")


def render_matrix(primitives: dict, models: dict, by_prim: dict, metrics: dict | None = None,
                  lang: str = "zh", translations: dict[str, str] | None = None) -> str:
    """Render locale-specific prose around the same identifiers and model records."""
    matrix_path(lang)
    translations = translations if translations is not None else load_translations()
    def tr(value: str) -> str:
        return display_text(value, lang, translations).replace("|", "\\|").replace("\n", " ")
    conf = {"high": "●", "medium": "◐", "low": "○"}
    lines = [
        "# Capability matrix (generated; do not edit by hand)", "",
        "[中文](MATRIX.md) · [How to read the map](README.en.md)", "",
        "Generated from the shared `rea_video/capabilities/` data with `python3 scripts/validate_capabilities.py --matrix`.",
        "Confidence: ● high, ◐ medium, ○ low. Shut-down models are excluded from available-model lists; their status remains in the inventory.",
        "Blank cells mean unspecified, not zero. Conditional commercial use requires checking the recorded license and its source.", "",
        "| Primitive | Name | Available models |", "|---|---|---|",
    ] if lang == "en" else [
        "# 能力矩阵（自动生成，请勿手改）",
        "",
        "[English](MATRIX.en.md)",
        "",
        "由 `python3 scripts/validate_capabilities.py --matrix` 根据 `rea_video/capabilities/` 生成。",
        "置信度：● high ◐ medium ○ low。已关停的模型不列出。",
        "",
        "| 原语 | 名称 | 可用模型 |",
        "|---|---|---|",
    ]
    for pid, p in primitives.items():
        ms = sorted(by_prim[pid])
        cell = (", " if lang == "en" else "、").join(f"{conf[models[m]['confidence']]} `{m}`" for m in ms) or ("— (gap)" if lang == "en" else "—（空缺）")
        lines.append(f"| `{pid}` | {tr(p['name'])} | {cell} |")
    lines += (["", "## Model inventory", "", "| Model | Vendor | Category | Status | Maximum duration (s) | Native audio | Commercial use | Verification basis |", "|---|---|---|---|---|---|---|---|"]
              if lang == "en" else ["", "## 模型一览", "", "| 模型 | 厂商 | 类别 | 状态 | 时长上限(s) | 原生音频 | 商用 | 验证依据 |", "|---|---|---|---|---|---|---|---|"])
    for mid, m in sorted(models.items(), key=lambda kv: (kv[1]["category"], kv[0])):
        dur = (m.get("limits", {}).get("duration_s") or {}).get("max", "")
        aud = ({True: "Yes", False: "No"} if lang == "en" else {True: "是", False: "否"}).get((m.get("audio") or {}).get("native"), "")
        com = ({True: "Yes", False: "No", "conditional": "Conditional"} if lang == "en" else {True: "是", False: "否", "conditional": "有条件"})[m["license"]["commercial"]]
        lines.append(f"| {tr(m['name'])} | {tr(m['vendor'])} | {m['category']} | {m['status']} | {dur} | {aud} | {com} | {m['verified']['basis']} {m['verified']['date']} |")
    if lang == "en":
        lines += ["", "## Primitive reference", "", "Probe descriptions are proposed measurements, not a claim that a probe was implemented or run."]
        for pid, p in primitives.items():
            lines += ["", f"### `{pid}` — {tr(p['name'])}", "",
                      f"- Inputs: {', '.join('`' + i + '`' for i in p['inputs'])}; output: `{p['output']}`."]
            if p.get("use_when"):
                lines.append(f"- Use when: {tr(p['use_when'])}")
            if p.get("metrics"):
                lines.append("- Verify with: " + ", ".join(f"`{m}`" for m in p["metrics"]) + ".")
            if p.get("probe"):
                lines.append(f"- Probe: {tr(p['probe'])}")
        if metrics:
            lines += ["", "## Verification metrics", "", "| ID | Name | Measurement |", "|---|---|---|"]
            for key, metric in metrics.items():
                lines.append(f"| `{key}` | {tr(metric['name'])} | {tr(metric['desc'])} |")
    return "\n".join(lines) + "\n"


def write_matrix(primitives: dict, models: dict, by_prim: dict, metrics: dict | None = None,
                 lang: str = "zh", translations: dict[str, str] | None = None) -> None:
    matrix_path(lang).write_text(render_matrix(primitives, models, by_prim, metrics, lang, translations), encoding="utf-8")


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError, yaml.YAMLError) as exc:
        logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s [capabilities] %(message)s")
        LOG.error("Validation could not run: %s", exc)
        sys.exit(1)
