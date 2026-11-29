# Capability matrix (generated; do not edit by hand)

[中文](MATRIX.md) · [How to read the map](README.en.md)

Generated from the shared `rea_video/capabilities/` data with `python3 scripts/validate_capabilities.py --matrix`.
Confidence: ● high, ◐ medium, ○ low. Shut-down models are excluded from available-model lists; their status remains in the inventory.
Blank cells mean unspecified, not zero. Conditional commercial use requires checking the recorded license and its source.

| Primitive | Name | Available models |
|---|---|---|
| `analyze.video_understanding` | Video understanding | ◐ `doubao-seed-2.0-pro`, ◐ `gemini-3.1-pro`, ◐ `gemini-3.5-flash`, ◐ `pegasus-1.5`, ◐ `qwen3.5-397b-a17b` |
| `analyze.shot_boundary` | Shot-boundary detection | ● `pyscenedetect`, ● `transnetv2` |
| `analyze.asr_word_align` | Speech recognition and word alignment | ◐ `funasr-sensevoice`, ● `whisperx` |
| `analyze.ocr_text_track` | On-screen text recognition and tracking | ● `paddleocr` |
| `analyze.segmentation` | Segmentation and tracking | ◐ `sam-video` |
| `analyze.matting` | Video matting (alpha) | ◐ `matanyone-2`, ◐ `robust-video-matting`, ◐ `volcengine-matting` |
| `analyze.camera_motion` | Camera-motion recovery | ◐ `megasam` |
| `analyze.audio_separation` | Audio stem separation | ● `demucs` |
| `analyze.beat_tempo` | Beat and section analysis | ◐ `librosa-madmom` |
| `analyze.depth_video` | Video depth estimation | ◐ `video-depth-anything` |
| `analyze.pose_track` | Human pose tracking | ◐ `dwpose` |
| `analyze.body_mocap` | Monocular video motion capture | ◐ `rokoko-vision` |
| `analyze.image_layer_decompose` | Single-frame layer decomposition | ◐ `seedream-5.0`, ◐ `seedream-5.5` |
| `image.t2i` | Text-to-image generation | ◐ `flux-3`, ◐ `flux-3-klein`, ● `gpt-image-2.5`, ◐ `gpt-image-2.6`, ◐ `grok-imagine-image-2.0`, ○ `ideogram-4.5`, ◐ `kling-o3-image`, ◐ `mai-image-2.6`, ○ `midjourney-v8.2`, ◐ `minimax-h3-image`, ◐ `nano-banana-2-lite`, ◐ `nano-banana-2.1`, ◐ `qwen-image-2.1`, ◐ `qwen-image-3.0`, ◐ `qwen-image-3.0-pro`, ◐ `seedream-5.0`, ◐ `seedream-5.5` |
| `image.edit_multi_ref` | Multi-reference image editing and composition | ◐ `flux-3`, ◐ `flux-3-klein`, ● `gpt-image-2.5`, ◐ `gpt-image-2.6`, ◐ `grok-imagine-image-2.0`, ○ `ideogram-4.5`, ◐ `kling-o3-image`, ◐ `mai-image-2.6`, ○ `midjourney-v8.2`, ◐ `minimax-h3-image`, ◐ `nano-banana-2.1`, ◐ `qwen-image-2.1`, ◐ `qwen-image-3.0`, ◐ `qwen-image-3.0-pro`, ◐ `seedream-5.0`, ◐ `seedream-5.5` |
| `image.text_render` | Text rendering inside images | ◐ `flux-3`, ● `gpt-image-2.5`, ◐ `gpt-image-2.6`, ○ `ideogram-4.5`, ◐ `mai-image-2.6`, ◐ `minimax-h3-image`, ◐ `nano-banana-2.1`, ◐ `qwen-image-2.1`, ◐ `qwen-image-3.0`, ◐ `qwen-image-3.0-pro`, ◐ `seedream-5.0`, ◐ `seedream-5.5` |
| `image.storyboard_series` | Storyboard image sequences | ◐ `kling-o3-image`, ◐ `seedream-5.0` |
| `image.tryon` | Virtual try-on | ◐ `fashn-tryon-max`, ◐ `fashn-v1.6`, ◐ `kling-kolors-tryon`, ◐ `kling-virtual-tryon-3`, ◐ `qwen-image-2.1` |
| `video.t2v` | Text-to-video generation | ◐ `flux-3-video`, ○ `flux-3-video-max`, ◐ `gemini-omni-flash`, ◐ `grok-imagine-video-1.5`, ○ `grok-imagine-video-1.5-lite`, ◐ `hailuo-2.3`, ○ `happyhorse-1.0`, ◐ `heygen-video-1`, ◐ `hunyuanvideo-1.5`, ◐ `kling-3.0`, ◐ `kling-4.0`, ◐ `kling-4.0-flash`, ◐ `kling-o3`, ◐ `ltx-2.5`, ○ `luma-ray3.2`, ● `minimax-h3`, ◐ `minimax-h3-max`, ○ `p-video-2-pro`, ◐ `pika-h3-flex`, ◐ `pixverse-v6`, ◐ `runway-gen-4.5`, ◐ `seedance-2.0`, ● `seedance-2.5`, ○ `seedance-2.5-flash`, ○ `skyreels-v4`, ○ `utopai-x`, ◐ `veo-3.1`, ◐ `vidu-q3`, ● `wan-2.2`, ◐ `wan-3.0` |
| `video.i2v_first_frame` | Image-to-video generation from a first frame | ◐ `flux-3-video`, ○ `flux-3-video-max`, ◐ `gemini-omni-flash`, ◐ `grok-imagine-video-1.5`, ○ `grok-imagine-video-1.5-lite`, ◐ `hailuo-2.3`, ○ `happyhorse-1.0`, ◐ `heygen-video-1`, ◐ `hunyuanvideo-1.5`, ◐ `kling-3.0`, ◐ `kling-4.0`, ◐ `kling-4.0-flash`, ◐ `kling-o3`, ◐ `ltx-2.5`, ○ `luma-ray3.2`, ● `minimax-h3`, ◐ `minimax-h3-max`, ○ `p-video-2-pro`, ◐ `pika-h3-flex`, ◐ `pixverse-v6`, ◐ `runway-gen-4.5`, ◐ `seedance-2.0`, ● `seedance-2.5`, ○ `seedance-2.5-flash`, ○ `skyreels-v4`, ◐ `veo-3.1`, ◐ `vidu-q3`, ◐ `vidu-q4-preview`, ● `wan-2.2`, ◐ `wan-3.0`, ◐ `wan-vace` |
| `video.i2v_first_last` | First/last-frame video generation | ◐ `flux-3-video`, ○ `flux-3-video-max`, ◐ `gemini-omni-flash`, ◐ `grok-imagine-video-1.5`, ◐ `heygen-video-1`, ◐ `kling-3.0`, ◐ `kling-4.0`, ◐ `kling-o3`, ● `minimax-h3`, ◐ `minimax-h3-max`, ○ `p-video-2-pro`, ◐ `pika-h3-flex`, ◐ `pixverse-v6`, ◐ `seedance-2.0`, ● `seedance-2.5`, ○ `seedance-2.5-flash`, ◐ `veo-3.1`, ◐ `vidu-q3`, ◐ `wan-3.0` |
| `video.keyframes` | Multiple-keyframe control | ◐ `flux-3-video`, ○ `flux-3-video-max`, ◐ `grok-imagine-video-1.5`, ◐ `kling-4.0`, ◐ `runway-gen-4.5` |
| `video.multi_reference` | Multi-reference video generation with subject consistency | ◐ `gemini-omni-flash`, ◐ `grok-imagine-video-1.5`, ○ `happyhorse-1.0`, ◐ `heygen-video-1`, ◐ `kling-3.0`, ◐ `kling-4.0`, ◐ `kling-4.0-flash`, ◐ `kling-o3`, ● `minimax-h3`, ◐ `minimax-h3-max`, ◐ `pika-h3-flex`, ◐ `pixverse-v6`, ◐ `seedance-2.0`, ● `seedance-2.5`, ○ `seedance-2.5-flash`, ◐ `veo-3.1`, ◐ `vidu-q3`, ◐ `vidu-q4-preview`, ◐ `wan-3.0` |
| `video.reference_video` | Reference-video generation: motion, camera, and effect transfer | ◐ `gemini-omni-flash`, ◐ `heygen-video-1`, ◐ `kling-4.0`, ◐ `kling-4.0-flash`, ◐ `kling-o3`, ● `minimax-h3`, ◐ `minimax-h3-max`, ◐ `pika-h3-flex`, ◐ `pixverse-v6`, ◐ `seedance-2.0`, ● `seedance-2.5`, ○ `seedance-2.5-flash`, ○ `skyreels-v4`, ◐ `wan-3.0` |
| `video.reference_audio` | Reference-audio generation | ◐ `grok-imagine-video-1.5`, ◐ `heygen-video-1`, ◐ `kling-4.0-flash`, ◐ `ltx-2.5`, ● `minimax-h3`, ◐ `minimax-h3-max`, ◐ `pika-h3-flex`, ◐ `seedance-2.0`, ● `seedance-2.5`, ○ `seedance-2.5-flash`, ◐ `vidu-q4-preview`, ◐ `wan-3.0` |
| `video.multi_shot` | Multiple shots in one generation | ◐ `flux-3-video`, ◐ `gemini-omni-flash`, ◐ `kling-3.0`, ◐ `kling-4.0`, ◐ `kling-4.0-flash`, ◐ `kling-o3`, ◐ `ltx-2.5`, ● `minimax-h3`, ◐ `pika-h3-flex`, ◐ `pixverse-v6`, ◐ `seedance-2.0`, ● `seedance-2.5`, ◐ `veo-3.1`, ◐ `vidu-q3`, ◐ `vidu-q4-preview`, ◐ `wan-3.0` |
| `video.extend` | Video continuation and extension | ◐ `flux-3-video`, ◐ `gemini-omni-flash`, ● `seedance-2.5`, ◐ `veo-3.1` |
| `video.edit_v2v` | Video editing with motion preserved | ◐ `flux-3-video`, ◐ `gemini-omni-flash`, ○ `happyhorse-1.0`, ○ `higgsfield-genjutsu`, ◐ `kling-4.0`, ◐ `kling-o3`, ◐ `ltx-2.5`, ○ `luma-ray3.2`, ◐ `pika-h3-flex`, ○ `runway-aleph-2`, ◐ `runway-gen-4.5`, ◐ `seedance-2.0`, ● `seedance-2.5`, ○ `skyreels-v4`, ◐ `viggle-animate`, ◐ `wan-2.2-animate`, ○ `wan-2.7-edit`, ◐ `wan-vace` |
| `video.camera_control` | Camera movement and lens-parameter control | ◐ `gemini-omni-flash`, ◐ `kling-3.0`, ◐ `kling-4.0`, ◐ `pixverse-v6`, ○ `runway-aleph-2`, ◐ `runway-gen-4.5`, ● `seedance-2.5` |
| `video.native_audio` | Joint audio/video generation | ◐ `flux-3-video`, ○ `flux-3-video-max`, ◐ `gemini-omni-flash`, ◐ `grok-imagine-video-1.5`, ○ `grok-imagine-video-1.5-lite`, ◐ `heygen-video-1`, ◐ `kling-3.0`, ◐ `kling-4.0`, ◐ `kling-4.0-flash`, ◐ `kling-o3`, ◐ `ltx-2.5`, ● `minimax-h3`, ◐ `minimax-h3-max`, ○ `p-video-2-pro`, ◐ `pika-h3-flex`, ◐ `pixverse-v6`, ◐ `seedance-2.0`, ● `seedance-2.5`, ○ `seedance-2.5-flash`, ○ `skyreels-v4`, ○ `utopai-x`, ◐ `veo-3.1`, ◐ `vidu-q3`, ◐ `vidu-q4-preview`, ◐ `wan-3.0` |
| `video.control_video` | Control-video-driven generation | ◐ `wan-vace` |
| `motion.transfer` | Motion transfer | ○ `dreamactor-m2.0`, ○ `higgsfield-genjutsu`, ◐ `kling-motion-control`, ◐ `runway-gen-4.5`, ◐ `viggle-animate`, ◐ `viggle-v4`, ◐ `wan-2.2-animate`, ◐ `wan-animate-2` |
| `avatar.audio_driven` | Audio-driven avatars | ○ `creatify-aurora`, ○ `hedra-omnia`, ◐ `heygen-avatar-v`, ◐ `kling-avatar-v2`, ◐ `longcat-video-avatar-1.5`, ◐ `ltx-2.3-lipsync`, ◐ `ltx-2.5`, ◐ `mirage-avatar-x`, ◐ `omnihuman-2.0`, ◐ `sync-3`, ◐ `synthesia-express-3`, ○ `veed-fabric-1.0` |
| `lipsync.redub` | Lip-sync redubbing | ◐ `heygen-avatar-v`, ◐ `sync-3`, ◐ `sync-react-1` |
| `threed.image_to_3d` | Image-to-3D generation | ◐ `hunyuan-3d`, ◐ `rodin-gen-2.5`, ◐ `tripo-p1` |
| `audio.tts` | Speech synthesis | ◐ `cosyvoice-3`, ○ `doubao-tts`, ● `elevenlabs-v3`, ◐ `heygen-avatar-v`, ● `indextts-2`, ● `minimax-speech-2.8`, ◐ `mirage-avatar-x`, ◐ `qwen3-tts`, ◐ `sync-3`, ◐ `synthesia-express-3` |
| `audio.voice_clone` | Voice cloning | ◐ `cosyvoice-3`, ○ `doubao-tts`, ● `elevenlabs-v3`, ◐ `heygen-avatar-v`, ● `indextts-2`, ● `minimax-speech-2.8`, ◐ `mirage-avatar-x`, ◐ `qwen3-tts` |
| `audio.tts_duration_control` | Duration-controlled speech | ● `indextts-2` |
| `audio.music_gen` | Music generation | ◐ `lyria-3-pro`, ◐ `minimax-music-2.5`, ◐ `suno-v5.5` |
| `audio.sfx_gen` | Text-to-sound-effect generation | ◐ `elevenlabs-sfx` |
| `audio.v2a_foley` | Video-to-audio Foley generation | ● `hunyuanvideo-foley`, ● `mmaudio` |
| `render.code_graphics` | Code-rendered motion graphics | ◐ `html-gsap-playwright`, ● `motion-canvas`, ● `remotion` |
| `render.web_capture` | Webpage and interface capture | ◐ `html-gsap-playwright` |
| `render.3d_scene` | 3D scene rendering | ● `blender` |
| `render.compose` | Composition and encoding | ● `ffmpeg`, ● `remotion` |
| `post.upscale` | Video upscaling | ◐ `flashvsr`, ◐ `real-esrgan`, ◐ `seedvr2`, ◐ `topaz-video` |
| `post.frame_interp` | Frame interpolation | ● `rife`, ◐ `topaz-video` |

