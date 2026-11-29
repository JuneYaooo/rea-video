# Capability map

[中文](README.md) · [English matrix](MATRIX.en.md)

The models form rea-video's instruction set. Reverse engineering a video means working back from each shot to the generation calls or code rendering that can reproduce it most reliably with the available tools. This map records those capabilities as validated data, with evidence sources and verification dates that can become stale.

The [capability matrix](MATRIX.en.md) is generated from the same model, primitive, and routing data as the Chinese matrix. It includes English primitive descriptions and verification metrics. Model identifiers, limits, confidence ratings, and results are shared data, not separately maintained English claims.

## Structure

The map connects detected shot signals to vendor-independent capability primitives, then to concrete models and tools that implement them.

- **`primitives.yaml`** defines the analysis, image, video, character, 3D, audio, code-rendering, and post-production primitives and their verification metrics. Routing refers to primitive IDs, so changing a model vendor does not require changing the routing vocabulary. The generated matrix lists the current inventory; avoid treating counts in prose as a fixed contract.
- **`models/*.yaml`** contains one record per model, grouped by category: `video` for generation/editing; `character` for motion transfer, avatars, lip sync, and try-on; `image`; `audio`; `threed`; `analysis` for vision models and deterministic analysis tools; and `render-post` for rendering, composition, upscaling, and frame interpolation.
- **`prompting.yaml`** records prompting guidance by model ID: structure, language, length, shot/time formatting, reference inputs, dialogue and sound, negative instructions, camera movement, first/last-frame modes, frame requirements, automatic rewriting, and known pitfalls. `basis` identifies the evidence source; `unverified` preserves unresolved or conflicting claims. Its opening `keyframes` list applies across models. Inspect a model with `rea-video models <id>` and use its own requirements when preparing a remake plan.
- **`routing.yaml`** contains signal definitions, the two-stage split from editing shots to generation units and layers, visual/audio/post-production routes, cost policy, confirmation points, and prompt rules.
- **`matrix.en.json`** translates the display text used by the generated English matrix. Its keys are the exact source strings, so changing a source label or explanation requires updating its English translation. It does not override model IDs or routing data.

## Reading a model record

| Field | Meaning |
| --- | --- |
| `id` | Globally unique identifier, in lowercase with hyphens. |
| `status` | `ga`, `preview`, `limited`, `deprecated`, or `shutdown`. The router skips `shutdown` entries. |
| `access` | `app`, `api`, `api-aggregator`, or `open-weights`. |
| `primitives` | Supported capability IDs. |
| `limits` | Duration, resolution, reference-input counts, keyframe counts, and other bounds. `exclusive_inputs` lists input groups that cannot be combined in one request, such as first/last frames and reference images; select one compatible mode per generation unit. |
| `cost.usd_per_s` | Relative cost used to rank routes and estimate budgets. |
| `license` | `commercial` is `true`, `false`, or `conditional`, accompanied by the recorded explanation. `regions_excluded` records regional restrictions. A `conditional` table entry is not unconditional permission; consult the model's license notes and linked license. |
| `verified.basis` | Evidence strength, from strongest to weakest: `probe` (project test), `user` (user test), `vendor` (official documentation), `third-party`, and `knowledge` (general/training knowledge). |
| `verified.date` | Date of that verification, not a guarantee that the service remains unchanged. The validator flags entries older than 90 days. |
| `confidence` | `high`, `medium`, or `low`, displayed as ●, ◐, or ○. Confidence expresses the quality of the recorded evidence, not a measured success rate for every task. |
| `probe_scores` | Reserved for scores written by capability probes. |

The primitive table omits shut-down models from its available-model column. The model inventory retains their records and status so their history is not silently lost. Blank cells mean the source record does not supply that value; they do not mean zero or unsupported.

## Maintenance

1. Add or update the appropriate `models/*.yaml` entry, including source links and `verified.date`. For video models, also maintain their prompting guidance in `prompting.yaml`.
2. Run `python3 scripts/validate_capabilities.py --matrix`. This validates schemas and references, checks that preferred models implement a routed primitive, reports capability gaps/stale entries, checks English display coverage, and regenerates both matrices. Use `--lang en` for English diagnostics and the English matrix only, or `--lang zh` for the Chinese matrix only. Use `--check-matrix` to verify committed generated output without modifying it.
3. Record user-tested findings in `strengths` with `basis: user`; distinguish them from vendor claims or a project probe.
4. When a model shuts down, preserve its record with `status: shutdown` and remove it from preferred routes.
5. Capability probes remain planned work: a small test set per primitive, described by `probe`, should populate `probe_scores` and inform routing. The presence of a probe description does not mean that probe has already been implemented or run.

The validator and both generated matrices use the canonical capability data. Update the matching translations when a Chinese label or explanation changes; do not edit either generated matrix by hand. Run the public English/Chinese verification checks described in the [English workflow](../../docs/en/workflow.md) when changing the language path.

The supporting prose is paired in [`verification/supporting_doc_sources.json`](../../verification/supporting_doc_sources.json). When a source guide, evaluation report, or case report changes, review its English counterpart before refreshing the recorded source SHA-256. These hashes detect source drift; they do not replace semantic review. The public tests also compare evaluation-table numbers, per-shot measurements and image links, and the generated model inventory across languages.

## Recorded limitations and missing work

These are the limitations recorded in the Chinese capability guide, not a new verification of current vendor availability:

- Many release months and detailed specifications come from third-party summaries and have `medium` or `low` confidence. They need checking against probes or official documentation.
- Some records describe models retrained from MiniMax H3, including Pika H3 Flex, HeyGen Video 1, Utopai X, and P-Video-2-Pro. Their license requirements must be read together with H3's requirements.
- The guide records no official prompting instructions for HappyHorse 1.0, SkyReels V4, Grok Imagine Video 1.5 Lite, Utopai X, P-Video-2-Pro, and Higgsfield Genjutsu; their prompting entries are missing.
- Rumored models without an official page were excluded: Veo 3.2/4, Gemini Omni Pro, Runway Gen-5, Luma Ray 4, Hunyuan Video 2.0, and Midjourney Video V2.
- Jimeng image tools, Kolors, Jianying/CapCut avatar and export capabilities, and Chinese avatar tools such as Chanjing and Shanjian are not included where model-level release information was not found.

Keep these limitations synchronized with [the Chinese guide](README.md), and consult the source links and verification dates before making a model-selection decision.
