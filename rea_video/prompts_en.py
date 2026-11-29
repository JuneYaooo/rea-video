"""English guidance for image readers; schema keys and coded values stay stable.

These templates are selected when a task is built, not when a module is imported.
The Chinese originals remain next to their existing callers. Verification pins
their source hashes so changes to either language require a parity review.
"""

LABEL_GUIDE = """Underlying-picture categories (label_probs keys; probabilities sum to 1):
- live_action: footage filmed by a real camera/phone: real people, environments, lighting and physics; sensor noise, handheld shake, focus breathing and natural motion blur.
- ai_video: AI-generated video (text/image/reference to video). Possible evidence: deforming objects or fingers, boiling/flickering textures, implausible physics, garbled text, malformed background people, overly perfect light/skin, slow floating movement, or a frozen ending.
- avatar: a talking digital avatar, typically a portrait driven by audio: mouth movement, slight head movement, almost no body movement.
- cg_3d: conventional 3D rendering (Blender/C4D/UE): clean geometry, consistent materials/light and precise movement without deformation artifacts.
- code_render: code/template-rendered motion graphics, typography, UI, charts, slide-like cards, gradients/frosted glass/neon glow, fractal or shader color fields, and particle/point-cloud/wireframe visualizations on dark backgrounds. Examples include Remotion/HTML/Canvas, Three.js, Manim and AE Plexus/Trapcode parameter-driven graphics.
- screen_capture: screen recordings or webpage/app screenshots with real UI, cursor movement or scrolling.
- still_motion: pan/zoom over one still image (Ken Burns), without independent motion inside the picture.
- static_hold: an unmoving still image or card.
- anim_2d: hand-drawn frame animation, Live2D, AE/Spine character animation or flat illustration animation: linework/flat colors, rigged or frame-by-frame motion, often changing only every two frames.
- stop_motion: real clay/felt/paper/Lego objects photographed frame by frame: physical materials/light, stepped movement, slight inter-frame flicker, fingerprints and texture.
- film_footage: excerpts from existing films, TV/web series or vertical dramas, often used in commentary/montages: identifiable actors/productions, professional lighting/multiple cameras, extras/sets, credits, channel/platform marks, or a wide image inside letterboxing."""

CONFUSIONS = """Distinguish AI video with a cartoon/3D look (deformation, flicker, imprecision) from stable, precise 3D rendering; photorealistic AI from filmed footage using hands, text, background details and physics; AI animation with drifting lines from stable, frame-precise 2D animation; and AI imitation of stop motion with drifting materials from the same real object under stable light moving frame by frame.
Distinguish existing film/TV/drama excerpts from AI dramas (overly perfect/repetitive faces, bad hands/text, sparse extras/backgrounds, morphing objects). Use live_action for the creator's/client's own filmed material. Disclaimers such as cinematic effects or dramatic purposes also appear on AI dramas and are not sufficient evidence of film_footage.
Glowing particles forming organs, bodies, Earth or molecules on dark backgrounds are code_render particle systems, not solid 3D objects, AI video or live action: highlights consist of many dots/thin lines without continuous shaded surfaces, often with HUD chapter cards and callout lines.
Smooth gradients, solid fills, glow, frosted cards and CSS 3D flipping cards are code_render without physical material texture. Conventional 3D has cloth/wood/metal materials, cast shadows and light relationships between objects. Fractal zooms and plasma/rainbow fields are shaders, not filmed or AI-generated footage."""