## Model inventory

| Model | Vendor | Category | Status | Maximum duration (s) | Native audio | Commercial use | Verification basis |
|---|---|---|---|---|---|---|---|
| Demucs (htdemucs) | Meta (open source) | analysis | ga |  |  | Yes | knowledge 2026-10-29 |
| Doubao Seed 2.0 Pro | ByteDance | analysis | ga |  |  | Yes | third-party 2026-10-29 |
| DWPose | IDEA Research (open source) | analysis | ga |  |  | Yes | knowledge 2026-11-14 |
| FunASR / SenseVoice | Alibaba (open source) | analysis | ga |  |  | Conditional | knowledge 2026-10-29 |
| Gemini 3.1 Pro | Google | analysis | ga | 10800 |  | Yes | third-party 2026-10-29 |
| Gemini 3.5 Flash | Google | analysis | ga | 10800 |  | Yes | third-party 2026-10-29 |
| librosa / madmom | Open source | analysis | ga |  |  | Yes | knowledge 2026-10-29 |
| MatAnyone 2 | Academic open source | analysis | ga |  |  | Conditional | third-party 2026-10-29 |
| MegaSaM | Academic open source (CVPR 2025) | analysis | ga |  |  | Conditional | vendor 2026-10-29 |
| PaddleOCR | Baidu (open source) | analysis | ga |  |  | Yes | knowledge 2026-10-29 |
| Twelve Labs Pegasus 1.5 | Twelve Labs | analysis | ga | 7200 |  | Yes | third-party 2026-10-29 |
| PySceneDetect | Open source | analysis | ga |  |  | Yes | knowledge 2026-10-29 |
| Qwen3.5 397B-A17B (open source) | Alibaba | analysis | ga |  |  | Conditional | third-party 2026-10-29 |
| RobustVideoMatting (RVM) | Open source | analysis | ga |  |  | Conditional | knowledge 2026-10-29 |
| Rokoko Vision 3.0 | Rokoko | analysis | ga |  |  | Conditional | vendor 2026-11-14 |
| SAM family (SAM 2 / SAM 3) | Meta (open source) | analysis | ga |  |  | Conditional | knowledge 2026-10-29 |
| TransNetV2 | Open source | analysis | ga |  |  | Yes | knowledge 2026-10-29 |
| Video Depth Anything | ByteDance (open source) | analysis | ga |  |  | Conditional | third-party 2026-11-14 |
| Volcengine portrait video matting | ByteDance | analysis | ga |  |  | Yes | third-party 2026-10-29 |
| WhisperX | Open source | analysis | ga |  |  | Yes | knowledge 2026-10-29 |
| CosyVoice 3 (open source) / Bailian CosyVoice v3.5 | Alibaba | audio | ga |  |  | Conditional | third-party 2026-10-29 |
| Doubao speech synthesis / voice cloning (Volcengine) | ByteDance | audio | ga |  |  | Yes | third-party 2026-10-29 |
| ElevenLabs Sound Effects | ElevenLabs | audio | ga | 30 |  | Yes | third-party 2026-10-29 |
| ElevenLabs Eleven v3 | ElevenLabs | audio | ga |  |  | Yes | third-party 2026-10-29 |
| HunyuanVideo-Foley | Tencent | audio | ga |  |  | Conditional | third-party 2026-10-29 |
| IndexTTS2 / IndexTTS 2.5 (open source, Bilibili) | Bilibili | audio | ga |  |  | Conditional | vendor 2026-10-29 |
| Lyria 3 Pro | Google | audio | ga | 180 |  | Yes | third-party 2026-10-29 |
| MiniMax Music 2.5 | MiniMax | audio | ga | 240 |  | Yes | third-party 2026-10-29 |
| MiniMax Speech 2.8 (Turbo / HD) | MiniMax | audio | ga |  |  | Yes | user 2026-10-29 |
| MMAudio | Academic open source | audio | ga | 8 |  | No | third-party 2026-10-29 |
| Qwen3-TTS (open-source 1.7B / 0.6B) | Alibaba | audio | ga |  |  | Yes | third-party 2026-10-29 |
| Suno v5.5 | Suno | audio | ga |  |  | Conditional | third-party 2026-10-29 |
| Creatify Aurora | Creatify | character | ga |  |  | Conditional | third-party 2026-11-12 |
| DreamActor M2.0 | ByteDance | character | ga |  |  | Yes | vendor 2026-11-12 |
| FASHN Try-On Max | FASHN | character | ga |  |  | Yes | vendor 2026-11-12 |
| FASHN Virtual Try-On v1.6 | FASHN | character | ga |  |  | Yes | third-party 2026-10-29 |
| Hedra Omnia (Alpha) | Hedra | character | preview | 8 |  | Conditional | vendor 2026-11-12 |
| HeyGen Avatar V | HeyGen | character | ga |  |  | Yes | vendor 2026-11-12 |
| Kling Avatar v2 | Kuaishou | character | ga |  |  | Yes | third-party 2026-10-29 |
| Kling Kolors Virtual Try-On v1.5 | Kuaishou | character | ga |  |  | Yes | third-party 2026-10-29 |
| Kling Motion Control (2.6 / 3.0) | Kuaishou | character | ga |  |  | Yes | third-party 2026-10-29 |
| Kling Virtual Try-On 3.0 | Kuaishou | character | ga |  |  | Yes | vendor 2026-11-12 |
| LongCat-Video-Avatar-1.5 | Meituan LongCat | character | ga |  |  | Yes | vendor 2026-11-12 |
| LTX 2.3 Lipsync | Lightricks | character | ga |  |  | Conditional | third-party 2026-10-29 |
| Mirage Avatar X (formerly Captions) | Mirage | character | ga |  |  | Conditional | vendor 2026-11-12 |
| OmniHuman 2.0 | ByteDance | character | ga |  |  | Yes | vendor 2026-11-12 |
| Sync 3 (Sync Labs) | Sync Labs | character | ga |  |  | Yes | vendor 2026-11-12 |
| sync react-1 | Sync Labs | character | ga |  |  | Yes | vendor 2026-11-12 |
| Synthesia Express-3 | Synthesia | character | ga |  |  | Yes | vendor 2026-11-12 |
| VEED Fabric 1.0 (including Fast) | VEED | character | ga |  |  | Conditional | third-party 2026-11-12 |
| Viggle-Animate | Viggle | character | ga |  |  | Conditional | vendor 2026-11-12 |
| Viggle V4 | Viggle | character | ga |  |  | Conditional | vendor 2026-11-12 |
| Wan 2.2 Animate (including animate-mix character replacement) | Alibaba | character | ga |  |  | Yes | third-party 2026-10-29 |
| Wan-Animate-2 | Alibaba | character | ga |  |  | Yes | vendor 2026-11-12 |
| FLUX 3 Image | Black Forest Labs | image | ga |  |  | Yes | vendor 2026-11-12 |
| FLUX 3 Image Klein | Black Forest Labs | image | ga |  |  | Conditional | vendor 2026-11-12 |
| GPT Image 2.5 | OpenAI | image | ga |  |  | Yes | user 2026-10-29 |
| GPT Image 2.6 (Sunburst / Flare) | OpenAI | image | ga |  |  | Yes | vendor 2026-11-12 |
| Grok Imagine Image 2.0 | xAI | image | ga |  |  | Yes | vendor 2026-11-12 |
| Ideogram 4.5 | Ideogram | image | ga |  |  | Conditional | third-party 2026-11-12 |
| Kling Image 3.0 / 3.0 Omni (O3 Image) | Kuaishou | image | ga |  |  | Yes | vendor 2026-11-12 |
| MAI-Image-2.6 (including Flash) | Microsoft AI | image | ga |  |  | Yes | vendor 2026-11-12 |
| Midjourney V8.2 | Midjourney | image | ga |  |  | Conditional | third-party 2026-11-12 |
| MiniMax H3 Image (including Highspeed) | MiniMax | image | ga |  |  | Conditional | vendor 2026-11-12 |
| Nano Banana 2 Lite (Gemini 3.1 Flash Lite Image) | Google | image | ga |  |  | Yes | vendor 2026-11-12 |
| Nano Banana 2.1 | Google | image | ga |  |  | Yes | vendor 2026-11-12 |
| Qwen Image 2.1 (open-source 7B, including Pro / Turbo API) | Alibaba | image | ga |  |  | Conditional | vendor 2026-11-12 |
| Qwen Image 3.0 | Alibaba | image | ga |  |  | Yes | vendor 2026-11-12 |
| Qwen Image 3.0 Pro | Alibaba | image | ga |  |  | Yes | third-party 2026-10-29 |
| Seedream 5.0 (Lite / Pro / Flash) | ByteDance Seed | image | ga |  |  | Yes | vendor 2026-11-12 |
| Seedream 5.5 | ByteDance Seed | image | ga |  |  | Yes | vendor 2026-11-12 |
| FlashVSR | Academic open source | post | ga |  |  | Conditional | third-party 2026-10-29 |
| Real-ESRGAN | Open source | post | ga |  |  | Yes | third-party 2026-10-29 |
| RIFE | Open source | post | ga |  |  | Yes | knowledge 2026-10-29 |
| SeedVR2 | ByteDance Seed (open source) | post | ga |  |  | Conditional | third-party 2026-10-29 |
| Topaz Video (including the Starlight family) | Topaz Labs | post | ga |  |  | Yes | third-party 2026-10-29 |
| Blender | Open source | render | ga |  |  | Yes | knowledge 2026-10-29 |
| FFmpeg | Open source | render | ga |  |  | Yes | knowledge 2026-10-29 |
| HTML + GSAP + Playwright capture | Open-source tool combination | render | ga |  |  | Yes | knowledge 2026-10-29 |
| Motion Canvas | Open source | render | ga |  |  | Yes | knowledge 2026-10-29 |
| Remotion | Remotion (open source; commercial use requires a license) | render | ga |  |  | Conditional | knowledge 2026-10-29 |
| Hunyuan 3D (3.x) | Tencent | threed | ga |  |  | Yes | third-party 2026-10-29 |
| Rodin Gen-2.5 | Hyper3D / Deemos | threed | ga |  |  | Yes | third-party 2026-10-29 |
| Tripo P1 | Tripo | threed | ga |  |  | Yes | third-party 2026-10-29 |
| FLUX 3 Video | Black Forest Labs | video | ga | 20 | Yes | Conditional | vendor 2026-11-12 |
| FLUX 3 Max (video) | Black Forest Labs | video | ga | 20 | Yes | Conditional | vendor 2026-11-12 |
| Gemini Omni Flash | Google | video | ga | 15 | Yes | Yes | vendor 2026-11-12 |
| Grok Imagine Video 1.5 | xAI | video | ga | 15 | Yes | Conditional | vendor 2026-11-12 |
| Grok Imagine Video 1.5 Lite | xAI | video | ga | 15 | Yes | Conditional | vendor 2026-11-12 |
| Hailuo 2.3 / 2.3 Fast | MiniMax | video | ga | 10 | No | Yes | third-party 2026-10-29 |
| HappyHorse 1.0 | Alibaba | video | ga |  |  | Conditional | third-party 2026-11-12 |
| HeyGen Video 1 | HeyGen | video | ga | 30 | Yes | Conditional | vendor 2026-11-12 |
| Higgsfield Genjutsu (including Lite) | Higgsfield | video | ga |  |  | Conditional | vendor 2026-11-12 |
| HunyuanVideo 1.5 (open source) | Tencent | video | ga |  |  | Conditional | third-party 2026-10-29 |
| Kling 3.0 (including Turbo) | Kuaishou | video | ga | 15 | Yes | Yes | third-party 2026-10-29 |
| Kling 4.0 | Kuaishou | video | ga | 30 | Yes | Yes | vendor 2026-11-12 |
| Kling 4.0 Flash | Kuaishou | video | ga | 20 | Yes | Yes | vendor 2026-11-12 |
| Kling O3 (Omni) | Kuaishou | video | ga | 15 | Yes | Yes | vendor 2026-11-22 |
| LTX-2.5 (open source) | Lightricks | video | ga |  | Yes | Conditional | third-party 2026-11-12 |
| Luma Ray3.2 / Modify | Luma AI | video | ga | 10 | No | Yes | vendor 2026-11-12 |
| MiniMax H3 / H3 Max | MiniMax | video | ga | 15 | Yes | Conditional | vendor 2026-11-22 |
| MiniMax H3 Max | MiniMax | video | ga | 15 | Yes | Conditional | vendor 2026-11-12 |
| P-Video-2-Pro | Pruna AI | video | ga | 15 | Yes | Conditional | third-party 2026-11-12 |
| Pika H3 Flex | Pika | video | ga | 15 | Yes | Conditional | vendor 2026-11-12 |
| PixVerse V6 | PixVerse | video | ga | 15 | Yes | Yes | third-party 2026-10-29 |
| Runway Aleph 2 | Runway | video | ga |  |  | Yes | vendor 2026-11-12 |
| Runway Gen-4.5 (including Act-Two) | Runway | video | ga | 10 | No | Yes | third-party 2026-10-29 |
| Seedance 2.0 (including Mini / Fast) | ByteDance Seed | video | ga | 15 | Yes | Yes | third-party 2026-11-11 |
| Seedance 2.5 | ByteDance Seed | video | ga | 30 | Yes | Yes | vendor 2026-11-11 |
| Seedance 2.5 Flash | ByteDance Seed | video | preview |  | Yes | Conditional | third-party 2026-11-12 |
| SkyReels V4 | Kunlun Skywork | video | ga |  |  | Conditional | third-party 2026-11-12 |
| Sora 2 / Sora 2 Pro | OpenAI | video | shutdown | 20 |  | No | third-party 2026-10-29 |
| Utopai X | Utopai Studios | video | ga |  |  | Conditional | vendor 2026-11-12 |
| Veo 3.1 (including Lite) | Google | video | ga | 8 | Yes | Yes | third-party 2026-10-29 |
| Vidu Q3 | Shengshu | video | ga | 16 | Yes | Yes | vendor 2026-10-29 |
| Vidu Q4 Preview | Shengshu | video | preview | 16 | Yes | Conditional | vendor 2026-11-12 |
| Wan 2.2 (open source, including TI2V-5B) | Alibaba | video | ga |  | No | Yes | third-party 2026-10-29 |
| Wan 2.7 video editing | Alibaba | video | ga |  |  | Yes | third-party 2026-10-29 |
| Wan 3.0 | Alibaba | video | ga | 30 | Yes | Yes | vendor 2026-11-12 |
| Wan VACE (Wan 2.1 VACE / Wan2.2-VACE-Fun) | Alibaba | video | ga |  | No | Yes | third-party 2026-11-14 |

