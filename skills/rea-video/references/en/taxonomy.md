# Production-method taxonomy and common confusions

## The 11 base visual classes

| Label | Meaning | Typical evidence | Remake route |
|---|---|---|---|
| `live_action` | Live action | Sensor noise σ > 1, temporal noise > 0.8, unchanged-pixel ratio < 0.55, handheld shake, native 60 fps, capture-device metadata | User-supplied live footage, or an AI image-to-video approximation |
| `ai_video` | AI-generated video | Photographic texture without sensor noise, repeated-frame or interpolation cycles from 24 → 30 fps, smoothly floating camera motion; visually observed deformed fingers, text or objects, or flickering textures | Generate first/last frames and video with Capsule Cinema |
| `avatar` | Talking avatar | Fixed frontal camera; mainly the mouth and head move, driven by audio | TTS or voice cloning plus an avatar |
| `cg_3d` | 3D render | Flat or clean materials, but the background is not frozen pixel for pixel; stable geometry without deformation | Blender/C4D, or an AI approximation from first/last frames |
| `code_render` | Code/template render | Flat regions > 20%, fewer than 70 colors, many horizontal/vertical edges; a frozen background with only local elements moving; no material texture, as in smooth colored gradients, large saturated fills, glow on a dark background or fractal/shader color fields; bright areas on a dark background made entirely of tiny points or lines, as in particles, point clouds or wireframes | Rebuild in Remotion/HTML. Choose the method for the actual visual: Three.js for particles, GLSL for color fields, CSS blur for gradients, SVG/D3 for charts |
| `screen_capture` | Screen recording or screenshot | Large light-colored interface areas, dense small text, low saturation, full-page scrolling | Record the actual interface; obtain the source from the user |
| `still_motion` | Pan/zoom on a still | Rigid-transform inlier ratio > 95%, residual < 0.3 px, no residual after compensation, no 24 fps source signature | One image plus local ffmpeg reconstruction using the measured parameters |
| `static_hold` | Held still frame | More than 85% of frames repeat pixel for pixel | One image |
| `anim_2d` | 2D animation | Requires visual inspection: stable lines and flat colors, rigged or frame-by-frame character acting, often animated on twos | Character reference sheets plus first/last-frame generation; use AE/Live2D/Spine for exact lip sync or movement |
| `stop_motion` | Stop motion | Requires visual inspection: physical materials such as clay, felt or paper; stepped motion; slight frame-to-frame flicker; consistent lighting on the same physical object | Prefer shooting it with a fixed camera, around 12 photographs per second. AI can only approximate it |
| `film_footage` | Film/TV footage | Measurements only provide clues, such as footage inside black bars and a 24/25 fps source. Visually check recognizable actors or productions, professional lighting, multi-camera shot/reverse-shot coverage, many extras, complete sets, broadcaster logos or platform watermarks | Locate and edit the corresponding original clip. Rights belong to its owner and commercial use needs permission. Otherwise shoot the same framing and lighting yourself, or use an AI approximation |

For `anim_2d`, `stop_motion` and `film_footage`, the classification comes only from visual inspection. Mark it **to be confirmed** when only one visual reviewer has seen the images; remove that qualification only when both the VLM and the agent have reviewed them.

Use `live_action` for footage shot by the video's creator or client. Footage taken from an existing film, TV series or short drama is `film_footage`, even though it was originally filmed in live action.

## AI edits on filmed footage (`ai_edits`)

When the base is live action or stop motion, also check whether AI was used to alter it. Record this in `ai_edits`; the remake plan adds the required AI processing after the shooting sessions.

| `kind` | Meaning | What to inspect | Remake route |
|---|---|---|---|
| `face_swap` | Face replacement | Flickering face edges or hairline; inconsistent skin tone or lighting between face and neck; facial features drifting in profile | R12 video-editing model for identity replacement |
| `lip_sync` | Lip sync or replaced dialogue | Mouth and jaw do not move together; blurred teeth; different image quality only around the mouth | R13 lip-sync replacement |
| `restyle` | Whole-clip restyling | Human motion rendered as anime, oil paint, clay or another style; textures drift between frames | R12 video-editing model |
| `outfit_swap` | AI clothing replacement | Flickering clothing texture; blurred boundaries next to the arms | R05 virtual-try-on image plus video |
| `bg_replace` | Background replacement | Halos or jagged hair edges; inconsistent light direction between person and background; incorrect background perspective | Green-screen keying, or R12 |
| `object_edit` | Add, remove or replace an object | Flickering object boundaries or missing shadows | R12 |
| `beautify` | Beauty filter or face slimming | Excessively smooth skin; background straight lines bend beside the face | A beauty filter in an editor such as Jianying/CapCut |