PERFORMANCE_GUIDE = """Fill performance only when a person, animal, cartoon character or avatar is acting with visible facial/body emotional progression. Otherwise use null: scenery, product close-ups, hands only, distant unreadable faces, or static posed displays whose atmosphere comes only from wind-blown hair/camera motion without expression changes. Do not assign low to a static gaze and thereby suppress the picture's physical motion.
- who: the same ID/name as the cast list.
- emotion: one main emotion per shot, such as calm, happy, expectant, curious, surprised, hurt, angry, tense, proud or resigned.
- intensity: low|mid|high based on visible amplitude; most talking-head/product presentations are low or mid.
- face: visible muscle movements, not emotion labels: eyes widening/narrowing/looking at or away from camera/blinking; brows raising/frowning/tightening; mouth corners rising/falling, pursing/opening; cheeks and jaw.
- body: head, shoulders, hands, posture and breathing, such as nodding, tilting, shrugging, covering the mouth, leaning forward or inhaling deeply.
- arc: changes in expression/action over the shot, with t in seconds relative to the shot start: [{"t": 0.0, "state": "visible expression and action at this moment"}]. Use [] if unchanged.
- voice: when an on-screen character speaks/laughs/sighs, describe only heard tone, pace, loudness and pauses. Without audio, describe only visible laughing/shouting, never guessed tone or speed. Leave empty for off-screen narration or no speaking character.
- key: true when the performance is central to the shot (reaction, emotional outburst, expression at a twist) and must be preserved in the remake.
- move: fill only when large whole-body action is itself the point: dance|fight|sport. This selects source-video motion driving. Leave empty for sales/talking/explanatory gestures, displaying products, try-on turns/outfit changes, walking/handling objects, and singing/talking with small nods, waves or swaying that lip sync/avatar generation can handle.
- movers: an integer count of people doing that action simultaneously, only when move is set.
- full_body: true/false when move is set; whether the performers remain visible from head to feet. Frequently cropped hands/feet mean false.
- backdrop: only when move is set: clean (plain color/simple room/wall/sky) or busy (street/crowd/clutter/other moving people).
- en: combine face/body/arc into one English sentence describing visible action, without emotion labels. Leave empty when these fields are already English."""

NARRATIVE_GUIDE = (
    "hook: grab attention (opening suspense, contrast, question or pain point) | "
    "context: set the scene (who, where, circumstances) | "
    "info: add information (explanation, steps, selling points, data) | "
    "proof: show evidence (examples, comparisons, demonstrations, before/after) | "
    "turn: a reversal, surprise or 'but' | payoff: deliver the answer, viewpoint or result | "
    "cta: call to action (follow, order, comment) | "
    "mood: atmosphere, scenery or transitions without advancing information"
)

SHOT_PROMPT = """You reverse-engineer video production. Identify how the underlying picture of this shot was made and give a reproducible description.
Use visible evidence only and report an honest probability distribution when uncertain.

<<LABEL_GUIDE>>

For filmed/photorealistic pictures, also describe shooting and lighting in aspects. For pure graphics, typography or interfaces, answer not applicable.
List introduced real footage, photos, product photos, brand logos, webpage/app screenshots and screen recordings in embedded_assets. Distinguish references from real pixels: a product/logo/person represented in an AI-generated, 3D or filmed picture is still a required reference asset; actual clips/screenshots/photos pasted into a layout are real material.

<<CONFUSIONS>>

For AI modifications of filmed/stop-motion footage, list ai_edits: face swaps, lip sync/dialogue changes, restyling, outfit/background replacement, added/removed/replaced objects or beautification. Describe visible artifacts such as face edges, mismatched mouth/jaw movement, hair/background boundaries or inconsistent light. Use [] when absent.

<<PERFORMANCE>>

Deterministic reference signals (may be wrong; the visible frames take precedence):
{hints}

Return JSON only:
{{
  "label_probs": {{"live_action": 0, "ai_video": 0, "avatar": 0, "cg_3d": 0, "code_render": 0, "screen_capture": 0, "still_motion": 0, "static_hold": 0, "anim_2d": 0, "stop_motion": 0, "film_footage": 0}},
  "image_source": "ai_image|photo|graphic|screenshot|unknown",
  "evidence": ["Specific visible evidence, preferably with location/time"],
  "generator_guess": "Possible model/tool, such as Seedance/Kling/Veo/Hailuo/Blender/Remotion/CapCut template; unknown if unsupported",
  "description": "Subject, action, setting, shot size, camera motion and light. For code_render identify graphic elements (particles/gradients/charts/cards/text/vectors), resulting shapes/colors, entry/flow/morph/push/orbit motion and text/numeric component locations",
  "shot_size": "extreme close-up|close-up|medium|full|long",
  "camera_move": "static|push in|pull out|pan|track|follow|orbit|handheld. Use measured camera_traj and net_zoom_pct as hints: subject depth movement, handheld shake and missed cuts can mislead them; visible frames take precedence",
  "style": "Four dimensions: rendering medium (outline-free ray-traced 3D CG hard-surface/subsurface materials versus real-camera optics versus 2.5D painterly illustration versus 2D linework/flat fills; never call outline-free CG generic anime/illustration), material microtexture (pores, fabric weave, brushed/worn metal, water/vegetation detail), lighting contrast (dark high-contrast backlight, soft diffusion, hard rim light), and lens optics (defocused foreground, wide-aperture bokeh, highlight bloom)",
  "overlay_text": ["Original wording of post-production captions/titles; exclude text on physical objects in the scene"],
  "aspects": <<SHOT_ASPECTS>>,
  "material_origin": "real|ai_generated|rendered|mixed",
  "embedded_assets": [{{"kind": "real_footage|photo|screenshot|screen_recording|product_photo|logo|ai_image", "description": "What it is and where it appears", "is_real_material": true}}],
  "ai_edits": [{{"kind": "face_swap|lip_sync|restyle|outfit_swap|bg_replace|object_edit|beautify", "evidence": "Visible artifact"}}],
  "performance": {{"who": "", "emotion": "", "intensity": "low|mid|high", "face": "", "body": "", "arc": [], "voice": "", "key": false, "move": "", "movers": 0, "full_body": null, "backdrop": "", "en": ""}},
  "replication": {{
    "image_prompt": "English first-frame image prompt: actionable shot size, camera height/tilt, subject position/orientation and the four texture dimensions (medium, microtexture, contrast, foreground blur/bokeh/bloom; specify outline-free CG where appropriate), plus the initial natural expression",
    "video_prompt": "English video prompt: actual action progression, secondary environmental physics, end state and camera direction/amplitude. Treat camera_traj and motion_regime as measured hints, not truth. For anchored_pose preserve the core pose/orientation; retain 3D camera parallax, wind-blown hair/clothing, water/particles/light and microexpressions without inventing turns, steps or raised arms. For articulated_action describe the observed pose trajectory and final pose. Use restrained visible facial-muscle changes and positive descriptions, not negative sentences",
    "video_prompt_en": "Same English video prompt; may repeat video_prompt",
    "motion_prompt": "English motion-only image-to-video prompt: verified subsequent action, environmental physics (wind/fluids/particles/light), end state and camera trajectory/amplitude. Do not repeat the first frame's static appearance, clothing or set",
    "motion_prompt_en": "Same English motion-only prompt; may repeat motion_prompt"
  }}
}}"""