## Primitive reference

Probe descriptions are proposed measurements, not a claim that a probe was implemented or run.

### `analyze.video_understanding` — Video understanding

- Inputs: `video`, `audio`, `text`; output: `structured_text`.
- Use when: Understand shot intent, performance, style, and narrative structure; draft shot descriptions and prompts.
- Probe: Use manually annotated shots to measure description accuracy, temporal-location error, and accuracy on counting questions.

### `analyze.shot_boundary` — Shot-boundary detection

- Inputs: `video`; output: `timestamps`.
- Use when: The first step for every video.
- Verify with: `cut_alignment`.
- Probe: Cut F1 on a mixture of hard cuts, dissolves, and occlusion transitions.

### `analyze.asr_word_align` — Speech recognition and word alignment

- Inputs: `audio`; output: `transcript_with_word_times`.
- Use when: Videos with speech; provide word anchors for subtitles, narration, and timed edits.
- Probe: Character error rate and word-boundary error on mixed Chinese/English and dialect samples.

### `analyze.ocr_text_track` — On-screen text recognition and tracking

- Inputs: `video`; output: `text_tracks`.
- Use when: Recognize captions, titles, and UI text and track their appearance, disappearance, and movement for rebuilding code-rendered layers.
- Probe: Recognition and bounding-box accuracy for moving text, outlined text, and Chinese text on complex backgrounds.