## Quick evidence guide

| Observation | What it suggests |
|---|---|
| Adjacent frames repeat pixel for pixel, with no change from first to last | A held still; classify a flat rendered card as `code_render` |
| The whole frame scales/translates under one rigid transform, with no residual after compensation and **no** 24 fps source signature | Pan/zoom on a still |
| Many flat color regions, few colors and many horizontal/vertical edges | Code or 3D rendering; an exactly frozen background with only local motion suggests 2D code animation |
| About 20% repeated frames, with a period of 4–6 (24 → 30) | A 24 fps source: AI video, 3D, or film/TV footage, rather than native phone capture |
| A 16:9 or wider image sits between black bars inside a vertical video, with a title above and commentary captions below | Film-commentary layout, leaning toward `film_footage`; AI cinematic shorts can use the same bars, so inspect the images |
| A year and production title, broadcaster logo, platform watermark, or rapidly alternating clips with different visual styles and grades | A film montage or scene compilation, leaning toward `film_footage` |
| Periodic sharpness changes without repeated frames | Weak evidence of interpolation: interpolation and recompression can both cause this, so confirm visually |
| Native ≥ 48 fps with no repeated frames or interpolation cycle | Usually phone/camera footage |
| Clear sensor and temporal noise, plus handheld shake | Live action |
| Platform-transcoded file: native 30 fps throughout and no repeated frames in live-action-looking shots | Leans toward phone footage. Noise evidence may no longer survive transcoding; use frame rate |
| An almost achromatic flat image using only a single-digit number of colors | Interface/document animation (`code_render`), rather than 3D |
| Nearly all bright areas on a dark background are tiny points or thin lines, without continuous shaded surfaces | Particle/point-cloud/wireframe graphics (`code_render`), rather than solid 3D, AI video or live night footage |
| Almost no fine texture anywhere: smooth colored gradients, saturated flat fills, dark-background glow or rainbow color fields | Code-drawn gradients, vectors or shaders; not material-textured 3D. This still applies when the entire frame moves |
| Music throughout and sustained sung vocal pitches | Music-video format; AI-generated music is a plausible source hypothesis |
| Spoken narration with music underneath | Ordinary background scoring, leaning toward a stock library, **to be confirmed**; AI workflows also use Suno |
| The noise floor jumps at a cut | Audio follows the clip: native AI-video audio or synchronous live-action sound |
| A GB 45438 AIGC metadata declaration with `Label=1` | The file declares AI generation. This is a whole-file declaration; classify each shot separately |
| Many small text characters in a light-colored panel | An embedded interface screenshot: real source material |
| Loud tonal sound continues during gaps in speech | Background music is present |
| Large near-black regions with grain, non-flat highlights and faces | Night/low-light live action. Flat regions caused by crushed shadows after transcoding are not rendering evidence |
| A speaking face occupies ≥ 6% of the frame throughout the shot | Live-action close-up or avatar. Flat wall/clothing regions are not rendering evidence |

These are clues to combine with the evidence rules in [review.md](review.md), not independent proof of origin.

## Common confusions: check these during review

### Live action vs AI video

- **Live action:** noise changes between frames; hands, text and distant people remain coherent; cloth, liquids and collisions behave physically.
- **AI:** unusually perfect skin/light; garbled background people or text; “boiling” object edges; slow, floating movement; the shot may freeze near its end.
- **Frame rate:** a 24 fps source can be AI or film, while native 60 fps often indicates phone capture. AI interpolated to 60 fps can leave a sharpness cycle, `sharp_period_ac > 0.45`.
- The deterministic layer is weakest at this distinction. **Combine the VLM result with your own frame inspection.**

### Cartoon-style AI video vs true 3D rendering

- **True 3D:** stable geometry and materials, physically moving hair/cloth, exact loops, many flat regions and few colors.
- **AI:** small within-shot object deformations, flickering textures and more photographic-looking color variation (more than 100 colors).
- Many accounts present AI-generated clips as “3D cartoons.” Without clear evidence, report a tendency rather than a confirmed origin.

