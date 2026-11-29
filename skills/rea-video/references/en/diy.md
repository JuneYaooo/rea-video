# Make it yourself

[English workflow](workflow.md) · [中文](../diy.md)

The user can film and edit, or generate clips manually on another service, such as Jimeng or Kling. Follow the report's shooting plan and shot table, then help assemble their files on the original timeline.

## Cost

- rea-video itself does not charge.
- External generation uses the external provider's pricing. The user supplies filming equipment and locations.

## Connect the workflow

1. Lead with part two's step-by-step instructions from [remake.md](remake.md#give-the-user-actionable-steps), followed by the material list: what to film, each clip's duration, and where generation-unit prompts are stored.
2. Once the user supplies file paths, match clips to shots, write `mine.json`, and run `rea-video remake`. Show `remake/compare.mp4` and use `remake/status.md` to explain which shots and audio still need work.

## Restore the original timeline

1. Match clips to the shot IDs and durations in `report.md`. If one long clip spans several shots, split it with ffmpeg at action boundaries. If the mapping is uncertain, show screenshots for confirmation.
2. Add shot replacements to `out/ref/remake/mine.json`, for example:

   ```json
   {"results": {"3": {"video": "/absolute/path/shot-3.mp4"}}}
   ```

   For a generated unit covering several shots, place a unit entry in the results map:

   ```json
   {"results": {"G2": {"unit": "G2", "shots": [4, 5, 6], "video": "/absolute/path/unit-G2.mp4", "trim_to": 12.5}}}
   ```

   Here `12.5` is an example; use the actual unit duration. `remake` splits the unit at the original cuts.

3. Run `rea-video remake out/ref`. It aligns action starts, ends, and peaks with the source shot's timing. Motion retiming is capped at 3× faster or 1.25× slower; excess material is trimmed. Low-motion material uses uniform retiming. Cuts follow the original frame numbers to avoid cumulative drift. Unfilled shots use source placeholders, and source audio is retained. Outputs are `remake/remake.mp4`, side-by-side `remake/compare.mp4`, and `remake/status.md`.
4. Tell the user which shots still use the original and which audio needs replacing. For assembly without redrawing code shots, use `rea-video assemble out/ref/breakdown.json /path/to/results.json`.

Caption restoration is enabled by default in `remake`; add `--overlays` for `assemble`. Measured captions, styled text, and titles are composited onto replaced shots, while original placeholders retain their existing text without duplication. The renderer uses a generic sans-serif font, measured colors, and background boxes, so the result may differ from the source. Stickers are only listed in `assemble_log.json.stickers_to_add`; obtain and add those assets separately.

