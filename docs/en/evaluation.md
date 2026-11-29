# Evaluation results

[中文原文 / Chinese source](../../eval/RESULTS.md)

This is an English translation of the recorded evaluation results, not a new benchmark run. It preserves the source's numbers, dataset qualifications, known limitations, and reproduction requirements. The evaluation videos, manifests, cached answers, and private agent-test instructions are not distributed with the repository. The public localization checks verify language behavior; they do not reproduce the private accuracy results below.

Unless a section says otherwise, the configuration uses **deterministic analysis plus OCR, without a VLM**. A VLM supplements distinctions between live action, AI, and 3D, between generated images and real photographs, and identification of quiet sound effects. Reproduction commands appear at the end.

## 1. Underlying visual production method

Eight categories, weighted by shot duration.

| Dataset | Videos | Accuracy | Cut F1 | Independence |
| --- | --- | --- | --- | --- |
| `labels.yaml` (tuning set) | 15 | **98.3%** | 1.00 (2 videos with ground truth, including 14 cross-dissolves of 0.25s) | Rules were designed using these samples. |
| `holdout.yaml` | 9 | **99.6%** | — | 2 first-pass errors led to frame-rate rules; the set is no longer fully independent. |
| `holdout2.yaml` | 7 | **98.9%** | — | First run after the production-method rules were finalized. |

Tuning-set confusion totals in seconds: all 16.0s of live action, 141.2s of AI video, and 66.5s of 3D were correct; code rendering had 155.9s correct and 2.4s misclassified as 3D; all 19.0s of screen recordings/screenshots were correct; still images had 42.8s correct and 5.3s misclassified as code rendering.

This table decodes each file from scratch without reusing cached features. With cached features, the corresponding scores were 99.9% / 99.6% / 99.8%; a decoding-stage change was not reflected in the cache. Splits are by source clip, not by producer, so clips from the same production can occur in both tuning and holdout sets. Interpret holdout scores as performance on similar samples.

## 2. Real source material supplied by the user

Whether a shot contains live footage, a screenshot, screen recording, or photograph; weighted by duration.

| Dataset | Accuracy | Qualification |
| --- | --- | --- |
| labels | 97.6% | The only error was a missed dark, translucent NASA background photo in mediank, a known limitation. |
| holdout | 99.6% | 2 first-pass false positives: subtitles on a light code-rendered image were treated as a screenshot, and 3D fur as embedded video. This is the result after rule changes. |
| holdout2 | 97.2% | **The first pass was only 75.6%**: the subtitle band was treated as a photo/video, and embedded images were assumed real. The set is no longer independent after rule changes. Dark-theme webpage screenshots remain a missed case. |

Rules changed after the first pass:

- Count text per frame instead of accumulating subtitles from different times.
- Exclude the subtitle band when identifying photographs/videos.
- Mark embedded photographs/video clips as "real or AI: unconfirmed" by default; only screenshots and screen recordings count directly as real material.
- Within 3D images, recognize screenshot panels only.

## 3. Audio

| Measure | Result | Ground-truth source |
| --- | --- | --- |
| Voice present/absent | 5/5 | capsule-cinema's `tts.py`, talking-head videos |
| BGM present/absent | 4/4 | `bgm.py`, `bgm_fit.json` |
| BPM (±4%, allowing half/double tempo) | 2/2 (110.0 / 112.3 against ground truth 110.15) | `bgm_fit.json` |
| Musical key | 2/2 (D major) | `bgm_fit.json` |
| Sound effects present (at least 3) | 2/4 | `cues.py`, asset lists |
| Music source | 2/5, detailed below | Suno generation records, music-library download records |

**Sound effects are a weakness of deterministic analysis.** In the salted-egg voice-plus-BGM mix, signal features could not distinguish the 110 reference effects in `cues.py` from speech/music onsets: precision was about 0.2, comparable to random. The tool therefore reports only unusually prominent transients outside voice regions as low-confidence candidates. **A complete effect list needs a model that can hear the soundtrack, such as the Gemini configuration used here.**

**Music source** uses a video-format prior plus evidence; see the [English audio reference](../../skills/rea-video/references/en/audio.md). With no VLM and no platform metadata:

| Video | Format | Ground truth | Prediction |
| --- | --- | --- | --- |
| qing_hiphop_mv | AI rap music video (dry-vocal chorus repetition 0.26) | Suno v6 | AI-generated 52% ✓ |
| mediank_pure_data | Background music only | Library track, manten diloty | Existing music library 60% ✓ |
| monkey_wine_v3 / salted_egg / birdnest | TTS narration plus BGM (dry-vocal chorus repetition 0.00) | Suno-generated | Existing music library 52% ✗ |

The three failures expose a limitation of the prior itself: ordinary videos made with an AI workflow often use Suno BGM, and Suno instrumental tracks cannot be distinguished from library instrumentals using these signals. An earlier 3/3 result was accidental: "continuous music plus voice" incorrectly treated TTS narration as a music video. After distinguishing singing from speech, the reasoning became more appropriate and the reported accuracy fell. Correcting those three cases requires platform music labels (`--meta`) or song identification. Reports therefore describe ordinary background music as "likely library music, unconfirmed." The singing/speech threshold was chosen after inspecting the qing music video, so that sample belongs to development data.

**Voice separation** (`stems/`): one salted-egg TTS sentence was mixed over its Suno BGM with voice 6 dB louder. Separation SDR was 19.7 dB for voice and 19.7 dB for music; pure BGM leaked into the voice stem at −42.5 dB. The mediank keyboard effect appears in the voice stem, a known behavior for transient effects. Sustained pitch measured 0.44 on the rap-video mix but only 0.24 on dry vocals: accompaniment sustained tones inflated the mixed-signal result. Singing/speech measurement now uses dry vocals.

## 4. Platform-transcoded videos

Ten videos from OiiOii articles; a development set.

`eval/articles.yaml` contains WeChat-transcoded downloads from two public-account articles: 30fps and recompressed. Ground truth combines the authors' descriptions with visual inspection. The transcoding rules were added after these videos were inspected, so this is development data.

| Video | Ground truth | Before transcoding rules | After transcoding rules |
| --- | --- | --- | --- |
| v11 TikTok product source | Live action | AI 100% (0.0) | Live action 100%, with "live or AI: unconfirmed" (1.0) |
| v09 Gemini launch video | 2D UI motion | Code 63% + 3D 37% (0.63) | Code 81% + 3D 19% (0.81) |
| v10 OiiOii product video | Code-rendered UI motion | Code 78% + 3D 17% (0.83) | Code 92% + 3D 4% (0.96) |
| v04 original promotional video | 3D elements plus text animation | 3D 65% + AI 35% (0.65) | Unchanged (0.65) |
| Remaining 6 AI videos / split screens | — | All correct / 0.8 | Unchanged |
| **Average** | | **0.79** | **0.92** |

The three rules were:

1. Recognize platform transcoding from metadata such as `Tencent CAPD MTS`, `Wxmm_`, or `vid:v…`. Noise evidence becomes unreliable after transcoding: absent noise no longer favors AI, and periodic sharpness fluctuations that may come from the transcoder's GOP structure no longer count as interpolation evidence.
2. Use whole-video frame-rate evidence: in a 30fps file, live-action-like shots with no repeated frames for at least 70% of their duration favor direct phone capture. Generated models often output 24fps, which produces 20% duplicated frames when converted to 30fps.
3. Classify nearly achromatic flat images using only a single-digit number of colors as interfaces/documents rather than 3D.

The production-method scores on the first three sets did not change with these rules. The table records scores at the time the rules were added. The later tool-only aggregate for this group was 88.6%, as shown in section 5.

### Agent review: dsh, DeepSeek V4.1 Flash, without image access

For 11 videos with ground truth, the tool alone was fully correct on 5, partly correct on 5, and wrong on 1. After dsh review, it was fully correct on 6, partly correct on 2, and wrong on 3. The agent overturned the tool 4 times: 2 correct and 2 incorrect. Both incorrect changes inferred visual type from pixel statistics. The skill therefore gained the rule that an agent unable to inspect images must not overturn the tool's production-method classification. The original reproduction instructions are in the private `eval/agent_test/README.md`.

## 5. After visual inspection

Production-method accuracy, weighted by duration.

| Method | holdout (9) | holdout2 (7) | Transcoded videos (10, development set) |
| --- | --- | --- | --- |
| Tool only | 99.6% | 99.8% | 88.6% |
| Plus vision model (Gemini) | 99.6% | 99.8% | 99.6% |
| Plus agent visual review | 99.6% | 99.8% | 100% |
| Both visual sources | 99.6% | 99.8% | 98.8% |