### `analyze.segmentation` — Segmentation and tracking

- Inputs: `video`, `text`; output: `masks`.
- Use when: Separate subjects, products, and backgrounds and measure element trajectories.

### `analyze.matting` — Video matting (alpha)

- Inputs: `video`; output: `video_with_alpha`.
- Use when: Produce transparent foregrounds, such as a person over a new background or captions passing behind a person.

### `analyze.camera_motion` — Camera-motion recovery

- Inputs: `video`; output: `camera_trajectory`.
- Use when: Identify push/pull, pan/track, handheld motion, and 3D camera moves to guide generation or 3D rendering.

### `analyze.audio_separation` — Audio stem separation

- Inputs: `audio`; output: `stems`.
- Use when: Separate vocals, background music, and effects for independent analysis and replacement.

### `analyze.beat_tempo` — Beat and section analysis

- Inputs: `audio`; output: `beat_grid`.
- Use when: Music-synchronized videos; provide beat anchors for editing rhythm.

### `analyze.depth_video` — Video depth estimation

- Inputs: `video`; output: `video`.
- Use when: For dance, fight, or other action remakes, turn the source into a grayscale depth video that preserves motion, blocking, space, and camera movement without carrying over the original person's appearance or clothing.
- Verify with: `motion_trajectory_error`.
- Probe: Frame-to-frame flicker and missing limbs during fast turns, overlapping hands, and multi-person occlusion.

