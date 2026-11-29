# Installation and VLM configuration

[English workflow](workflow.md) · [中文](../setup.md)

## Install once

```bash
# Requires ffmpeg and Python 3.10 or later.
pip install "rea-video[ocr] @ git+https://github.com/JuneYaooo/rea-video"

# From a checkout, this installs the CLI and links the skill into agent directories.
bash scripts/install_skill.sh
rea-video --lang en --help
```

Use either the package install or the checkout installer, not both for the same environment.

**Windows:** `install_skill.sh` is a Bash script. If Git Bash is unavailable, install manually:

```powershell
# Alternatively use choco install ffmpeg; open a new terminal after installation.
winget install Gyan.FFmpeg
git clone https://github.com/JuneYaooo/rea-video
Set-Location rea-video
pip install ".[ocr]"
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
New-Item -ItemType Junction -Path "$HOME\.claude\skills\rea-video" -Target "$PWD\skills\rea-video"
```

On Windows, `pip` uses the first Python on `PATH`. A machine with both Python 3.8 and 3.12 may fail with `requires a different Python: 3.8.10 not in '>=3.10'`. List interpreters with `py -0p`, then use `py -3.12 -m pip install ".[ocr]"`. If the installed `rea-video` command is unavailable, run `py -3.12 -m rea_video`.

A directory junction does not require administrator privileges as a symbolic link can. Quoted paths handle spaces or Chinese characters. `rea-video pdf` searches for Chrome or Edge under `Program Files` and `%LOCALAPPDATA%`; set `REA_CHROME` if the browser is elsewhere.

For pip's `externally-managed-environment` error on Homebrew or newer Ubuntu system Python, do not add `--break-system-packages`. Use `pipx install "rea-video[ocr] @ git+https://github.com/JuneYaooo/rea-video"`, or run `install_skill.sh`, which can use pipx or a checkout-local `.venv`.

If no matching `onnxruntime` wheel exists, for example `no wheels with a matching Python ABI tag`, the default interpreter may be newer than the dependency's supported builds. Choose Python 3.10–3.14, such as `pipx install --python python3.12 "rea-video[ocr] @ git+https://github.com/JuneYaooo/rea-video"`, or `PYTHON_BIN=python3.12 bash scripts/install_skill.sh`. The installer already prefers 3.10–3.14. The `[ocr]` dependencies select `rapidocr-onnxruntime` on Python 3.12 and earlier, and `rapidocr` 3 on Python 3.13 and later.

On Python 3.12 and earlier, a manual `[ocr]` install also brings in `opencv-python`, which shares the same `cv2` directory as rea-video's `opencv-python-headless`. Repair that installation once:

```bash
pip uninstall -y opencv-python
pip install --force-reinstall --no-deps "opencv-python-headless>=4.8,<5"
```

The checkout installer performs this repair automatically.

Select English CLI help and messages with `REA_VIDEO_LANG=en`, or save `rea-video prefs lang en`. An explicit `--lang` overrides the environment and saved CLI preference. For reports, select `decompose --lang en`; the UI setting alone does not translate existing report content. Follow the [workflow's language precedence](workflow.md#2-deliver-the-result) when the user makes an explicit choice.

## Optional local speech recognition

Without burned-in captions or a VLM that can hear the video, install local speech recognition to obtain the dialogue:

```bash
pip install "rea-video[ocr,asr] @ git+https://github.com/JuneYaooo/rea-video"
# For an existing installation, install the optional package directly.
pip install sherpa-onnx
```

Once installed, `decompose` recognizes the separated vocal stem with SenseVoice, which supports Chinese, English, Japanese, Korean, and Cantonese. On first use it downloads about 160 MB to `$REA_VIDEO_MODELS`, defaulting to `~/.cache/rea-video/models`. The project's reference run processes a one-minute video in a few seconds; runtime depends on the machine.

Results are in `breakdown.json.speech.lines`, with start/end times. They feed the report's script table and each review shot's `said` field. Use `--no-asr` to skip recognition.

For Bengali dialogue, pass `--asr-lang bn` or save `rea-video prefs asr_lang bn`. SenseVoice does not recognize Bengali and can produce English/Japanese/Korean-like gibberish. The `bn` option selects a Bengali streaming recognizer, downloads about 90 MB separately, sets `speech.language` to `bn`, and produces unpunctuated sentences.

The same optional package provides speaker separation with another model of about 35 MB. Multi-speaker dialogue receives speaker labels and individual tracks; see [audio.md](audio.md).

Machine transcription can mishear homophones and names. Prefer visible captions where available; the report uses VLM dialogue when it has been supplied. Label quoted ASR dialogue "speech recognition, not proofread." Within a long utterance, sentence times are estimated by character count (`timing: estimated`); the whole utterance's boundaries are measured. If recognition is not installed, `speech.reason` is `not_installed` and the rest of the workflow continues.

## Optional VLM configuration

A VLM is a multimodal model that can inspect images or videos, such as Gemini, GPT-4o, Doubao, or Qwen-VL. Without one, the tool still completes reports using pixel statistics, frame rate, OCR, and metadata. Distinguishing live action, AI, and 3D is weaker, and the effects list contains only low-confidence signal candidates. With a VLM, short clips and key frames are reviewed and fused with deterministic results.

Configure one of these routes:

- **Gemini:** set `GEMINI_API_KEY`; choose the model with `REA_GEMINI_MODEL`. The official Gemini interface inspects video with sound. It uploads clips to Google and deletes them after use.
- **Another multimodal model:** set `REA_VLM_BASE_URL`, `REA_VLM_API_KEY`, and `REA_VLM_MODEL`. A comma-separated model list falls back to the next model after a failure. This configuration takes priority when supplied.

Read configuration with `--env-file /path/to/settings.env`. **Do not put credentials in chat, the repository, or reports, and do not open the env file to inspect its contents.**

If no VLM is configured, continue without `--vlm`:

- **You can inspect images:** act as the visual reviewer; no separate VLM recommendation is needed. Follow [review and merge](workflow.md#review-images-and-merge-the-answers): generate tasks, inspect each shot, fill answers, and apply them. State "No VLM was used; an agent reviewed the images."
- **You cannot inspect images:** follow [review.md](review.md#when-you-cannot-inspect-images) and add one sentence suggesting a VLM for better live-action/AI/3D discrimination and sound-effect identification.
- The project's evaluation reports higher accuracy after agent image review than with Gemini alone. Gemini can mistake cartoon-like AI video for a 3D render, or a game interface drawn into the image for a screen recording. These are evaluation-specific observations, not a guarantee on every video. **Review images independently even when a VLM was enabled.**
- An external VLM can still do things a still-image-only agent cannot: watch continuous motion and hear the track. If you can only view stills and cannot listen, leave effects and voice-source conclusions unconfirmed.

Use the `VLM:` summary line or `breakdown.json.analysis.vlm.status` to report actual coverage:

| Status | Meaning |
|---|---|
| `ok` | VLM results were used |
| `partial` | Results exist for some shots |
| `failed` | A VLM was requested, but every call failed, such as with a server 503 |
| `not_configured` | A VLM was requested, but configuration was absent |
| `off` | No VLM was requested |

Treat `failed` and `not_configured` as no VLM result, not as a successful VLM run. For many shots, the line reports that only a/n shots were sent. The default cap is 60 calls; unsent shots use deterministic evidence only. Increase `--max-vlm-shots N` and rerun when full VLM coverage is needed, or review those shots yourself.

