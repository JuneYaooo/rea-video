# Maintaining English and Chinese parity

The public `verification/` checks run without private videos, private evaluation
labels, a VLM endpoint or provider credentials. They complement the maintainer's
existing ignored `tests/` and private evaluation suite; they do not replace a
visual quality evaluation of live model answers.

## Run the public checks

Install the normal development dependencies and FFmpeg, then run:

```sh
python -m pip install -e '.[ocr,dev]'
python scripts/validate_capabilities.py --check-matrix
python -m pytest -q verification
```

The media integration generates a small synthetic video, runs real local
decoding, deterministic analysis and report generation, then exercises review,
answer application and regeneration in English and Chinese. Network-backed face
model downloads, OCR, ASR, stems and external VLM calls are deliberately disabled
for that reproducible fixture. The test reports a skip if FFmpeg is unavailable;
CI installs FFmpeg, so the integration is exercised there.

## Language contracts

- UI selection remains explicit `--lang`, then `REA_VIDEO_LANG`, then the saved
  preference. `REA_VIDEO_LANG` alone does not change the report language.
- Report selection remains explicit `--lang`, then the saved `lang` preference,
  then Chinese. The result is stored in `breakdown.json` and governs later review
  and report regeneration.
- Runtime guidance is composed when tasks are built. Imports must not freeze
  the language of aspect questions, shot/whole-video prompts or review guidance.
- Translate instructions, explanations and generated prompts. Preserve schema
  keys, coded enum values, numeric measurements, model IDs, original transcripts,
  OCR/captions, quoted evidence, names, URLs and paths.
- Changing the UI/report language never implies that a third-party media model
  gains support for that language. Keep limitations and uncertain evidence.

## Translation review and drift guards

The single discoverable skill routes English requests to the complete English
workflow and reference set under `skills/rea-video/references/en/`. The
`references/localization.json` inventory records each Chinese source and its
English counterpart. Public checks fail when a source changes or a reference
translation is missing.

Runtime Chinese prompt sources are tracked in
`verification/runtime_prompt_sources.json`; the tests also cover every registered
aspect question and compare the English/Chinese JSON schema shapes and coded
values. Additional task and supporting-document inventories sit beside the
tests. Hashes detect drift; they do **not** establish translation quality. When
they fail, compare both languages, update the translation, then refresh only the
reviewed source hashes. Do not blindly bless changed hashes.

Capability matrices are rendered from the same canonical YAML model/capability
data, using the English translation catalog for human-readable prose. Run the
generator with `--matrix` to update both matrices; `--check-matrix` is read-only.
Do not translate model identifiers or alter scores to make prose agree.

## Validation boundaries

Offline checks establish routing, prompt contracts, preservation of source
text, local report regeneration and documentation/data parity. They do not
prove equal classification or generation quality from a live Chinese/English
VLM, nor do translated historical case reports constitute a new evaluation.
Run the maintainer's private evaluation corpus and a representative live-model
comparison before claiming model-quality parity.