### `analyze.pose_track` — Human pose tracking

- Inputs: `video`; output: `keypoints`.
- Use when: Use pose rather than depth when the target character's proportions differ greatly from the dancer, such as chibi characters, animals, or cartoons, to avoid transferring the original body shape.
- Verify with: `motion_trajectory_error`.

### `analyze.body_mocap` — Monocular video motion capture

- Inputs: `video`; output: `animation`.
- Use when: When motion needs a new viewpoint, reuse, or 3D editing, convert it to FBX/BVH, retarget it to an untextured model, and render again.
- Verify with: `motion_trajectory_error`.

### `analyze.image_layer_decompose` — Single-frame layer decomposition

- Inputs: `image`; output: `layered_images`.
- Use when: Split a frame into its background and transparent element layers to understand or replace the layout.

### `image.t2i` — Text-to-image generation

- Inputs: `text`; output: `image`.
- Use when: Generate keyframes, character designs, and B-roll stills.
- Verify with: `perceptual_similarity`.

### `image.edit_multi_ref` — Multi-reference image editing and composition

- Inputs: `image`, `text`; output: `image`.
- Use when: Combine product, character, and scene references into a first frame; change clothing or objects while preserving identity.
- Verify with: `identity_consistency`, `perceptual_similarity`.
- Probe: Appearance consistency of one product across 5 scenes.

