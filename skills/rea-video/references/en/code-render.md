# Rebuild with code

[English workflow](workflow.md) · [中文](../code-render.md)

For code-rendered motion graphics and illustrated animation, have a capable coding model write animation code from the breakdown and render an editable MP4 project. The source guide names Claude Opus 5.5 or later and the Gemini 4 series as examples; use a capable model available in the user's environment. This route can reproduce the reference more closely than rea-video's rough `code-remake` draft.

Use HTML/CSS/Canvas directly, or let the user choose a framework:

| Framework | Purpose | Cost and requirements |
|---|---|---|
| [HyperFrames](https://github.com/heygen-com/hyperframes) | Render HTML/CSS video animation to MP4 | Free under Apache-2.0, local rendering, Node.js 22 or later. Its separate Studio application has paid plans, but is not needed solely to rebuild code-rendered shots. |
| [Remotion](https://www.remotion.dev) | Render React video components frame by frame to MP4 | Free for eligible individuals and small teams; company use requires a license. Requires Node.js. Check the current license for the user's use case. |

## Install

For HyperFrames in Claude Code:

```bash
claude plugin marketplace add heygen-com/hyperframes
claude plugin install hyperframes@hyperframes
```

For other coding assistants, including Codex or Cursor, run `npx hyperframes skills update` once, then follow that framework's skill.

For Remotion, create a project with `npx create-video@latest` and have the assistant work inside it.

## Provide the right inputs

Tell the coding model to reproduce the rhythm and composition **without using the source video's pixels**, and supply:

1. `video/rhythm.md`: cut/transition times, transition types and durations, and each shot's key frames, including action start/arrival, turns, element entrances/exits, and composition changes. The `@number` after a time is the original frame index. Use that index and the same project frame rate, not rounded seconds. Put animation key frames there and use easing between them.
2. `shots/shot_XXX.jpg` and the report's code-compositing section: layout, color values, element identities, and entrance motion.
3. Audio: `stems/music.wav`, or replacement music matching the BPM/mood in `video/sound.md`. That file also gives effect timings.
4. Captions and styled text: `packaging/timeline.json`, including timing, position, and style.

For only a few replacement shots, specify their IDs and time ranges. Keep source placeholders elsewhere, put completed clips in `remake/mine.json`, and restore the timeline with `rea-video remake out/ref`; see [diy.md](diy.md).