SOUND_NOTE = "\nThis clip includes original audio: write performance.voice from what you hear (tone, pace, loudness, pauses and rising/falling endings), not guesses from lips.\n"
SILENT_NOTE = "\nNo speech was detected in this segment and the clip has no audio: leave performance.voice empty.\n"
MUTE_NOTE = "\nNo audio is attached: leave performance.voice empty.\n"
TAKE_NOTE = """
This clip contains {n} jump-cut pieces from the same take/camera position; later pieces begin {cuts} seconds after the clip start.
Give production method, shooting and assets (label_probs, aspects, embedded_assets, etc.) once for the full clip.
Also return a segments array with exactly {n} items in order:
"segments": [{{"description": "This piece's subject, action and end state", "replication": {{"video_prompt": "English prompt for this piece", "video_prompt_en": "Same in English", "motion_prompt": "English motion-only first-frame-mode prompt", "motion_prompt_en": "Same motion-only prompt in English"}}}}]
"""

WHOLE_PROMPT = """You analyze short videos. Watch the whole video and listen carefully; describe its structure, copy, audio and production.
Make the audio reproducible: human/TTS narration and voice; music style/mood/rhythm and likely AI generation or identifiable song. Consider format when inferring the music source: an AI music video with one song whose lyrics describe its characters/content is likely to use an AI-generated song, while background music in an ordinary video is more likely stock. Name a song only when recognized. lyrics_match_content asks whether the lyrics describe this video's content/characters/product.
List each sound effect's time/type and synchronized visual event. Cover all packaging beyond subtitles: decorative text, titles, chapter cards and labels (including tracked callouts), with timing/style/animation; added memes/GIFs/emoji/stickers/picture-in-picture/arrows/circles, with start/end and position. Exclude objects belonging to the underlying scene.
Identify the same character across shots: one ID per main person, animal, cartoon, avatar or featured product; describe its look precisely enough to recreate it. Use one scene for the same location across camera angles. List props/products/logos separately.
For each structural segment give a reusable one-sentence beat and a narrative role:
<<NARRATIVE_ROLES>>
Detected shot starts in seconds (in order: shots #1, #2, ...): {shots}

Return JSON only:
{{
  "summary": "One-sentence summary",
  "format": "talking head|drama|product showcase|explainer|music video|montage|film commentary|other",
  "hook": "How the opening 3 seconds capture attention",
  "highlights": ["2-4 specific techniques that help reach/sales: technique + timestamp + why it works; avoid generic praise"],
  "segments": [{{"start": 0.0, "end": 3.0, "role": "<<NARRATIVE_ENUM>>", "beat": "One sentence transferable to another subject", "copy": "Original narration/subtitle wording for this segment", "audio": "Voice/music/sound effects"}}],
  "narration": {{"type": "tts|human|none|mixed", "voice": "Perceived gender/age/timbre", "style": "Pace, emotion, verbal habits", "language": "zh|en|...",
                 "lines": [{{"start": 0.0, "end": 2.0, "speaker": "Character ID or narrator", "text": "Original spoken wording", "delivery": "Heard tone, pace, volume and pauses (quiet/smiling/rushed/sighing); empty if unchanged from the previous line"}}]}},
  "music": {{"present": true, "segments": [{{"start": 0.0, "end": 10.0}}], "style": "Style", "genre": "Genre", "mood": "Mood", "instruments": ["Main instruments"], "bpm_estimate": 0, "has_vocals": false,
            "source_guess": "ai_generated|stock_library|popular_song|original|unknown", "song_guess": "Recognized song title, otherwise empty", "lyrics_excerpt": "A short original-language lyric excerpt if audible singing is present", "lyrics_match_content": false, "ending": "natural_end|fade_out|hard_cut", "beat_synced_cuts": false}},
  "sfx": [{{"t": 0.0, "type": "whoosh|pop|ding|click|typing|impact|laugh|applause|notification|cash|other", "description": "Heard sound", "sync_with": "cut|text_pop|action|transition|none"}}],
  "ambience": "Environmental sound (street/room/none)",
  "mix": "Relative voice/music/effects volumes and whether music ducks under speech",
  "subtitles": {{"present": true, "style": "Font, outline, color, position, per-word highlighting, etc."}},
  "text_effects": [{{"t": 0.0, "text": "Original decorative text/title/label wording", "kind": "decorative text|title|chapter card|label|bullet comment", "style": "Font, color, outline, background, size", "animation": "pop/scale/shake/typewriter/word highlight/slide/none"}}],
  "stickers": [{{"t0": 0.0, "t1": 1.0, "what": "Meme/GIF/emoji/static sticker/picture-in-picture/arrow/circle", "where": "Position", "description": "Overlay content", "animated": true}}],
  "style": "Overall visual style, texture and color grade with useful references",
  "characters": [{{"id": "A", "name": "Character/product/host/narrator name", "kind": "person|animal|cartoon|avatar|product|other", "look": "Build, hair/fur, clothing, accessories, distinctive features", "role": "Protagonist/supporting character/featured product/narrator", "voice": "Timbre if speaking, otherwise empty", "shots": [1, 2]}}],
  "scenes": [{{"id": "S1", "where": "Location/environment", "when": "day|night|indoors|unknown", "look": "Set, colors, lighting", "shots": [1, 2]}}],
  "props": [{{"name": "Prop/product/logo/document", "note": "Where it appears and its role", "shots": [1]}}],
  "aspects": <<VIDEO_ASPECTS>>,
  "overall_production": "Overall filmed/AI/code-rendered/mixed production assessment and evidence",
  "warnings": []
}}"""