### `image.text_render` — Text rendering inside images

- Inputs: `text`, `image`; output: `image`.
- Use when: Images containing text on signs, packaging, posters, or other physical objects, especially Chinese text.
- Verify with: `text_render_accuracy`.
- Probe: Rendering accuracy for 20 Chinese phrases, including rare characters, vertical text, and mixed layouts.

### `image.storyboard_series` — Storyboard image sequences

- Inputs: `text`, `image`; output: `images`.
- Use when: Produce several stylistically consistent storyboard keyframes for review in one operation.

### `image.tryon` — Virtual try-on

- Inputs: `image`; output: `image`.
- Use when: For apparel commerce, combine a person image and garment image into a dressed result before image-to-video generation.
- Verify with: `identity_consistency`.

### `video.t2v` — Text-to-video generation

- Inputs: `text`; output: `video`.
- Use when: Atmospheric establishing shots and B-roll without a specific subject.
- Verify with: `perceptual_similarity`.

### `video.i2v_first_frame` — Image-to-video generation from a first frame

- Inputs: `image`, `text`; output: `video`.
- Use when: Lock the first frame before adding motion when composition, product appearance, or character identity must be precise.
- Verify with: `perceptual_similarity`, `identity_consistency`.

### `video.i2v_first_last` — First/last-frame video generation

