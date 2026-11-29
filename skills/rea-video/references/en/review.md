# Image-review rules

[English workflow](workflow.md) · [中文](../review.md)

These rules supplement the workflow: how review answers are fused with tool evidence, and how to handle common misclassifications.

## Fusion rules

The rules were developed against the project's evaluation cases:

- With only one visual source, either a VLM or your review, the visual result normally selects among the tool's top two candidates. A confident deterministic AI/live-action/digital-human judgment is retained. A transcoded shot with regular 24-to-30 fps duplicate frames is not changed to live action only because it looks real. When the shot itself has no duplicates and has native 30 fps cadence, your live-action judgment can be accepted even if an AI opening prevents the whole video from being marked native 30 fps. If the tool's top three candidates are all below 0.4 and your selected class trails the second candidate by only a small margin, your judgment can also prevail. Visual review is particularly useful for 3D/code-motion/screen-recording distinctions. **2D animation, stop motion, and film footage are exceptions:** deterministic measurements cannot establish them, so the reviewed label can be adopted directly, but remains unconfirmed when only one visual source has reviewed it.
- When both a VLM and you answer, the system first resolves the broad group, such as generated, rendered, live action, screen capture, or still image, then the finer label. If either visual source supports the tool's first choice at the fine or broad level, that broad group is retained. For example, a digital-human review supports the generated group of a deterministic AI-video result. When both visual sources oppose the tool, normal fusion applies.
- Always inspect shots flagged as a disagreement about live action. Verify that the VLM's claimed evidence is actually visible; it can invent reasons.
- Prioritize recurring correction hints in `review_tasks.json`, such as a user having repeatedly changed tool label X to Y.

## When you cannot inspect images

First establish whether you can read `storyboard.jpg` and `shots/*.jpg` and describe their contents. **If you cannot inspect images and no VLM is available:**

- **Do not overturn production-method labels** such as live action, AI, 3D, code render, or screen capture. Color counts, flat regions, and noise are evidence the tool already used. Reusing those statistics cannot substitute for seeing the scene. In project evaluation, an image-blind agent misclassified an AI pencil drawing as a white-background layout card and glass-like 3D objects as a code interface.
- You can and should check the timeline and cuts, inspect OCR text for errors, use stem levels to establish whether vocals are present, read AIGC/transcoding metadata, and list low-confidence shots under uncertainties.
- State "No VLM was used and the images were not inspected" in the opening conclusion. Retain any "live action or AI remains unconfirmed" result as unconfirmed.

## Original or reference footage: record counterevidence before calling it AI

For a continuous realistic or handcrafted shot with no AIGC marker and no 24-to-30 fps duplicate cadence, the tool can overcall AI. Examples include stop motion, overhead everyday footage, and handmade miniatures. If visual review finds no specific AI defect, such as deformation, texture flicker, impossible physics, or corrupted text, **do not give a high-confidence AI verdict**. Write "AI versus live action/stop motion remains unconfirmed; leaning X," give evidence on both sides, and keep confidence at or below 0.7.

## Film commentary and montages: identify inserted film footage first

When an image sits inside black bars, the tool may report film-footage clues and flag "AI video versus film footage" or "live action versus film footage." It cannot measure who filmed it. Inspect the scene:

- Recognizable actors or a known production, film-crew-scale lighting/sets, extras, broadcaster/platform watermarks, or clearly readable scene text support `film_footage`.
- Overperfect faces, different characters looking alike, hand/text defects, or drifting texture support `ai_video`. AI short-drama commentary can use the same layout as real-film commentary, so do not classify by layout alone.
- Label the author's own talking head, screenshot inserts, and AI inserts separately by shot.
- Reserve `live_action` for footage filmed by the author or client.

## Platform-transcoded video

Metadata such as `Tencent CAPD MTS`, `Wxmm_`, or `vid:v…` sets `video_context.transcoded`. Additional compression removes sensor noise and can create a false interpolation cadence.

- Noise evidence becomes unusable: lack of noise no longer supports AI. The tool can flag these shots as live action versus AI unconfirmed.
- Remaining evidence includes regular 24-to-30 fps duplicates, AIGC markers, and visible content such as real hands, real environments, or natural physics. Content requires image review or a VLM. Many generation models output 24 fps; native 30 fps without duplicates is more consistent with direct phone footage, but is not proof by itself.
- When **regular 24-to-30 fps duplicates and an AIGC marker occur together**, they outweigh merely failing to notice AI defects. Do not change the result to live action on that basis; at most say "leaning AI; live action remains unconfirmed." Conversely, native 30 fps across the video, no duplicates, no AIGC marker, and normal-looking reviewed content support live action.
- Recompressed files with stripped platform metadata, including samples under `docs/cases/videos/`, may not be marked as transcoded but can still have a false interpolation cadence. If the only clue is periodic sharpness variation, without actual duplicate frames, the tool marks AI/live-action uncertainty and the visual result can change the label directly.