This table uses cached features, which is why holdout2's tool-only value is 99.8% instead of the fresh-decoding 98.9% in section 1. Visual answers came from one blind run: videos were renamed and another agent ran the full process described by the private `eval/agent_test/JOB.md`.

With one visual source, it can affect cases where the tool is uncertain. Among the tool, vision model, and agent, agreement between the tool and either visual source decides the result. Agreement by both visual sources against the tool does not force a change. A general two-out-of-three rule reduced this transcoded set from 98.4% to 91.9%, because two visual models often made the same mistake on the same image.

## 6. Previously unseen samples

| Dataset | Tool only | Plus vision model | Plus agent visual review |
| --- | --- | --- | --- |
| 2 Douyin product videos: live unboxing and mixed AI/live tutorial, `daihuo.yaml` | 46.4% | 63.9% | 97.5% |
| Real source material in that group | 62.4% | 86.8% | 97.5% |
| 2 Douyin talking-head videos: night street and indoor close-up, `koubo.yaml`, development set | 75.5% (51% / 99%) | 88.5% | 96.7% |

The product-video set was the existing rules' first encounter with this content and best illustrates tool-only behavior on unseen material. Static overhead shots of hands were classified as AI after transcoding. Filming a physical phone screen, rather than recording the screen directly, was classified as 3D or AI. The vision model got that case right, but fusion followed the tool when it said 3D and the visual model said live action; agent review was needed to correct it. The talking-head rules were tuned on those two samples. Tool-only accuracy for the night video remained about half.

Cut detection on 9 videos with manual frame-by-frame annotations—talking heads, product videos, film montages, and phone-shot product footage—had 95% recall and 94% precision.

### Agent visual review without a vision-model service

When no VLM is configured or the service is unavailable, the agent is the only visual source. It sees first/middle/last-frame contact sheets beside tool evidence and skill rules, so it may choose a class outside the tool's top two. Two conditions apply: the fused result is the class the agent selected, and the shot itself has no measured repeated-frame pattern such as 24→30. The rules remain unchanged when a VLM is the sole visual source.

The table below re-fuses cached features and agent answers, weighted by duration:

| Dataset | Tool only | Agent review only |
| --- | --- | --- |
| Product videos (2) | 46.4% | 98.6% |
| Film montages (9) | 15.5% | 98.8% |
| Talking heads (2) | 75.5% | 96.8% |
| holdout (9) | 99.6% | 100% |
| holdout2 (7) | 99.8% | 99.8% |
| Article videos (13, second blind round) | 88.6% | 100% |

In the AI tutorial product video, overhead filming of a real phone was classified as 3D or code rendering after transcoding; the agent identified live action. The previous requirement that its choice be among the tool's top two gave only 40% on that video.

## 7. Errors by resolution and camera movement

The `rea-video eval` summary includes `by_resolution`, grouped by the shorter image dimension, and `by_camera`, grouped by measured camera movement. Each reports duration, accuracy, misclassified-shot counts, and seconds of "ground truth → prediction." The tables aggregate 9 groups, excluding film montages, with tool-only decisions weighted by duration. The `film.yaml` tool-only accuracy was 15%: the tool cannot identify film footage by itself, so that group is shown separately. Samples whose video files could not be found were excluded.

| Resolution | Duration | Accuracy | Misclassified shots | Main confusions |
| --- | --- | --- | --- | --- |
| 1080p | 913s | 90.5% | 40/283 | Live → 3D 21.5s; code → 3D 18.0s; live → code 15.4s |
| 720p | 607s | 97.6% | 3/145 | Code → still-image pan/zoom 6.0s; 3D → still-image pan/zoom 6.0s |
| ≤480p | 94s | 100% | 0/15 | — |
| >1080p | 16s | 100% | 0/1 | — |

| Camera movement | Duration | Accuracy | Misclassified shots | Main confusions |
| --- | --- | --- | --- | --- |
| Static | 727s | 91.6% | 26/184 | Live → 3D 18.6s; live → code 15.4s; code → 3D 15.2s |
| Smooth movement | 550s | 98.0% | 8/142 | 3D → AI video 5.0s; live → AI video 3.8s |
| Static camera, moving subject | 251s | 97.8% | 4/98 | Code → 3D 5.1s |
| Handheld shake | 63s | 90.5% | 2/12 | 3D → AI video 5.4s |
| Whole-image pan/zoom | 38s | 53.1% | 3/7 | 3D → still-image pan/zoom 12.0s; code → still-image pan/zoom 6.0s |