### Dark-background particles vs 3D rendering vs AI/night footage

- **Particle graphics (`code_render`):** organs, people, planets or molecules are assembled from thousands of glowing points or thin lines, with no continuous shaded surface. Chapter cards, callout lines and changing numbers are common. Three.js, AE Plexus or Trapcode can produce these; use a code-based remake route.
- **3D:** continuous shaded surfaces, materials and shadows.
- **Night footage/AI:** bright areas are objects and light blobs with tonal transitions, accompanied by grain or deformation.
- In each shot's `description`, say what shape the particles form, their colors, motion (flow, morphing, push-in/orbit), and the positions of labels/numbers. The report's code-compositing shot table uses this text. “Particle background” alone produces an uninformative cloud of light.

### Code-drawn gradients/glow/color fields vs 3D

- **Code visuals:** almost no fine texture; smooth gradients, fills, glow and text. Examples include gradient blobs, frosted-glass cards, neon text, CSS 3D card flips, fractal zooms and plasma shaders. They remain `code_render` even when the background drifts or the glow pulses across the full frame.
- **3D:** objects have material texture such as fabric, wood grain, metal or granular plastic, cast shadows and interact through light.
- **Flat poster with film grain:** if removing the grain leaves flat fills, it is code rendering. Heavy grain (measured noise σ ≥ 3) can hide this from the tool; inspect visually.
- Slowly changing smooth gradients can look like cross-dissolves. The tool checks whether the rate of change is steady. If a continuous background animation was still split into several shots, treat it as one shot.

### Code rendering vs screen recording/screenshot

- **Code:** large type, brand colors, crisp vectors and animated element entrances.
- **Screenshot:** light background, dense small text and interface controls (buttons, icons, navigation), often scaled or scrolled as one unit.
- **Screenshot inside a template:** classify the base as code rendering and separately list the screenshot under real source material.

### Writing `description` for code-rendered shots

The report's code-compositing “per-shot motion timeline” contains measured element positions, appearance times, directions, easing/speed and colors. Sequential elements are merged into an “every X seconds” entry. The frame strip is `shots/shot_XXX_strip.jpg`; element crops and the numbered collage are in `shots/shot_XXX_elements.jpg`.

Compare these images and describe each numbered element, for example: “1–12: rounded icon cards that pop in sequentially.” Do not duplicate the measurements.

### Pan/zoom on a still vs a slow AI push-in

- **Still-image motion:** the editor renders at the timeline frame rate; each frame differs, with no 24 → 30 repetition pattern.
- **AI push-in:** often retains a 24 fps repeated-frame pattern; the subject may also breathe or blink.

### 2D animation vs code animation vs anime-style AI

- **2D:** characters act; linework is stable and frame-precise, often on twos (one drawing held for two frames).
- **Code:** text, shapes and UI enter/ease without character acting.
- **AI anime style:** linework drifts, details deform, and a 24 fps source signature may remain.

### Stop motion vs AI vs live action

- **Stop motion:** the same physical object moves between exposures; lighting stays consistent; there is slight flicker and stepped movement; surfaces show fingerprints or rough fibers.
- **AI imitation:** the material itself changes between frames, such as drifting clay texture, without the authentic stepped timing.
- The tool often mistakes stop motion for AI because their frame-rate patterns can resemble each other. Check material stability visually.

### Film/TV footage vs AI short drama vs the creator's own footage

- **Film/TV:** recognizable actors/productions; crew lighting (key, rim and practical lights), depth of field and shot/reverse-shot coverage; many extras, complete sets/props, stunt performers or wire work; readable signs, newspapers and screens. Broadcaster/platform marks, credits or a wide image between black bars are common.
- **AI short drama:** overly perfect or similar-looking faces; faulty hands, teeth or text; sparse blurred background people; drifting object/clothing textures; frequent 5–10-second single-person close-ups. Disclaimers about “cinematic effects” or “story requirements” also appear in AI drama commentary and are not sufficient evidence.
- **Creator/client live action:** talking-head videos, vlogs or unboxings, with the creator/client on camera; phone or small-team production without large sets/extras.
- Classify the creator's inserted commentary and any inserted AI clips separately, shot by shot.
- Pixel-only analysis may label film footage as “AI video” or “live action,” with “to be confirmed.” Correct it after visual review.

