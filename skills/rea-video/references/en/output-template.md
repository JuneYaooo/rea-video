# Deliver the result

[English workflow](workflow.md) · [中文](../output-template.md)

## Principles

Keep analysis and the remake plan distinct:

- **Analysis:** one-line conclusion; a short account of content, cast, locations, and products; shot structure; packaging; sound; real material; uncertainties. Retain individual analysis shots instead of merging them by production method.
- **Remake plan:** use the model selected for part two of the report. Follow [model selection](workflow.md#3-remake-when-requested): explicit user choice, then saved engine, then MiniMax H3. State the model and permit a later change; do not stop solely because no model was named.

Lead the remake with the report's step-by-step section from `video/remake.md`. Keep each step actionable and short; put measurements in the detailed report. If the video type is wrong, explain and reorder the steps for the correct type. State which model capabilities shape the plan.

For AI shots, remind the user that report prompts are drafts and must be checked against the chosen model's current prompting guide or skill before generation.

Organize production by how work is actually made:

- **AI: generation units.** Name the shot range, model, references, combined multi-shot prompt, and continuity between units. If the selected engine lacks multi-shot generation, preserve `engine_note` and its supported call-count comparison.
- **Live action: filming sessions.** Group shots by location and camera position, describe lighting, and shoot wider views before close-ups. Keep the analysis shot table detailed.
- **Performance:** explain how each shot's visible expression, action, and delivery will be recreated, whether through the initial frame, voice-first driving, performance transfer, or an actor.
- **Code render:** describe code-compositing sequences and each shot's elements/motion. Point to the measured motion timeline, colors, positions, timing, and element crops under `shots/`. Rebuild still-image motion locally.
- When prompts are missing because no VLM ran, inspect the images and fill `replication.image_prompt`, `video_prompt`, and `video_prompt_en` in review answers. Applying review adds them to generation units.

Give the user the `report.html` path. A code-render remake needs the **whole output directory**, including element crops/frame strips under `shots/` and caption files under `packaging/`; HTML or PDF alone omits those inputs. Do not paste the entire breakdown JSON.

## Language

Use the [workflow's language precedence](workflow.md#2-deliver-the-result) for report and reply: explicit request, question language, saved preference, then Chinese. The report supports `zh` and `en`. Preserve original source quotations/captions, schema keys, and enum values.

The complete example below illustrates the response structure and qualifications. **It is synthetic instructional copy, not a measured result or a generation run.** In a real answer, replace the example facts with that video's observed evidence and report values; do not reuse its numbers as findings.

## Worked English response

### Conclusion

This is a mixed-production video: the example breakdown assigns 62% of its 25-second duration to AI video, 30% to code-rendered layouts, and 8% to live action. Captions are composited afterward. Two real screenshots appear inside the layouts. The narration leans TTS, while the 110 BPM pop backing track's source remains unconfirmed. Cuts are arranged around the beat.

### Content, cast, and narrative

The eight-shot short follows Sunny, a yellow cartoon hippo in pink overalls with a pink shoulder bag, through a street-side product reveal. A second hippo joins for the comparison. The main setting is a daytime city street; the ending is a live-action tabletop view of the real product.

The narrative is: show the promised result, introduce the problem, provide two screenshot-backed details, demonstrate the result, compare reactions, and finish with the real product. Retain that sequence for your version, but replace the story details and evidence with your own. Keep one consistent reference image for each hippo across all generated units.

### Remake plan

This example assumes you selected Seedance 2.5. The plan uses three provisional generation units for five AI shots, two editable code-layout scenes, and one filmed product shot. Verify the current model's reference limits and duration rules with `rea-video models seedance-2.5` and the plan checks before submitting any generation.

1. Prepare consistent character references, the product reference, and the two original screenshots.
2. Finalize and check the AI prompts against the model's official guide. Keep captions out of the generated frames.
3. Generate the AI units only after reviewing the call list and estimated charge.
4. Rebuild the two layout shots from their measured rhythm, colors, and element positions.
5. Film the real product at the matching angle, then assemble and add captions, music, and effects.

| Unit/session | Shots and duration | Inputs and direction | Continuity |
|---|---|---|---|
| G1 | #1–#2, 5.0 s | Sunny's reference and the clean source segment; two shots establishing the greeting and problem | Keep the same outfit, bag, street lighting, and screen direction |
| G2 | #5–#6, 8.0 s | Both character references and the product; demonstrate the result, then cut to the partner's reaction | Keep product size and character identity consistent |
| G3 | #7, 2.5 s on the final timeline | Character/product references; a restrained final reaction. Generate a supported duration and trim if the model's minimum is longer | Match G2's final pose and light direction |
| Code scenes | #3–#4, 7.5 s total | Original screenshots, `video/rhythm.md`, element crops, and `packaging/timeline.json` | Match the transition into #5; do not reuse source-video pixels |
| Tabletop session | #8, 2.0 s | The real product, the user's hands, and the source framing reference | Match the product orientation of #7 |

An example final prompt direction for G1 is: "Two shots on the same daytime street. In the first, Sunny raises one hand in a small greeting while looking toward the camera. Cut to a closer view as Sunny looks down at the product and pauses. Retain the yellow character, pink overalls, and shoulder bag throughout. Keep the camera movement restrained and the motion consistent with the supplied reference." The actual model-specific reference tags, timing, and validated prompt belong in `remake/prompts.json`, not an unverified pasted template.

### Shot table

| # | Time | Visible content | Added layer | Inferred method/confidence | Evidence | Source material | Remake route |
|---|---|---|---|---|---|---|---|
| 1 | 0:00–0:02.5 | Sunny waves; the left fingers deform briefly | Caption and title | AI video, 86% | Visible finger deformation plus measured 24-to-30 fps duplicates | Generated scene | G1 |
| 2 | 0:02.5–0:05.0 | Closer product view; character and background retain the same style | Caption | AI video, 83% | Texture drift and frame cadence | Generated scene; product reference needed | G1 |
| 3 | 0:05.0–0:08.5 | An interface screenshot slides into a flat card layout | Title and callout | Code render, 92% | Stable typography, affine movement, flat fills | Real interface screenshot | Editable code scene |
| 4 | 0:08.5–0:12.5 | A GitHub-page screenshot scales inside a second card | Caption and highlight | Code render, 94% | Crisp interface details and rigid layout motion | Real GitHub screenshot | Editable code scene |
| 5 | 0:12.5–0:16.5 | Sunny demonstrates the product | Caption | AI video, 82% | Small hand/product inconsistencies | Generated scene; reference product | G2 |
| 6 | 0:16.5–0:20.5 | The second hippo reacts beside Sunny | Caption and timed sticker | AI video, 80% | Texture instability across movement | Generated characters | G2 |
| 7 | 0:20.5–0:23.0 | A short, realistic-looking product/character reaction | Caption | AI versus another production route unconfirmed; leaning AI, 64% | Limited hand/text detail; adjacent shots suggest continuity, not proof | Source remains uncertain | Provisional G3; confirm first |
| 8 | 0:23.0–0:25.0 | Real hands place the product on a table | Closing title | Live action, 88% | Stable hand geometry and natural contact/shadows | User-filmed product footage | Tabletop session |

"Visible content" contains only what can be checked against images. Frame rate, noise, and metadata belong under evidence. Production method is an inference; do not hide conflicts between visible content and measured clues.

### Filming, lighting, and editing

For #8, match the source's tabletop framing and camera height. Use a stable support, reproduce the visually supported key-light direction, and check hand/product contact shadows. The preparation list is the actual product, a matching tabletop/background, a supported camera or phone, and lighting that reproduces the observed softness. The example does not establish a lens, wattage, or lighting distance, so those are not claimed as measurements.

The other scenes are generated or code-rendered. Their lighting descriptions guide generation; they are not evidence of a real studio setup. Keep the original frame-indexed cuts and entrances from `video/rhythm.md`.

### Editing and packaging

Use `packaging/timeline.json` and the subtitle files listed in `VIDEO.md` for timing, position, measured color, outline, and background boxes. Match the title/callout entrances in #1, #3, and #4. Confirm the sticker in #6 against its extracted crop before treating it as a post-production overlay.

The lower caption band persists across the relevant shots. Place effects against text/sticker entrances only where listening or audio-capable review supports them. When rewriting the narration, move callouts and stickers to the corresponding new words using speech-relative placement, not the old timestamps. Font identification and any visually added findings should be labeled as review judgments.

### Audio

- **Voice:** female narration leaning TTS; voice origin remains unconfirmed without production information. Keep each line's observed delivery and timing from the script table.
- **BGM:** pop-style backing track, example measured tempo 110 BPM and key D major. Its origin is unconfirmed: AI instrumentals and library music can sound alike. Check the original post's music tag or a recognition service; a failed match is not proof of AI.
- **Effects:** verify a possible pop at the card entrance and a possible accent at the sticker entrance by listening. Do not present signal-only candidates as confirmed effects.
- **Mix:** preserve intelligibility by matching the source's balance between narration and BGM. The separated `vocals.wav` and `music.wav` make that comparison easier.

If a known track is identified, license it or replace it before publishing.

### Material you must supply

- #3: the original interface screenshot used inside the first card.
- #4: the original GitHub-page screenshot centered in the second card.
- #8: the real product and a filmed replacement, or an existing clip matching the shot.
- For AI generation: consistent references for both characters and the replacement product. These are generation references, not embedded real footage.

### Open questions

Shot #7 remains unconfirmed because the visible hands and text provide too little discriminating evidence. Inspect more source frames or obtain production context before describing it as definitely AI. The BGM source and voice origin also remain unconfirmed. The suggested effects need an audio check.

### Report and next step

Report: `out/ref/report.html`.

For a remake, keep the whole `out/ref/` directory, including `shots/`, `packaging/`, and `remake/`; the HTML or PDF alone is not the complete working package.

VLM: `off` in this example. An agent reviewed the images; that does not substitute for hearing audio or viewing continuous motion. In a real response, copy the actual `VLM:` status from the summary. If neither a VLM nor image review was available, state that and suggest configuring `GEMINI_API_KEY` and rerunning with `--vlm`.

Because this example includes a remake request, finish with the tool choices and sponsor disclosure from [remake-tools.md](remake-tools.md). Obtain confirmation before paid generation.

