"""English counterparts for survey and special-moment task instructions.

Keep protocol keys, enum values, frame coordinates and evidence requirements in
sync with the Chinese source constants in survey.py and moments.py. Callers
select these strings when building a task, never at module import time.
"""

SURVEY_GAP_CRITERIA = {
    "same": "The same shot continues: the image is continuous, with only small movements",
    "busy": "Still the same subject/scene, but with substantial change: motion, scaling, deformation, small elements appearing/disappearing, or a push-in/pull-out on the same thing",
    "cut": "A hard cut to a different subject/scene",
    "transition": "A gradual change to a different subject/scene, not a hard cut: A morphs into B, a push-in reveals a new scene, a dissolve, wipe, whip transition, etc.",
    "unsure": "Cannot tell; inspect this interval again with more densely sampled frames",
}
SURVEY_KEY_ROLES = {
    "first": "The first frame of the shot/scene",
    "last": "The last frame of the shot, showing how it joins the next shot",
    "move_start": "An action or camera movement begins",
    "move_end": "An action or camera movement stops or reaches its destination",
    "extreme": "A motion turning point/extreme: reversal, farthest/highest point, landing, or greatest tilt",
    "enter": "A new element (graphic, person, object, text, sticker) appears or has just fully unfolded",
    "exit": "An element leaves or disappears",
    "framing": "The composition or shot size changes: a push-in/pull-out settles, or the subject changes position",
    "expression": "The peak of an expression or pose",
    "transition_mid": "The middle of a transition or morph",
    "light": "A sudden color, lighting or background change: white flash, new background color, illumination",
    "beat": "A visual change aligned with a beat or sound effect",
}
SURVEY_DETAIL_INSTRUCTIONS = """You are an animation key-frame artist selecting key frames. Each block is one shot (its heading gives the shot ID and time); its tiles are candidate frames, with tile IDs at the upper left and times in state.
Key frames are the smallest set that defines the sequence so that the other frames can be interpolated: beginnings, endings and turning points of states, not one frame for every amount of visual change.
Shots with many tiles have substantial motion according to the tool and need selection; shots with only one or two tiles can usually be accepted.

Answer in JEV format: JSON only, without explanation: {"look": "code_render .9", "shots": {"shot_001": {...}, ...}}
- look: choose how the base visuals in most shots on this sheet were made from looks, once for the sheet. For a different shot, add its own "look": "ai_video .7".
  These tiles are larger than the overview: inspect texture, frame-to-frame wobble in drawn outlines, flickering textures, physical plausibility and a consistent vector style.
- Omit shots whose candidate frames are sufficient and whose look matches the sheet; omission accepts them.
- For shots to change, supply frames and missing. In frames, include only key-frame tiles as "tile ID": "role probability", for example {"02": "extreme .8", "05": "enter"}.
  Choose from roles. In missing, list adjacent tiles containing an omitted key frame, such as ["03-04"], where the action reverses or an element flashes between them.
- The first tile is usually first. Turning points and extremes matter most; prefer retaining an extra key frame to missing one."""
SURVEY_ZOOM_INSTRUCTIONS = """You are reviewing video rhythm in a closer inspection round. Each block (heading: interval ID and time range) is a region requested in the previous round, sampled densely at the largest changes, almost frame by frame through transitions.
The upper-left corner gives the tile ID (times are in state). The orange bottom bar shows the change to the next tile; a red vertical line at the right marks a cut found by the detector.
Gap IDs use interval.NN: r2_01.03 is between tiles 03 and 04 of that interval.
First enumerate each block's subjects/scenes in order in scenes: one entry per block, with comma-separated "tile ID name" items. Use the first tile where each subject is fully visible,
for example {"r2_03": "00 spiral, 05 particle ring, 11 sunflower"}. Write one item if there is only one scene. Then fill gaps from this list: mark the gaps where each subject changes as cut/transition.

"""
SURVEY_SOURCE_CRITERIA = {
    "live_action": "Real camera/phone footage",
    "ai_video": "AI-generated video: deformation, flickering textures, implausible physics",
    "avatar": "Talking avatar",
    "cg_3d": "3D render: Blender/C4D/UE, clean geometry and consistent lighting",
    "code_render": "Code/template render: motion graphics, vectors, particles, charts and parameter-generated animation, including vectors with a hand-drawn texture",
    "screen_capture": "Screen recording/screenshot",
    "still_motion": "Pan/zoom on a still image",
    "static_hold": "Held still frame",
    "anim_2d": "2D frame-by-frame drawing or rigged animation",
    "stop_motion": "Stop motion: physical objects photographed frame by frame",
    "film_footage": "Inserted film/TV footage",
}
SURVEY_KINDS = {
    "cut": "Hard cut",
    "dissolve": "Cross-dissolve",
    "morph": "Morph: a shape in the previous image directly becomes the next image",
    "zoom": "Push in/pull out into a new image",
    "wipe": "Wipe",
    "slide": "Slide",
    "whip": "Whip transition",
    "fade": "Through black/white",
    "match": "Match cut: matching shape or action",
    "effect": "Other transition effect",
}
SURVEY_INSTRUCTIONS = """You are reviewing video rhythm. This stage only establishes shot boundaries: how many shots/scenes there are, where they change and how. Do not classify how the visuals were made; that comes in the closer per-shot inspection.
The image shows frames in chronological order. Tiles are deliberately small, just sufficient to distinguish scenes; the upper-left corner gives the ID, with times in state.times.
Spacing is irregular: dense where the image changes substantially and sparse where it is steady. The interval between tiles is a gap.
gNN is the gap between tile NN and the next tile. The orange bottom bar shows the amount of visual change in that gap; a red vertical line at the right indicates a detector cut.

Answer in JEV format: JSON only, without explanation.
- gaps: choose one option from criteria for each gap, shortened to "option [kind] probability", for example {"g06": "transition zoom .85", "g09": "cut", "g12": "busy .7"}.
  Omit gaps that are "same", but always answer gaps marked by a red line. For cut/transition, choose kind from kinds (if the tiles are too small to identify it, answer unsure and inspect more closely next round).
  Give the same kind to all gaps crossed by one transition. If another transition follows immediately (A becomes B, then B immediately becomes C), change the kind or mark the tile where B is held as busy.
- To choose busy vs transition, ask whether the subject/scene at the end is still the one at the start. Same thing, only moved, enlarged, deformed or with small additions: busy.
  A different thing, such as a sunflower becoming birds, the Earth becoming cells, or a person becoming a product: transition. Count every successive new subject separately.
- If uncertain, answer unsure; another round will inspect it frame by frame. Do not guess.
- Prefer an extra transition/unsure over a missed scene change: every scene's first frame is a key frame."""
SURVEY_GAP_RULES = SURVEY_INSTRUCTIONS[SURVEY_INSTRUCTIONS.index("Answer in JEV format"):].replace(
    " (if the tiles are too small to identify it, answer unsure and inspect more closely next round)", ""
)