### Gameplay vs 3D rendering vs screen recording

- Gameplay, game commentary and gameplay montages are `screen_capture`: they record a game rendered in real time on screen. Look for health bars, minimaps, crosshairs, ability icons, damage numbers and chat. The remake route is to record the game. Name the game when recognizable, camera perspective and HUD positions in `description`.
- HUD-free game cinematics/trailers with film-like camera direction are `cg_3d`.
- Both the tool and VLM can mistake gameplay with a HUD for 3D or a generic interface. Use the HUD to resolve the classification.

### Motion comics vs 2D animation vs AI video

- Static comic panels with only pans/zooms are `still_motion`.
- Panels with local animation such as blinking, moving hair or mouth movement are `anim_2d`.
- Drifting lines and deforming details suggest `ai_video`.
- Motion comics often combine AI images and local animation. Use linework, hands and other details to decide whether `image_source` is `ai_image` or hand-drawn.

### Held still: AI image vs real photograph vs rendered card

- A flat, low-color rendered card is `code_render`.
- The deterministic layer cannot distinguish an AI image from a real photograph. Ask the VLM; if unresolved, write “image asset; real/AI origin to be confirmed.”

## Cuts and transitions

- **Hard cut:** a spike in histogram distance and pixel difference, affecting more than 25% of the image. An element popping in is not a cut.
- **Jump cut/punch-in:** same camera position/background, but the person or framing jumps in one frame. The changed area may be only just over 17%, but the change is more than 2.5 times the surrounding frames; both adjacent frames are stable and the image does not return to its pre-cut state.
- **Flash, muzzle flash or strobe:** brightening for one or two frames followed by the original image is not a cut. A white-flash transition that reveals a new image still is.
- **Short shot:** preserve a stable shot between two clean hard cuts down to 0.12 seconds, including fast inserts or an opening cover frame. Closer boundaries are parts of one transition; retain the strongest.
- **Cross-dissolve:** intermediate frames are linear blends of the endpoints (α between 0.2 and 0.8, residual < 0.2); optical flow excludes pan/zoom motion.
- **Fade:** brightness becomes extremely dark or bright, then returns.
- **Transition without a hard cut:** require a stable section, a transition, then a stable but different image; the middle must be explainable as a fade, dissolve, wipe or slide. Lighting changes, push-ins and pans within the same scene do not qualify.
- Crop black bars and fixed top/bottom banners before measuring, so they do not dilute the transition inside the active image.

Each shot's `transition` contains `type`, `start`, `end`, `duration`, and `direction` when applicable.

| `type` | Appearance | Recognition |
|---|---|---|
| `fade` | Through black or white (`via`) | A flat black/white frame in the middle; the adjacent image darkens/brightens |
| `flash` | White flash or light leak reveals a new image | The middle is nearly white but not flat; or the first incoming frame is bright and then settles |
| `dissolve` | Cross-dissolve | Every intermediate frame is a linear blend of the endpoints |
| `wipe` | Straight-edge, circular, blinds or clock wipe | Each local region belongs to either the old or new image, and the new image's area increases. `direction` follows the edge; `center_out`/`edges_in` describe circular opening/closing |
| `slide` | Sliding transition | Intermediate frames can be assembled from translated endpoint images along one straight boundary. `mode`: `push` moves both, `cover` slides the new image in, `reveal` slides the old one away |
| `whip` | Fast pan with motion blur hiding the cut | Large same-direction translation around the hard cut, with detail smeared out |
| `zoom` / `spin` | Zoom/rotation into the next shot | Large estimated frame-to-frame scale change or rotation around a hard cut |
| `blur` | Defocus then refocus | Detail on both sides of a hard cut is much lower than usual for those shots |
| `glitch` | Displacement and old/new image flickering | Multiple abrupt jumps within the interval, including a return to the old shot |
| `shake` | A burst of shake around the cut | Large frame-to-frame displacement whose direction repeatedly cancels out |

Recognize whip, zoom, spin, blur and shake transitions only around a hard cut. The same movement without a hard cut is camera motion within a shot.

**Motion-graphics beat:** within a long shot, “hold → animation → hold,” with more than 12% visual difference between the held states, is an in-shot beat rather than a cut.