- Inputs: `image`, `image`, `text`; output: `video`.
- Use when: Shots with defined starting and ending states, outfit changes/transitions, or continuity from the preceding last frame.
- Verify with: `perceptual_similarity`, `identity_consistency`.

### `video.keyframes` — Multiple-keyframe control

- Inputs: `images`, `text`; output: `video`.
- Use when: Complex camera moves or sequences that must reach several intermediate states.
- Verify with: `perceptual_similarity`, `camera_path_error`.

### `video.multi_reference` — Multi-reference video generation with subject consistency

- Inputs: `images`, `text`; output: `video`.
- Use when: Keep the same character/product consistent across shots, including several subjects in one frame.
- Verify with: `identity_consistency`.
- Probe: Identity retention with 3 character references across 4 shots.

### `video.reference_video` — Reference-video generation: motion, camera, and effect transfer

- Inputs: `video`, `images`, `text`; output: `video`.
- Use when: When text and stills cannot adequately specify the source's temporal behavior, such as action rhythm, camera movement, or effect evolution.
- Verify with: `motion_trajectory_error`, `camera_path_error`.

### `video.reference_audio` — Reference-audio generation

- Inputs: `audio`, `images`, `text`; output: `video`.
- Use when: Make visuals follow supplied audio, including musical rhythm or a particular sound.
- Verify with: `beat_alignment`.

### `video.multi_shot` — Multiple shots in one generation

- Inputs: `text`, `images`; output: `video`.
- Use when: Generate consecutive shots of the same characters and scene together for consistency and natural transitions.
- Verify with: `cut_alignment`, `identity_consistency`.

### `video.extend` — Video continuation and extension

- Inputs: `video`, `text`; output: `video`.
- Use when: Continuous shots longer than the per-generation duration limit.

### `video.edit_v2v` — Video editing with motion preserved

- Inputs: `video`, `images`, `text`; output: `video`.
- Use when: Replace people, objects, style, background, or lighting in existing footage while preserving motion and timing.
- Verify with: `motion_trajectory_error`, `identity_consistency`.

### `video.camera_control` — Camera movement and lens-parameter control

- Inputs: `text`, `image`, `video`; output: `video`.
- Use when: Specify push/pull, pan/track, focal length, depth of field, or a new viewpoint for an existing shot.
- Verify with: `camera_path_error`.

### `video.native_audio` — Joint audio/video generation

- Inputs: `text`, `images`, `audio`; output: `video_with_audio`.
- Use when: Shots where dialogue or ambient sound is closely coupled to the visuals.
- Verify with: `lip_sync`, `speech_wer`.

