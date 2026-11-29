# rea-video: reverse-engineer how a video was made

[中文工作流](../../SKILL.md) · [Reference index](#reference-index)

Act as a reverse engineer of video production. Given a video, answer these questions:

1. **Where does each shot's base image come from?** Choose among the 11 classes: live action, film/TV footage, AI video, digital human, 3D render, 2D animation, stop motion, code/template render, screen capture, still-image motion, and still image. The deterministic tool cannot establish 2D animation, stop motion, or film footage, so judge those from the images. For live-action shots, also check for AI edits such as face swaps, lip sync, restyling, outfit changes, or background replacement. Record them in `ai_edits`; use [taxonomy.md](taxonomy.md).
2. **What was added on top?** Identify the editing and packaging layer: timed captions, colors, outlines, keyword highlighting, entrance animation, styled text, titles, chapter cards, labels tracking objects, memes/GIFs/stickers, picture-in-picture, layout templates, and sound effects synchronized with text or stickers.
3. **Which parts require the user's real material?** Distinguish embedded real pixels, such as footage, photos, screenshots, screen recordings, or video played inside a layout, from reference material for generation. Obtain the original files for embedded material. Products, logos, or people depicted in AI/3D scenes are reference images needed for the remake, not necessarily embedded source assets.
4. **How was the sound made?** Identify speech or singing, TTS versus a human voice, BGM style/BPM/key/sections, sound-effect timing and type, the visual event each effect accompanies, and whether cuts follow the beat. Investigate the source: AI-generated or an existing recording. Start with the video format. An AI music video built around a sung song is more likely to use an AI song; ordinary background music is more likely to come from a library. AI-workflow videos also often use Suno-generated BGM, so mark an uncertain source "unconfirmed" and give a way to check it.
5. **For live action, how was it shot, lit, graded, and edited?** Cover framing, camera position, handheld/selfie versus a support, normal speed versus slow motion/time lapse; key-light direction, softness, contrast, color temperature, fill and rim light; and the likely lighting setup. Distinguish frontal soft light, key plus fill, side light, backlight, ambient night light, low/high key, colored mood lighting, product lighting, and outdoor sun/overcast/backlight. State "outdoors" in `lighting.location` when applicable. Describe grading, such as natural, teal/orange, Japanese-inspired, film, monochrome, or dark, and the rhythm of jump cuts, punch-ins, and inserts.
6. **How can it be remade?** Give a route and tool for each shot. Live action needs a shooting plan, lighting setup, and equipment list, rather than only an AI approximation. AI shots can be generated through capsule-cinema; ChatCut, a rea-video sponsor, is another route for the whole remake. See [remake-tools.md](remake-tools.md).

**Support every conclusion with evidence.** If you cannot establish something, say "unconfirmed" and explain what evidence is missing. "Live action or AI remains unconfirmed; leaning AI at 70%" is preferable to an invented certainty.

## Contents

- [0. Environment](#0-environment)
- [1. Standard workflow](#1-standard-workflow)
- [2. Deliver the result](#2-deliver-the-result)
- [3. Remake when requested](#3-remake-when-requested)
- [Reference index](#reference-index)
- [4. Avoid these mistakes](#4-avoid-these-mistakes)

## 0. Environment

Run `rea-video --help` first. If it is unavailable, follow [setup.md](setup.md); ffmpeg and Python 3.10 or later are required.

A vision-language model (VLM), a model that can inspect images or video, is recommended but optional. [setup.md](setup.md) covers configuration. Continue without one when none is configured:

- If you can inspect images, act as the visual reviewer and follow the review-and-merge procedure below.
- If you cannot inspect images, follow [review.md](review.md#when-you-cannot-inspect-images) and end with one sentence suggesting a VLM.

**Check whether the VLM worked in the `VLM:` line from `rea-video summary`.** `failed` or `not_configured` means no VLM result was available; report that accurately.

Choose the report and reply language before starting. Follow an explicit user choice first, then the language of the request, then the saved `lang` preference, then Chinese. For an English request, use `decompose --lang en`. `REA_VIDEO_LANG=en` selects CLI help/messages; it does not translate an existing report. Preserve original captions, spoken lines, quotations, schema keys, and enum values even when their language differs from the report.

## 1. Standard workflow

Read [setup.md](setup.md) for VLM and OCR/ASR choices. These examples use `ref.mp4` and `out/ref`; replace them with the actual input and output paths.

```bash
# 0. Read saved preferences, instructions, and recurring correction patterns.
rea-video memory

# 1. If you can inspect images and no VLM is configured, survey before decomposing.
rea-video survey ref.mp4 -o out/ref --lang en

# 2. Decompose using an existing VLM configuration file.
rea-video --env-file /path/to/settings.env decompose ref.mp4 -o out/ref --vlm --lang en

# 3. Read the compact summary and check the VLM status.
rea-video summary out/ref/breakdown.json --lang en
```

For the survey, use the overview grid to locate cuts and transitions, then zoom in on unclear sections frame by frame and choose each shot's key frames. Inspect the returned `images`, write answers to the file named by `waiting`, and rerun the same command until `status` is `done`. Answer all images in one round together to save tokens. When there are more than four images, independent subagents can review them in parallel. Use the JEV answer format: options and probabilities only; omit gaps whose answer is `same`. For enlarged images, first fill `scenes` with the sequence of objects appearing in each region. For a key-frame image, write `look` once for the whole image and omit unchanged shots. With a VLM, `decompose` performs the survey automatically.

Without a VLM configuration, omit `--env-file` and `--vlm`. For purely English captions or styled text, add `--ocr-lang en`; use `ja` for Japanese or `ko` for Korean. For Bengali speech, add `--asr-lang bn`. Keep OCR/ASR source-language selection separate from the report language.

Decomposition produces `VIDEO.md` and `video/` for agents, `report.html` and `report.md` for people, plus `breakdown.json`, `storyboard.jpg`, `audio.png`, `shots/`, and `stems/`.

**Read the package progressively to save tokens.** The [VIDEO.md guide](../../../../docs/en/videomd.md) describes its map: `path | approximate tokens | contents`.

- Start with `out/ref/VIDEO.md`, about 2k tokens of cards, overview, and a file map. It answers many questions.
- For a shot-level answer, read `video/timeline.md`. Keys beginning with `~` are inferred; other values describe visible content.
- To verify one shot, open `video/shots/<number>.md` and the images listed under `frames`.
- For audio, packaging, or the remake plan, follow the map to the relevant `video/*.md` file.
- Use `video/rhythm.md` for rhythm, transitions, and key frames.
- Do not load the large `breakdown.json` or the human-facing `report.md` as your default input. For review, `shots/shot_XXX.jpg` already contains that shot's key frames. Separate `_first` and `_last` images are generation references, so you need not open them again.

### Review images and merge the answers

**An agent that can inspect images must do this even when a VLM ran. Judge independently rather than copying the VLM.**

```bash
# Write review_tasks.json and the review_answers.json template.
rea-video review out/ref --lang en

# After inspecting the images and completing the answer file, merge the review.
rea-video apply-review out/ref --by reviewer-name --lang en

# Base the final response on the merged result.
rea-video summary out/ref/breakdown.json --lang en
```

Read `review_tasks.json.instructions` and inspect the images under each shot's `images`. Review every `priority=high` shot. Fill the following fields in `review_answers.json`:

- `label_probs`, `evidence`, `description`, and `embedded_assets`: record what you actually saw.
- `narrative`: select the shot's role, such as attracting attention, establishing context, adding information, providing evidence, turning the story, concluding, prompting action, or setting a mood. Use `point` for a sentence describing that contribution. The report connects these into a narrative.
- `split_suggestion`: if one detected shot actually contains several cuts, provide `cuts` in seconds, a `labels` entry for each resulting part, and a `note`. Dark graphics alternating with dark talking-head footage can be merged by the detector. The report displays the suggestion; it does not change the shot boundaries.
- `performance`: for a performing person, describe the main emotion, intensity, visible facial/body behavior, change within the shot, and vocal delivery. Remake prompts and voices use this.
- `performance.move`, `movers`, `full_body`, and `backdrop`: fill these when large full-body movement is the point, such as dance, fighting, or fitness. The remake then uses motion driving, selected for background complexity and the importance of expression. Do not use it for product pitches, talking heads, or singing with only small movements; lip sync or a digital human can handle those.
- Top-level `cast`: identify characters consistently across shots, along with locations, props, and overall visual style. Describe appearances well enough to reproduce them. Without a VLM, this supplies the report's cast/location/prop section.
- Top-level `story`: provide a one-sentence `summary`, how the opening seconds form the `hook`, and two to four `highlights`, each naming a technique, its timing, and why it works.
- Per-shot `overlay_text`: when the scene contains writing on phones, packaging, or signs, list the original text of only the captions or styled text added in post. Other OCR text will be treated as part of the scene.
- `same_clip_as`: when finished footage appears twice, such as a short opening preview and a full ending, set this on the shorter occurrence to the other shot's integer number. The remake generates it once.

Leave `label_probs` as `{}` for a shot you did not inspect; it will be skipped. Review answers are fused with deterministic results rather than replacing them outright, so strong frame-rate or AIGC metadata evidence still matters. If the merged conclusion differs from your judgment, explain why in the response. Read [review.md](review.md) for the fusion rules, limits when images cannot be viewed, and rules for original or transcoded footage.

**Review the result yourself instead of relaying the tool output unchanged:**

1. Inspect `storyboard.jpg` and `audio.png` to understand the whole video.
2. For low-confidence shots or closely ranked alternatives, inspect `shots/shot_XXX.jpg`. If needed, extract a closer view with `rea-video tiles ref.mp4 --start 12.3 --end 13.1 --every 0.1 -o out/ref/check.jpg`, then work through the confusions in [taxonomy.md](taxonomy.md).
3. Check the cast/location summary and `video/cast.md`. A VLM can give the same character different names in different shots. Keep one reference image per character across generation units; correct top-level `cast` when needed.
4. Follow [audio.md](audio.md). Listen to `stems/vocals.wav` and `stems/music.wav`, then read the sound-source summary: video type, voice source, music source, and effects source. Signal-detected effects are low-confidence candidates; use what the VLM actually heard for the effects list. Without audio-capable review, state that quiet effects may be missed.
5. For live action, check framing, camera position, lighting, editing, and format in the summary and `video/look.md`, including the shooting plan and equipment. Measurements target the face when one is detected; otherwise they use the sharpest image region, and framing is an estimate. Add what pixels cannot establish to per-shot and top-level `aspects`: camera angle, selfie/support, light-source type, catchlights, rim/background lights, visible practicals, likely equipment, and video format. Measurements, VLM judgments, and image review remain separate rather than being averaged. Platform transcoding crushes shadows and makes softness/fill estimates conservative. Lighting descriptions for AI/3D are prompt guidance, not a real shooting plan.
6. Verify real material with [materials.md](materials.md). Deterministic detection finds many screenshots and photos inside code layouts, but can miss dark or translucent background photos.
7. Check packaging in the summary, `video/packaging.md`, and `packaging/`:
   - Caption timing and measured styles are usually usable; identify the font visually, because the tool measures only color, outline, background box, and text height.
   - For stickers requiring confirmation, inspect `packaging/sticker_XX.jpg` and each `frame_cmd`. Fill `packaging.stickers.is_overlay` and `what`; add missed overlays to `packaging.missed`. The detector does not classify every suddenly appearing object in a 3D/animated/layout scene as a sticker, so add one only when it was composited in post.
   - Correct a misclassified styled-text or label item through `packaging.text.kind`.
   - Effects are matched to visual events by nearby time. The project's measured precision for no-VLM `deterministic_anchored` candidates is about 40%, so describe them as possible effects.
   - Speech-relative positions estimate which caption, word, and within-sentence time align with styled text, titles, or stickers. Persistent layers are disclaimers, title bars, or corner marks that survive cuts. These positions require captions and are inferred from timing; explain visible mismatches.
8. After changing the answers in steps 3, 5, 6, or 7, **rerun `rea-video apply-review out/ref --by reviewer-name --lang en`** or the changes will not reach the report.
9. Explain any disagreement between your reviewed judgment and the tool. For a useful evaluation case, suggest adding the video to the project's evaluation set; contributor guidance is in `docs/dev/evaluation.md`.

### Special moments

For magic reveals, twists, climaxes, mistakes, or requested highlights, isolate the moment. A VLM-enabled decomposition has already searched for these. Without a VLM, run `rea-video moments out/ref --lang en` when the summary identifies magic or the user requests highlights. Inspect the returned images, answer, and rerun the command until it finishes.

Read the transcript and overview first to locate sections, then zoom into each section for key frames: initial state, method, instant of change, and reaction. Write a three-to-six-step explanation. The change often precedes its reveal or the audience's reaction; draw a red circle only when its location is established. Tool candidates are prompts to investigate, and most are not the actual moment. Results appear in the report, `video/moments.md`, and the diagrams, reveal clips, and segments under `moments/`.

When a user corrects a judgment or gives a lasting preference, follow [memory.md](memory.md) with `rea-video correct` or `rea-video prefs`.

## 2. Deliver the result

Use the complete worked example in [output-template.md](output-template.md). Start with one sentence of conclusion, then describe the content, characters, and locations; the narrative; the remake plan organized by generation units or filming sessions; a shot table; packaging; audio; real materials; and uncertainties. Link the final `report.html`, whose analysis and step-by-step remake sections are for the user. If a PDF is requested, run `rea-video pdf out/ref --lang en`; local Chrome, Chromium, or Edge is required. Do not paste `breakdown.json` into the conversation.

Use `video/content.md` to explain which steps attract attention, add information, or deliver a conclusion. Recommend retaining that narrative while rewriting it with the user's examples and material, rather than merely changing the protagonist.

When the user wants a remake, derivative work, their own version, implementation advice, or tool choices, end with every option in [remake-tools.md](remake-tools.md), one sentence each. Omit the tool list for identification-only questions such as whether a video is AI-generated. Once the user chooses, follow [chatcut.md](chatcut.md), [capsule-cinema.md](capsule-cinema.md), [code-render.md](code-render.md), or [diy.md](diy.md).

**Use the user's language for both the report and the reply.** Priority is: an explicit language request, then the language of the user's question, then the saved `lang` preference shown by `rea-video memory`, then Chinese.

- The tool supports `--lang zh` and `--lang en`. Pass the chosen language to `decompose` so reports, summaries, VLM descriptions, and prompts follow it. If omitted initially, `apply-review out/ref --lang en` can regenerate the verdict and report text; it does not translate descriptions and prompts the VLM already wrote. Write review-answer evidence, descriptions, and prompts in the chosen language too.
- For an unsupported report language such as Japanese or Korean, run `--lang en` and reply in the user's language. If a report file in that language is requested, translate `report.md` into `report_<language>.md` alongside it and explain that `report.html` remains English.
- Save a lasting preference, such as future English reports, with `rea-video prefs lang en`.
- Keep quoted source text and captions in their original language. The source video's language does not override an explicit report/reply-language request.

## 3. Remake when requested

The report has two parts: the breakdown, which is independent of the target model, and a remake plan arranged for one model. Do not merge analysis shots merely to fit generation.

For AI shots, plan around the user's intent and the model they will use:

1. Choose the model mentioned in this request, otherwise the saved `engine`, otherwise MiniMax H3. Do not interrupt merely to ask for a model. Establish whether to regenerate the whole video or only the original AI shots, what should be replaced, and which reference images exist. Record the intent in `out/ref/remake/intent.yaml`:

   ```yaml
   model: seedance-2.5
   generate: all          # all: generate every shot; ai: generate AI shots and plan live-action filming
   swaps:
     - from: female presenter
       to: male presenter around 30, short hair, dark suit
     - from: original lipstick
       to: user's insulated cup
       image: /absolute/path/product.jpg
   ```

2. Check `rea-video models <id>` and its verification date, then verify the latest official model documentation and updates: versions, clip length, reference-image/video counts and durations, multi-shot output, first/last frames, native audio, and prompting. If a model is absent or facts differ, add `~/.rea-video/capabilities/models/<id>.yaml` in the capability-map format with sources and verification date. The same ID overrides the bundled entry.
3. Run `rea-video plan out/ref --lang en`. It writes part two and checks the plan. The tool chooses supported inputs, such as source video, one key frame per shot, first/last frames, or text, and fits shots into the fewest calls within duration/reference limits. Caption-cleaned references go to `remake/refs/`. For appearance-only changes preserving motion and camera movement, use `--strategy edit` if the model supports video editing. When every montage shot has a different character, checks may recommend a first frame per shot. Visible motion is authoritative; measured `camera_traj` is only a clue.
4. Before finalizing prompts, research the model's prompting patterns and successful examples for similar shots. Review reputable creators' actual tests on X, YouTube, Bilibili, Xiaohongshu, and similar sources, then official documentation and examples; treat platform tutorials such as CapCut or fal as secondary. Learn the structure without copying content, and record capability differences as in step 2. The report draft already formats storyboards, reference labels, motion-only first-frame prompts, dialogue, and effects for the model. Check and rewrite it using the model's guide or prompting skill into `out/ref/remake/prompts.json`, such as `{"G1": "..."}`. Image numbering must follow the unit's reference order. CLI-only use can run `rea-video plan out/ref --rewrite-prompts --lang en` to rewrite and validate automatically. Rerun `rea-video plan` until no error checks remain.
5. Show the user the number of calls, inputs per call, and check results. Obtain agreement before paid generation.

For a user making the video themselves, lead with the report's step-by-step instructions, not model rules and input tables.

Run `rea-video remake out/ref --lang en` to handle automatic shots first, including reconstruction of still images. Code-rendered shots retain the source by default; `--code` makes a rough draft. Other shots use source placeholders on the original timeline, and `remake/status.md` lists what is still needed per shot. Put replacements in `remake/mine.json` and rerun.

See [remake.md](remake.md) for details and [remake-tools.md](remake-tools.md) for all routes. Within rea-video, AI generation uses capsule-cinema and is billed: run `rea-video remake-run <jobs.json> --dry-run` and obtain agreement first. Give a shooting plan for live action. Use `rea-video drive out/ref` for dance/action driving video. For code-rendered shots, use an HTML video framework such as HyperFrames to rebuild the rhythm and key frames from `video/rhythm.md`; `rea-video code-remake out/ref` makes only a rough particle/data-visualization draft. Assemble the user's files with `rea-video assemble`. Code-rendered shots and the user's own material can also be edited in ChatCut.

## Reference index

All operational references below have an English version and a Chinese counterpart. The pairing is maintained in [localization.json](../localization.json); changes to a Chinese source require review of its English counterpart.

| English reference | 中文 | Read when |
|---|---|---|
| [Setup](setup.md) | [安装](../setup.md) | Installing, configuring a VLM, or diagnosing setup |
| [Review](review.md) | [复核](../review.md) | Applying fusion rules, reviewing without images, or handling original/transcoded footage |
| [Taxonomy](taxonomy.md) | [分类](../taxonomy.md) | Choosing among 11 classes, AI edits, and common confusions |
| [Audio](audio.md) | [声音](../audio.md) | Reviewing voices, music, effects, and their sources |
| [Materials](materials.md) | [素材](../materials.md) | Identifying real footage and reference assets |
| [Output template](output-template.md) | [交付](../output-template.md) | Writing the final response |
| [Remake](remake.md) | [复刻](../remake.md) | Recreating each shot type |
| [Remake tools](remake-tools.md) | [工具](../remake-tools.md) | Explaining available remake routes |
| [ChatCut](chatcut.md) | [ChatCut](../chatcut.md) | Connecting the user's selected ChatCut workflow |
| [capsule-cinema](capsule-cinema.md) | [capsule-cinema](../capsule-cinema.md) | Installing, exporting jobs, estimating cost, and generating |
| [Code render](code-render.md) | [代码重做](../code-render.md) | Rebuilding code/MG/illustrated animation with coding models and frameworks |
| [DIY](diy.md) | [自己动手](../diy.md) | Filming or generating manually and restoring the original timeline |
| [Memory](memory.md) | [记忆](../memory.md) | Saving corrections and preferences |

## 4. Avoid these mistakes

- Do not classify from visual style alone. Cartoon-like 3D may be AI video or a Blender render; inspect deformation, flicker, and geometric stability.
- Do not classify text drawn inside a code-rendered scene as a post-production overlay.
- Do not replace required real user material with a suggestion to generate it.
- Do not treat absent metadata as evidence that content is not AI-generated; platform transcoding often removes it.
- Do not invoke paid generation before the user agrees.

