# Audio breakdown

[English workflow](workflow.md) · [中文](../audio.md)

Outputs are `breakdown.json.audio` for measurements, `audio_plan` for VLM-merged findings and the remake plan, and the `audio.png` timeline.

## Contents

- [How much to trust each result](#how-much-to-trust-each-result)
- [Separate the tracks](#separate-the-tracks)
- [Source: AI-generated or an existing recording?](#source-ai-generated-or-an-existing-recording)
- [Review procedure](#review-procedure)
- [Remake](#remake)

## How much to trust each result

These reliability descriptions and measurements are from the project's capsule-cinema samples, not guarantees for arbitrary audio. See the [evaluation methodology and limitations](../../../../docs/en/evaluation.md).

| Result | Method | Reliability on those samples |
|---|---|---|
| Vocals present | Syllabic modulation at 3–8 Hz in the vocal band, plus pauses between phrases | High |
| BGM present | Loud tonal sound between vocal phrases, with harmonic share above 0.62; harmonic continuity without vocals; or a clear beat period. A single sustained pitch, including a test tone, beep, or harmonic electrical hum with background noise, is `steady_tone`, not music | High |
| BPM | Autocorrelation of the percussive onset envelope, with half/double-tempo candidates. Sustained pads without appreciable percussion, or weak percussion with weak periodicity, receive no BPM and a "no clear beat" result | High: salted-egg sample 110.0 versus labeled 110.15 |
| Key | Chroma and Krumhansl key profiles | Medium-high: both labeled samples matched D major |
| Section changes | Novelty peaks in chroma and loudness | Medium |
| Sound effects | Strong off-beat transients outside vocal sections, with a higher threshold over BGM and actual percussive energy. Compression noise on sustained tones and truncation in the last 0.1 s do not count | **Low:** measured signal-only precision about 0.2 in voice+BGM mixes; quiet effects are usually missed. Prefer VLM-heard effects |
| TTS versus human | VLM judgment | Not established by these signal measurements |
| Male/female voice cue | Median fundamental frequency: below 150 Hz leans male, above 200 Hz leans female | Medium; a cue, not a reliable identity classification |
| Beat-aligned editing | Fraction of cuts on beats compared with random alignment | Medium-high |

## Separate the tracks

By default, `decompose` separates audio under `stems/`. Use `rea-video stems /path/to/video.mp4` to run separation alone.

| File | Contents |
|---|---|
| `original.wav` | Full source mix |
| `vocals.wav` | Dry narration, speech, or singing; keyboard clicks, dings, and other transients may also leak here |
| `music.wav` | Music, with detected effects removed at their positions |
| `voice_S1.wav`, `voice_S2.wav`, … | With at least two speakers, a source-length track retaining only each speaker's turns |

The separator is UVR MDX-Net Inst HQ 3, an ONNX model that can run on CPU. First use downloads about 67 MB from GitHub into `~/.cache/rea-video/models`, relocated by `REA_VIDEO_MODELS`. The project's measured TTS+Suno separation SDR is about 19.7 dB, with pure-BGM leakage into the vocal track at −42 dB and runtime about 0.6 times the source duration on four cores. These figures describe that test setup.

**Listen directly to `vocals.wav` and `music.wav`.** Separating the mix makes it easier to distinguish singing from speech, judge TTS, hear vocals in the backing music, and detect an abruptly cut ending.

### Speakers

With `rea-video[asr]` installed, decomposition assigns speaker turns on the dry vocal track. `breakdown.json.speakers` contains:

- `speakers`: voices `S1`, `S2`, and so on, ordered by first appearance, with seconds, share, fundamental frequency, and a male/female-voice cue. Brief appearances are marked `minor`.
- `turns`: start/end times and speaker; `overlaps`: simultaneous speaking.
- A `speaker` on each `speech.lines` entry. When VLM character information exists, names are aligned to voices by time.

Similar voices may merge, and one person changing delivery may split into two speakers. Listen to each track when the count matters. Use `--no-speakers` to skip this step.

## Source: AI-generated or an existing recording?

The one-line conclusion is stored in `sound_sources.summary_zh`; the stable key is retained in English reports. It summarizes video type → voice/music/effects source.

| Video format | Voice | Music | Effects |
|---|---|---|---|
| Music video/song | Singing from the song | Leans AI-generated, such as Suno | Effects library |
| AI video with native audio | Video model | Music added in post | Video model |
| Live action | Production sound or human voice-over | Existing music | Production sound |
| Narration/talking head plus music | TTS or human voice-over | Leans existing library, though AI workflows often use Suno backing tracks | Effects library |
| Music only | None | Existing library | Effects library |

These are starting hypotheses. `sound_sources.music`, `voice`, and `sfx` expose `source`, `leaning`, `probs`, `evidence`, and `how_to_confirm`.

### Step 1: use the video format as a prior

| Format | Detection | Music-source prior |
|---|---|---|
| AI music video, with a sung song throughout | VLM `format=MV`, or deterministic music coverage above 85% **and singing** on the separated vocal track: `voice.style=singing` or `rap_or_rhythmic` | AI-generated 60%; reduced to 45% without a VLM |
| Ordinary background music, with speech or no vocals | `voice.style=speech`, or no vocals | Existing library 60% |

Determine singing versus speech from the **dry vocal stem** using two signals:

- `sustained_note_ratio`: a sung pitch can persist for at least 160 ms; above 0.3 supports singing. Project examples: TTS narration 0.14–0.15, rap 0.24, because rap need not sustain notes.
- `chorus_repeat_share`: a four-second vocal melody recurs at least six seconds later; above 0.1 supports a song, including rap. Project examples: AI rap MV 0.26, TTS narration 0.00. A short excerpt with no repeated chorus defeats this signal.

### Step 2: update with evidence

| Evidence | Supports | Weight |
|---|---|---|
| Lyrics mention this video's characters, product, or plot: `lyrics_match_content` | Customized AI-generated song | Strong |
| VLM recognizes a song: `song_guess` | Known song | Strong |
| Platform music metadata names a specific track: `--meta` | Existing recording | Strong |
| Platform labels it the creator's original sound | Not a platform-library selection; in an AI MV, often an AI song | Medium |
| Music cuts off at full level at the end | An excerpt from an existing recording | Weak |
| Music and video end together | Custom generation or editing to length; either is possible | Very weak |
| AIGC metadata | The video declares some AI content | Very weak for the music itself |

If the top probability is below 45%, report "unconfirmed" alongside `leaning`.

### Known pitfall to explain

**Ordinary videos made in AI workflows often use Suno BGM too.** The project's monkey_wine, salted-egg, and bird-nest samples are examples. The ordinary-music/library prior can be wrong here, and listening or signal features cannot reliably distinguish Suno instrumentals from library instrumentals.

Write "leaning library; unconfirmed" and suggest:

1. Inspect the original Douyin/Xiaohongshu page's music tag, preferably supplied through `--meta`.
2. Try a music-identification service such as Qishui Music, QQ Music, or ACRCloud. A match supports an existing recording; failure to match does not prove AI because obscure library tracks are often unmatched.
3. Listen for clues such as indistinct sung articulation, metallic/blurred high frequencies, lyrics tightly tied to the imagery, unchanging instrumental structure, abrupt endings, or stitched loops. Treat these as clues, not proof.

### Voice and effect sources

- **Voice:** TTS, native AI-video speech, or human recording. Noise-floor changes at cuts, `per_clip_audio.resets_at_cuts`, indicate audio attached to each clip. That can be native video-model audio, such as audio-enabled Veo or Seedance, **or** live-action production sound.
- **Effects:** often an existing library, such as Mixkit or Aigei. Native AI-video effects also follow the clip. Deterministic analysis provides a leaning; use audio-capable VLM review for the effects list.

## Review procedure

1. Inspect vocal/music bars and cut lines in `audio.png`.
2. For a doubtful effect, use `rea-video tiles` to inspect the corresponding text entrance, transition, or action.
3. If the VLM returns `source_guess=popular_song` or platform metadata names a track, state that licensing or replacement is needed in the remake plan.
4. Follow the source-evidence procedure above; do not call ordinary backing music a confirmed library track.

## Remake

- **Voice:** capsule-cinema's DoubaoTTSTool/UniversalTTSTool or MiniMax cloning. Use duration-controlled TTS when it must fit the source time window.
- **BGM:** choose Suno through UniversalMusicGenerationTool, or a library track, by BPM, key, and mood. Align section changes with shots.
- **Effects:** place them at measured times; align pitched effects with the BGM key. capsule-cinema's plush recipe `sfx.py`/`cues.py` demonstrates this approach.