MOMENT_KIND_CRITERIA = {
    "reveal": "Reveal/change: something appears, disappears or becomes something else, including a magic change, unboxing or before/after comparison",
    "twist": "Twist: the story or claim suddenly reverses and the result differs from what viewers expected",
    "climax": "Climax: peak emotion or rhythm, such as laughter, a scream, a musical explosion, a decisive contest moment or the strongest action",
    "goof": "Goof: something unintended is exposed, such as a failed magic concealment, props/crew/audio equipment in frame, continuity mistakes or a verbal slip",
}
MOMENT_ROLE_CRITERIA = {
    "setup": "Setup: the normal state shown/told to viewers (empty bowl, empty hand, selected card); the last clear frame before the key action starts",
    "method": 'Method/key action: the move that actually causes the change, such as occlusion, changing hands, a flick, a lunge toward the camera, a blocked lens or an edit; give one tile or a range such as "07-09"',
    "reveal": 'The first tile where the result clearly appears, disappears or changes (most important; motion blur alone does not count). This is often earlier than the open display or reaction, so look backward. If it happens between tiles, write "10-11" for another frame-by-frame inspection',
    "reaction": "The strongest human reaction, such as a gasp, laughter or leaning in to look; omit if absent",
}
MOMENT_FIND_INSTRUCTIONS = """You are a short-video editor finding special moments worth extracting: <FOCUS>
Materials: state.lines contains machine-transcribed dialogue (time speaker text [delivery], unproofread and prone to homophone errors). state.screen_text contains text read from captions/styled text (time text), usually more reliable when captions are present. The image is a chronological overview with seconds at the upper left of each tile.
If tiles are too small, use state.zoom_cmd to extract larger frames: replace {start}, {end}, {every} with seconds and {name} with a filename. Use a larger every for a longer interval; add --focus for a small object. Output may be split into _1, _2, etc.; use the command's printed tiles list. Writing under look/zoom/ is fine.
If you can view video directly, for example with Gemini, inspect state.video with sound; this is more reliable than small tiles. Express times in seconds from the start of the whole video.
state.hints contains candidates measured from sound/picture (a gasp, sudden loud voice, fast movement that stops). Only about one in ten is a real special moment; use them solely to direct inspection.
state.measured contains frame-level measurements: cuts are edit points; sudden identifies a local area that changes abruptly in one frame without a surrounding cut. Appearing objects often occur here, but a fast passing hand can also trigger it; confirm visually.
Read the dialogue first to understand the action and story, then locate visible changes in the overview.

Answer in JEV format, JSON only: {"moments": ["start-end kind probability one sentence: what happens", ...]}
- Choose kind from kinds, for example "62.0-70.0 reveal .9 A walnut appears from an empty hand inside the left bowl".
- Include the setup before the change through the end of the reaction, usually 3-15 seconds. One change per interval: if a trick first produces a card and then a flower, write two intervals in chronological order.
- Exclude other videos played within the image, such as a replay or a program inside a screen recording, unless this video is about that material.
- If overview sampling is too sparse to resolve the event, widen the interval; the next stage inspects it frame by frame. Return {"moments": []} when none are present. Choose at most <MAX> of the best moments."""
MOMENT_PIN_INSTRUCTIONS = """You are a short-video editor pinning each special moment's key frames. Each block is one interval (heading: ID, kind and time), with tile IDs at the upper left and times in state.
state.what is the previous description; state.lines is dialogue for this interval; state.screen_text is visible text.

Answer in JEV format, JSON only: {"<interval ID>": {"keep": "yes .9", "kind": "reveal", "setup": "02", "method": "05-07", "reveal": "09", "reaction": "14",
"what": "one sentence: what happens", "how": "hypothesis about the method or goof, explicitly qualified with confidence"}, ...}
- keep: whether this is really a special moment (yes/no plus probability); for no, write only keep.
- Choose key-frame roles from roles and give tile IDs. If the change happens between two tiles, with the result absent before and present afterward, write reveal as "10-11".
- If the change lies outside the interval, write reveal as "before" or "after"; the next inspection moves the window.
- In what/how, cite seconds rather than tile IDs, which are not visible in the report. In how, cite only visible evidence, such as "at 9.4s the left hand stays over the bowl"; label magic methods and goof explanations as hypotheses.
- Tile labels are "ID seconds". If unclear, use state.zoom_cmd for denser, larger frames; replace {start}, {end}, {every} with seconds and {name} with a filename. Use the output files in the printed tiles list."""
MOMENT_FRAME_INSTRUCTIONS = """You are a short-video editor inspecting frame by frame. Each block (heading: interval ID and time) contains only the short window around the change; tile labels are "ID seconds".
Return JSON only: {"<interval ID>": {"reveal": "05"}, ...}. reveal is the first tile where the result is clearly visible, not just motion blur.
If the result is already present in the first tile, write "00" (records the first tile). If absent even in the last tile, write "after" (records the last tile; the explanation stage can move it to the actual frame using *).
If inspection disproves the previous what/how, also supply corrected what/how for that interval, citing seconds."""
MOMENT_EXPLAIN_INSTRUCTIONS = """You are editing a magic reveal/highlight explanation for viewers who did not understand the moment. Your answer drives a numbered frame diagram and a reveal clip: normal speed -> zoomed slow motion -> freeze frame.
Each block is one interval (heading: ID and time), from setup until after the change, with "ID seconds" tile labels. Each state's interval contains the previous what/how and key-frame times in frames.

Answer in JEV format, JSON only: {"<interval ID>": {"steps": ["4.0 Two empty bowls face down on the ground", "5.0 Right hand covers the left bowl @.36,.72", "*5.1 A walnut is visible below the fingers @.36,.73", "7.6 Hand releases; the near camera now sees it"],
"frames": "4.83-5.37", "focus": ".15,.50,.55,.90", "what": "one sentence describing this interval", "seen": "one sentence", "before": "what occupied this position in the preceding frame", "guess": "Hypothesis: one sentence", "sure": "seen|likely|unknown", "why": "one sentence"}, ...}
- steps: 3-6 chronological steps, each "seconds one short sentence". Keep key-action steps within frames where possible, such as "Fingertips carry the walnut toward the bowl", "Hand covers the bowl", "Walnut is clearly visible in the bowl". State only visible events, concisely enough for a diagram label. Steps may extend beyond the shown interval if the change is earlier/later.
- Prefix the key step with *: the first frame where the appearance/disappearance/replacement is clearly visible. The clip freezes there; motion blur is insufficient, so advance to the first clear frame. The change often precedes the open display or gasp: inspect earlier occlusion, hand changes or camera movement. An earlier blurred frame can be a preceding step. If unclear, use state.zoom_cmd for dense, large frame-by-frame inspection, specifying time within 0.1 seconds.
- Recheck the previous what/key frames. If close inspection disproves them, such as the object still being in the hand, use the current evidence and update both what and steps.
- For an object only tens of pixels wide, add --focus x0,y0,x1,y1 to zoom_cmd and inspect that region frame by frame. With --grid and --focus together, grid coordinates are relative to the crop: convert @x,y back to the full image.
- If you can view video directly, for example with Gemini, first watch this portion of state.video with sound to locate the change, then use frames to pin the exact frame.
- frames: the continuous change window, "start-end", from the key action (approaching with an object, covering or blocking) until the result is fully clear, usually 0.2-1.5 seconds. Inspect every frame with state.zoom_cmd and every=0.033, then specify endpoints to 0.01 seconds. The diagram enlarges each frame in this row and the clip slows this interval, so viewers see the progression rather than a sudden unexplained appearance.
- @x,y: the point to inspect in full-image coordinates, 0-1, with top-left 0,0; include template/banners in the full image. First use state.grid_cmd to extract that step's large gridded frame, replacing {t} with its seconds and {t_end} with seconds +0.01. Measure on the image and circle the object itself, not the gap between several objects. Give coordinates only when clearly visible and certain; an incorrect circle is worse than none. The ring appears only around that step's frame, and must lie inside focus; outside rings are not drawn.
- Each step uses the focus crop by default. Append "@full" for a step needing the entire frame, such as another person's reaction.
- focus: "x0,y0,x1,y1", normalized full-image coordinates. Both diagram and clip use this crop; a smaller box gives more enlargement. Include hands/props and exclude templates/banners. Omit when the entire image is needed. Aspect ratio is constrained to 0.6-1.8 by expanding very narrow/flat boxes; the clip preserves the crop's aspect with black bars.
- what: required, one sentence rewriting what happens; used as the diagram title. Any time cited must agree with the key step, or omit times altogether.
- seen: visually observable evidence, citing seconds. guess: what is not visible and must be inferred, such as a method or the object's origin; begin with "Hypothesis:" and omit if there is none. why: why the viewer missed it, such as where attention was directed; optional for non-magic moments.
- before: required. Enlarge the frame immediately BEFORE the key step and describe what is at the same position, for example "At 0.17s the bowl contains only noodles; no potato spiral is visible". Check this before proposing guess: if a method requires the object to have already been there but it is absent in the preceding frame, reject that method, propose another or say unknown.
- sure: choose seen (the method itself is visible), likely (supported by evidence but not directly visible), or unknown (cannot explain how). Use unknown when unresolved; do not invent a plausible-sounding explanation.
- Each state's measured contains frame-level cuts and sudden local changes. A claim that an edit occurred must match cuts. If the key step falls on a measured cut, address that edit explicitly. Inconsistencies will be marked "to be confirmed" in the report."""
MOMENT_FOCUS = {
    "magic": "This is a magic video: find every trick's change (appearance, disappearance or replacement), plus exposed methods/goofs.",
    "drama": "This is a drama video: find twists, emotional peaks and goofs involving props, crew or continuity.",
    "": "Find memorable highlights: changes/reveals, twists, climaxes and goofs.",
}
MOMENT_VIDEO_NOTE = (
    "Videos with sound are also attached, in this order: {list}. Use the video to judge changes "
    "(continuous motion and sound); use image tiles to align times and name tile IDs. Video times "
    "start at the beginning of each clip; convert them to seconds in the whole video by adding the clip start time."
)

