# Using capsule-cinema

**Default assembly works without Capsule Cinema.** `assemble --retime smooth` assembles the video locally and writes a side-by-side `compare.mp4`. The remake is `remake.mp4` when the source has an audio track, or `remake_silent.mp4` when the source has no audio track and no text overlays are added. If both `<capsule-root>/scripts/remake_reference.py` and the remake exist, it also runs the script’s `compare` command.

`assemble --retime warp`, `remake` and `remake-run` require Capsule Cinema’s `scripts/remake_reference.py`. `capsule-draft` runs this package’s `rea_video/integrations/to_capsule.py` in Capsule Cinema’s Python environment to read its `.env`. Downstream calls choose the interpreter in this order: `--python` (on `remake-run` and `capsule-draft`) > `$CAPSULE_CINEMA_PYTHON` > `<capsule-root>/.venv/bin/python` > the current interpreter.

```bash
CC=~/code/github/capsule-cinema          # capsule-cinema repo

# 1) Decompose (VLM recommended; reuses capsule-cinema's Gemini config; add --lang en for an English report)
rea-video --env-file $CC/.env decompose ref.mp4 -o out/ref --vlm

# 2a) Generate a capsule draft (no changes to capsule-cinema's code; injects the breakdown through tool_factory)
rea-video capsule-draft out/ref/breakdown.json \
    --capsule-root $CC --capsule-name my_ref_remake            # add --write-capsule to save it under capsules/

# 2b) Remake: plan from intent and model → generation jobs → capsule-cinema generates → assemble on the original timeline with a comparison video
rea-video plan out/ref --model seedance-2.5               # reads out/ref/remake/intent.yaml; final prompts go in remake/prompts.json
rea-video remake-plan out/ref/breakdown.json --capsule-root $CC
rea-video remake-run out/ref/remake/jobs.json --dry-run   # inspect the jobs first
rea-video remake-run out/ref/remake/jobs.json             # real calls (billed)
rea-video assemble out/ref/breakdown.json out/ref/remake/results.json
```

- Generated shots: each call of a generation unit is one job. The input type follows the plan (source reference video / one source key frame per shot / first and last frames / text only), and the prompt is the final version in `remake/prompts.json`. No jobs are written if the plan checks report errors.
- Still pan-and-zoom shots and held frames: no model call. `assemble` rebuilds them locally from the measured zoom and pan.
- Code-rendered and screen-recorded shots: the source is kept by default (`keep_original`). To rebuild them, implement the report's text tracks and layout in Remotion.
- To run part of a plan: `remake-run ... --only G2` (a generation unit), or `--only 2,5` / `--only shot_002` (the units containing those shots). If any shot produces no video, the command exits non-zero and the details are in results.json.
- If capsule-cinema isn't at the default path (`~/code/github/capsule-cinema`), set it once with `rea-video prefs capsule_root <path>`, or pass `--capsule-root` every time. `remake-run` must use the same root as `remake-plan`.