### `video.control_video` — Control-video-driven generation

- Inputs: `video`, `image`, `text`; output: `video`.
- Use when: Use depth, pose, or line-art video to constrain motion and structure frame by frame, with a reference image defining character appearance for local open-source dance/fight workflows.
- Verify with: `motion_trajectory_error`, `identity_consistency`.

### `motion.transfer` — Motion transfer

- Inputs: `video`, `image`; output: `video`.
- Use when: Precisely transfer dance, outfit changes, gestures, or beat-synchronized actions to a new character.
- Verify with: `motion_trajectory_error`, `identity_consistency`.

### `avatar.audio_driven` — Audio-driven avatars

- Inputs: `image`, `audio`, `text`; output: `video`.
- Use when: Front-facing talking heads and long explanations.
- Verify with: `lip_sync`, `identity_consistency`.

### `lipsync.redub` — Lip-sync redubbing

- Inputs: `video`, `audio`; output: `video`.
- Use when: Change dialogue or language in an existing performance by changing only lip movement.
- Verify with: `lip_sync`.

### `threed.image_to_3d` — Image-to-3D generation

- Inputs: `images`; output: `mesh`.
- Use when: Maintain a product across viewpoints, create turntable shots, or provide an untextured 3D reference for a video model.
- Verify with: `identity_consistency`.

### `audio.tts` — Speech synthesis

- Inputs: `text`; output: `audio`.
- Verify with: `speech_wer`.

### `audio.voice_clone` — Voice cloning

- Inputs: `audio`, `text`; output: `audio`.
- Use when: Use your own or an authorized voice for narration or dialogue.
- Verify with: `speech_wer`.

### `audio.tts_duration_control` — Duration-controlled speech

- Inputs: `text`, `audio`; output: `audio`.
- Use when: Fit replacement speech into the original time window for lip sync or visual alignment.
- Verify with: `audio_duration_match`, `speech_wer`.

### `audio.music_gen` — Music generation

- Inputs: `text`, `audio`; output: `audio`.
- Use when: Create commercially usable music with tempo, mood, and structure similar to the reference.
- Verify with: `beat_alignment`.

### `audio.sfx_gen` — Text-to-sound-effect generation

- Inputs: `text`; output: `audio`.

### `audio.v2a_foley` — Video-to-audio Foley generation

- Inputs: `video`, `text`; output: `audio`.
- Use when: Automatically add action-synchronized sound effects to generated visuals.

### `render.code_graphics` — Code-rendered motion graphics

- Inputs: `code`, `data`; output: `video_with_alpha`.
- Use when: Text, UI, charts, motion graphics, and captions that must be 100% accurate and editable.
- Verify with: `ocr_text_match`, `layout_iou`, `timing_curve_error`, `pixel_similarity`.

### `render.web_capture` — Webpage and interface capture

- Inputs: `url`, `script`; output: `video`.
- Use when: Product demonstrations captured by directly driving a real or rebuilt interface.

### `render.3d_scene` — 3D scene rendering

- Inputs: `mesh`, `camera_trajectory`; output: `video`.
- Use when: Product turntables, precise camera movement, and untextured 3D references.

### `render.compose` — Composition and encoding

- Inputs: `video`, `audio`, `video_with_alpha`; output: `video`.
- Use when: Layer composition, transitions, audio mixing, and final encoding.

### `post.upscale` — Video upscaling

- Inputs: `video`; output: `video`.
- Use when: Upscale an approved low-resolution draft, such as 480p, to 1080p or 4K.

### `post.frame_interp` — Frame interpolation

- Inputs: `video`; output: `video`.
- Use when: Insufficient frame rate or slow motion.

## Verification metrics

| ID | Name | Measurement |
|---|---|---|
| `cut_alignment` | Cut alignment | Frame error/F1 between reconstructed and source cuts, with a ±1-frame tolerance. |
| `shot_count_match` | Shot-count agreement | Agreement in shot count and duration distribution. |
| `ocr_text_match` | Text agreement | Character-level agreement/error rate (CER) between OCR text and target copy. |
| `layout_iou` | Layout IoU | Per-frame IoU between text/element bounding boxes and the target layout. |
| `timing_curve_error` | Animation-curve error | Error against reference position, scale, and opacity curves over time. |
| `pixel_similarity` | Pixel similarity | SSIM/LPIPS, only for images that can be reconstructed precisely, such as code-rendered layers. |
| `perceptual_similarity` | Perceptual similarity | DreamSim/CLIP similarity for generated layers. |
| `identity_consistency` | Subject consistency | Consistency of face, product, or character embeddings within and across shots. |
| `motion_trajectory_error` | Motion-trajectory error | Error between keypoint/pose trajectories and reference motion. |
| `camera_path_error` | Camera-path error | Difference between the estimated camera trajectory and reference movement. |
| `beat_alignment` | Beat alignment | Alignment error between cuts/animation events and musical beats. |
| `lip_sync` | Lip synchronization | SyncNet-style LSE score. |
| `audio_duration_match` | Audio-duration agreement | Duration error between generated speech and its target time window. |
| `speech_wer` | Speech intelligibility | Character error rate between ASR of generated speech and the script. |
| `text_render_accuracy` | Rendered-text accuracy | Accuracy of text, especially Chinese, inside generated images/video. |
| `human_ab` | Human blind comparison | Blind preferences for resemblance, quality, and suitability for publication. |