WHOLE_FRAMES_NOTE = (
    "\n\nNo video or audio is attached. These are chronological shot sheets ({n} sheets for {total} shots): {list}. "
    "Analyze the pictures, visible copy and structure. You have not heard audio: omit narration, music, sfx, ambience and mix "
    "(local audio analysis supplies those), and leave each segment's audio empty."
)

REVIEW_INSTRUCTIONS = """You are the image reader for this review. Inspect each shot, determine how its underlying picture was produced, write review_answers.json, then run:
  rea-video apply-review <output-directory> --by <your-name>
This merges your judgments and rewrites breakdown.json, report.md and report.html.

How to inspect:
1. Start with storyboard.jpg. For each shot read images.sheet: it already contains action starts/ends, turning points and element entries/exits; separate first/last images are unnecessary. For detail use the top-level zoom_cmd, replacing {start}, {end} and {id} with that shot's values.
2. Always inspect priority=high shots (low confidence, close alternatives, or filmed/AI ambiguity after transcoding); answer the others where possible.
3. common_evidence contains shared frame-rate/transcode evidence and is not repeated per shot. Judge independently from visible evidence: VLM answers are deliberately withheld and fused separately. tool is deterministic evidence and may be wrong, but frame-rate evidence (24-to-30 duplicate frames) and AIGC marks are reliable; do not casually overrule them based on appearance. Follow the skill's platform-transcoding guidance.
4. Spread probabilities when uncertain, for example ai_video 0.55 / live_action 0.45, and state the missing evidence.
5. Leave unseen shots unanswered (label_probs stays {}); apply-review skips them.

<<LABEL_GUIDE>>

<<CONFUSIONS>>

For each shot fill label_probs (all 11 categories, sum 1), image_source (ai_image|photo|graphic|screenshot|unknown), evidence (specific visible observations), description (subject/action/set/camera), and embedded_assets (kind: real_footage|photo|screenshot|screen_recording|product_photo|logo|ai_image; is_real_material true/false).
For code-rendered shots identify particles/gradients/charts/cards/text/vectors, shapes, colors, movement and text/number locations. The code-composition shot table uses this description. images.strip samples roughly every 0.5 seconds; the measured element timeline already supplies positions/times/directions/speeds/colors, so describe what the numbered elements are, for example '1-12: rounded icon cards popping in sequentially'.
If a detected shot actually merges several cuts (for example dark graphic cards alternating with dark talking-head footage), add split_suggestion: {"cuts": [cut times in seconds], "labels": [one more category than cuts], "note": "visible alternating structure"}. Otherwise omit it.
When the scene contains physical text (phone screen, packaging, sign), supply overlay_text as the original wording of post-production captions/titles/callouts only; remaining OCR text is treated as scene content. Omit it when this distinction is unnecessary.
If the same finished clip appears more than once (opening teaser then full ending, or a replay), put same_clip_as on the shorter occurrence: the integer shot number of the other occurrence. This avoids generating it twice. Otherwise omit it.
For AI-modified filmed/stop-motion footage, list ai_edits with kind face_swap|lip_sync|restyle|outfit_swap|bg_replace|object_edit|beautify and visible artifact evidence; otherwise leave empty.

For AI/3D/filmed shots fill replication:
- image_prompt: an English first-frame prompt with shot size, camera height/tilt, subject placement/orientation, subject, initial natural expression, and four texture dimensions: rendering medium (strictly distinguish outline-free ray-traced CG hard-surface/subsurface rendering, real-camera optics, 2.5D painterly illustration and 2D linework/flat fills), microtexture (pores/fabric weave/metal wear), contrast, and lens optics (foreground blur/bokeh/bloom).
- video_prompt: English shot size, camera height/angle, subject placement, action progression, environmental secondary physics, end state and camera direction/amplitude. Compare first/last keyframes and measured motion.camera_traj, net_zoom_pct and motion_regime. Measurements are hints: depth movement, handheld shake and missed cuts can mislead camera_traj; the pictures win. Do not reverse push/pull. For anchored_pose keep the core pose/orientation anchored while retaining parallax, wind-blown hair/clothing, particles/fluids/light; never invent turns, steps or raised arms. For articulated_action describe observed pose changes and the final pose. Use restrained natural facial action and positive descriptions, not negative sentences.
- video_prompt_en: the English version, which may repeat video_prompt.
- motion_prompt and motion_prompt_en: English motion-only first-frame/first-and-last-frame prompts: verified motion, secondary physics, end state and camera trajectory, without repeating static appearance/set/light already present in the image.
These enter multi-shot generation-unit prompts: each shot describes only itself; shared style/set descriptions belong in description.

For filmed/photorealistic shots fill aspects (shooting and lighting; not pure graphics/interfaces):
<<ASPECT_GUIDE>>
The template reserves aspects for likely filmed shots; if you judge another shot filmed, add the structure from shot_aspects_template. Measurements already cover shot size, subject light ratio, key-light direction, softness, temperature and background blur. Supply camera angle/support, light source, catchlights, rim/background lights and visible practicals; explain conflicts with measurements. Top-level aspects covers camera setups/locations, likely equipment, overall lighting, editing and format.

For acting shots fill performance, used both in the performance report and generation prompts. Inspect expression peaks/action turns in the keyframe sheet; use zoom_cmd for fast changes. Consider said alongside visible performance, but never invent unheard delivery:
<<PERFORMANCE>>

Fill narrative for each shot: role is its function in the whole video; point is a transferable one-sentence idea (for example 'open with a counterintuitive number', rather than a specific product/person fact). Read storyboard.jpg and all said entries first. said contains original subtitles, or ASR when no subtitles exist, and may contain transcription errors:
<<NARRATIVE_ROLES>>
The report joins these into a narrative line that can be reused with different examples/assets.

Top-level story: summary states what the video is and why it attracts attention; hook explains the opening seconds with exact time/picture/text; highlights contains 2-4 specific techniques with timestamp and reason, for example '0-6s previews the AI result, motivating viewers to finish the tutorial'. Avoid generic claims such as polished visuals or tight pacing.
Top-level cast: characters has one entry per recurring main character (id, name, kind person|animal|cartoon|avatar|product|other, reproducible look, role, heard voice, shot numbers). Recognize the same character across shots. scenes has one entry per place (id, where, when, look, shots). props lists props/products/logos (name, note, shots). style describes rendering medium, core material microtexture, lighting contrast and bokeh/bloom/other optics.

Packaging (only when tasks.packaging exists):
- stickers: inspect image and frame_cmd; in packaging.stickers set is_overlay true for an added overlay, false for scene content such as an object appearing inside a 3D scene; describe what the meme/GIF/emoji/arrow/inset shows.
- text: correct classified decorative text/title/labels in packaging.text using subtitle|huazi|title|label|counter|scene; counter means changing numbers.
- missed overlays: add packaging.missed entries {"t0": seconds, "t1": seconds, "what": "...", "where": "frame position"}.

Write generated explanations and replication prompts in English. Preserve original spoken lines, OCR, captions, quoted source wording, proper names, URLs, paths and every schema key/enum. Do not translate quoted evidence just because the report is English."""