Interpretation:

- **Static shots account for many errors.** When very little moves, the tool has only texture and noise to use. Transcoded phone footage, such as overhead hands or a physical phone screen, is easily mistaken for 3D or code rendering. Static shots in the product group scored only 41%; moving-subject shots in the same group scored 99%.
- **Whole-image pan/zoom** has few samples but a consistent failure: a slow global push in 3D or code animation is mistaken for a still-image move.
- **Resolution is confounded with content type.** Most 1080p cases are Douyin phone footage (products and talking heads), while 720p contains more code motion and 3D. The lower 1080p score mainly reflects harder content and does not establish resolution as the cause. Isolating resolution would require transcoding the same videos to several sizes and retesting them.

## 8. Fresh-decoding rerun, tool only

All evaluation sets were rerun by decoding from scratch, without cached features, using tool-only decisions weighted by duration. Earlier sections record results at the time of their respective rule changes; this section uses one code version across the sets. Missing local videos were excluded. Counts of missing files are shown in parentheses, and those incomplete sets should be treated as indicative only.

| Dataset | Accuracy |
| --- | --- |
| `labels.yaml` (11 missing) | 100% |
| `holdout.yaml` (3 missing) | 99.5% (one 0.5s shot alternates between AI video and live action at confidence 0.48; reading every frame moved it to live action) |
| `holdout2.yaml` (4 missing) | 100% |
| `articles.yaml`, transcoded article videos | 97.2% |
| `daihuo.yaml`, product videos | 63.2% |
| `koubo.yaml`, talking heads | 93.3% |
| `film.yaml`, film montages | 15.8% |
| `code_videos.yaml` | 94.8% |
| `code_videos_holdout.yaml` | 100% |
| `particles.yaml` (3 videos) | 66.7% (expanded from 1 video to 3; the new bokeh case was missed, while the original case remained correct) |

Compared with the earlier recorded tool-only scores, no group fell except for that short holdout shot: article videos rose from 88.6% to 97.2%, product videos from 46.4% to 63.2%, talking heads from 75.5% to 93.3%, and film montages from 15% to 15.8%. Product videos and film montages still need visual review; tool-only results remain insufficient (sections 5 and 6).

## Known limitations

1. Only 3 live-action samples were present in the initial set, all 60fps Douyin phone videos. There are no real Ken Burns samples, only synthetic tests.
2. Dark/translucent background photos and dark-theme webpage screenshots can be missed. Product photos and logos over live or AI footage are not detected deterministically and depend on a VLM.
3. Deterministic analysis cannot determine whether an embedded image is a real photograph or AI-generated.
4. Scores with VLM/agent review come from re-fusing cached answers and have not been rerun on freshly decoded features. With only a VLM and no agent review, holdout scores have previously been lower than tool-only scores.
5. For fine graphics on dark backgrounds—particles, point clouds, thin lines—the same thresholds are applied to the original image and to an image with smooth frame-scale background lighting, vignettes, and gradients removed, excluding shading on objects themselves. This recognizes graphics over soft background light. The thresholds come from development data, as documented in the private `particles.yaml` header, and the halo sample is also development data. Large defocused bokeh blobs over dark backgrounds remain unrecognized. Dedicated starfield, night-light, and dark-interface samples are absent; false classification as code rendering has not been ruled out.
6. Music-source detection cannot identify AI-generated BGM in ordinary videos, as discussed above. There is only 1 AI music-video sample.

## Reproduction

The videos and evaluation manifests are not shipped with the repository. These commands require access to the original private evaluation material and the relevant runtime dependencies; they are not runnable from a clean public clone alone.

```bash
export CAPSULE_CINEMA_ROOT=~/code/github/capsule-cinema
rea-video eval eval/labels.yaml   -o out/eval_main
rea-video eval eval/holdout.yaml  -o out/eval_hold
rea-video eval eval/holdout2.yaml -o out/eval_hold2
rea-video eval eval/articles.yaml -o out/eval_articles
rea-video eval eval/audio_mv.yaml -o out/eval_audio_mv --stems
# Enable the VLM using the original evaluation environment.
rea-video --env-file "$CAPSULE_CINEMA_ROOT/.env" eval eval/labels.yaml -o out/eval_main_vlm --vlm
```

For the audio-only run, `--stems` separates vocals before measuring singing versus speech. Keep secrets in the environment file; do not include them in reports, committed fixtures, or logs.
