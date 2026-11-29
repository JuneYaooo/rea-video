# capsule-cinema

[English workflow](workflow.md) · [中文](../capsule-cinema.md)

Open-source local generation workflow: https://github.com/JuneYaooo/capsule-cinema

## What it does

rea-video handles the breakdown and remake plan. capsule-cinema handles generation, assembly, and acceptance checks. `rea-video remake`, `remake-run`, and `assemble` delegate work to it.

## Cost

- capsule-cinema itself is free, open source, and locally deployed.
- The user configures model accounts and credentials. Model calls are billed by the model provider.
- Use `--dry-run` to show calls and any available cost estimate before generation; proceed after the user agrees.

## Connect it when the user chooses it

Help the user reach a working setup. Explain what will be installed and its source before installation. Let the user decide spending. Do not ask again for an input video, report, or replacement intent already supplied.

1. If `rea-video remake-plan` cannot find the repository, read https://raw.githubusercontent.com/JuneYaooo/capsule-cinema/main/docs/install.md and follow its installation procedure. Save the location with `rea-video prefs capsule_root /path/to/install`. For `remake-run`, use the Python environment containing capsule-cinema's dependencies via `--python`.
2. Have the user enter credentials in the installation's `.env`. Name the required variables; never ask for secrets in chat.
3. Follow the [remake workflow](workflow.md#3-remake-when-requested) to establish the model and replacements, run `rea-video plan`, and then prepare, dry-run, generate, and assemble as below.

## Run the plan

`prepare` invokes `rea-video remake-plan` to export jobs and `remake/handoff.json` from part two of the report. There is one job per call in each generation unit, using the final prompts in `remake/prompts.json`. Error checks prevent job export. `run` generates clips; `assemble` splits them back at source cuts, restores the timeline, and checks structure.

Do not distort the plan to fit the executor. A model not yet integrated into capsule-cinema will fail in `remake-run`. In that case, give the user the prompts and `remake/refs/` inputs for generation on that model's own platform.

Generation must use capsule-cinema's Python environment. `remake-run` and `capsule-draft` discover `$CAPSULE_CINEMA_PYTHON` or `<capsule-root>/.venv/bin/python`; override with `--python`. In the example below, `python3.12` must be that configured interpreter and `/abs/out/ref` is the absolute breakdown directory.

```bash
CAPSULE_REPO="$CAPSULE_CINEMA_ROOT"
cd "$CAPSULE_REPO"

# Use a matching recipe if one exists; otherwise use the general sequence below.
python3.12 scripts/remake_reference.py recipes /abs/out/ref

# Prepare jobs and the handoff without generation charges.
python3.12 scripts/remake_reference.py prepare /abs/out/ref

# Show jobs first; --only G2 selects one generation unit.
python3.12 scripts/remake_reference.py run /abs/out/ref/remake/jobs.json --dry-run

# Run only after the user agrees to the billed generation.
python3.12 scripts/remake_reference.py run /abs/out/ref/remake/jobs.json

# Restore the timeline, write compare.mp4, and check structure.
python3.12 scripts/remake_reference.py assemble /abs/out/ref

# Add --write-capsule only when the draft should be saved into capsule-cinema.
rea-video capsule-draft /abs/out/ref/breakdown.json --capsule-root "$CAPSULE_REPO" --capsule-name example
```

Each `jobs.json` entry has an `executor`:

- `capsule_cinema`: call a generation model.
- `local_ffmpeg`: reconstruct a still-image shot locally.
- `keep_original`: retain source footage, such as code-rendered shots, screen recordings, or real material.

`user_assets` lists real material the user needs to provide. Explain that generated replacements are approximations. `capsule-draft` passes the breakdown through capsule-cinema's `tool_factory` without modifying its code; the resulting recipe draft defaults to `review_required`.