ASPECT_QUESTIONS = {
    "framing.shot_size": "Extreme close-up|close-up|medium|full|long, based on the main subject; for people distinguish head/shoulders, half body and full body",
    "framing.camera_angle": "Eye level|slightly high|high angle|overhead (directly above a tabletop)|slightly low|low angle",
    "framing.composition": "Subject position and negative space (centered/rule of thirds/symmetry/frame within frame); portrait or landscape",
    "camera.camera_support": "Handheld selfie/front camera|another person handheld|fixed tripod/support|gimbal|overhead tabletop rig|unknown",
    "camera.lens": "Phone front wide|phone rear main|phone telephoto|camera portrait/telephoto|unknown; give evidence from perspective and background blur",
    "camera.speed": "Normal|slow motion|time lapse|speed ramp (for example fast then slow)|reverse; evidence from splashes, hair, crowds or clouds",
    "camera.setups": "How many locations and camera positions, and what each films",
    "camera.gear_guess": "Likely phone/camera class, gimbal, microphone (lav/on-camera), fill lights, etc.; give visible evidence",
    "lighting.location": "Indoors|outdoors; day|night; specific setting such as bedroom/office/table/street/car",
    "lighting.key_light": "Key-light direction/height (for example front-left 45 degrees, slightly above) and source (window/ring light/softbox/desk lamp/streetlight/screen/ceiling light)",
    "lighting.light_quality": "Soft|hard|mixed; evidence from shadow edges and cast shadows",
    "lighting.fill_light": "Whether a fill light/reflector is present, and how dark the shadows are",
    "lighting.rim_light": "Rim/backlight evidence on hair, shoulders or object edges",
    "lighting.catchlight": "Catchlight shape: rectangle = softbox/window, ring = ring light, point = small lamp/streetlight, or none; not applicable without a visible face",
    "lighting.practicals": "Visible sources such as desk lamps, LED strips, streetlights, signs and screens",
    "lighting.color_temp": "Warm|neutral|cool|mixed; whether subject and background differ",
    "lighting.lighting_setup": "One-sentence setup, for example frontal ring-light fill plus warm background light, or two softboxes at 45 degrees over a table",
    "lighting.lighting_overall": "Whole-video key/fill/rim/ambient lighting and temperature; describe different scenes separately",
    "grade.color_grade": "Natural|teal-orange cinematic|fresh Japanese-style|vintage film|black-and-white|saturated|dark, etc.; evidence from shadow hue, black level and saturation",
    "grade.grade_overall": "Overall grade, possible LUT/filter (CapCut filter/film simulation), and differences between segments",
    "editing.editing": "Breath cuts/jump cuts, punch-ins, multi-camera switches, screenshot/footage insert rhythm, transitions and beat-synced cuts",
    "format.format": "Solo talking head|interview|overhead unboxing/tutorial|follow-along vlog|product showcase|drama|no live-action footage",
}
