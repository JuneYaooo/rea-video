# Remember corrections and preferences

[English workflow](workflow.md) · [中文](../memory.md)

- When the user identifies a wrong label, such as "This is stop motion, not AI" or "I filmed this myself," run a correction with their words, for example `rea-video correct out/ref --shots 3,5 --label stop_motion --note "This is stop motion, not AI"`. Use the class they specify; [taxonomy.md](taxonomy.md) lists IDs, including `stop_motion` and `still_motion`. Select a time range with `--start`/`--end`, or use `--shots all`. For real material, use `--real yes` or `--real no`.
- A correction immediately changes the verdict/report and is remembered in `~/.rea-video/corrections.jsonl`. It is reapplied to the same file, and similar shot types receive review hints later.
- Save explicit lasting preferences with commands such as `rea-video prefs engine kling2.1`, `rea-video prefs vlm on`, `rea-video prefs env_file /path/to/settings.env`, `rea-video prefs reviewer reviewer-name`, or `rea-video prefs capsule_root /path/to/capsule-cinema`. Save other preferences with `rea-video prefs --note "Keep reports short and focus on the remake plan"`; `rea-video memory` displays them for future responses. Save a lasting English-language preference with `rea-video prefs lang en`.
- Remember only what the user explicitly says, not your own speculation. Corrections do not automatically retune classification weights. After collecting useful cases, `rea-video memory --export-labels eval/user_labels.yaml` exports evaluation samples. Follow the repository's evaluation development procedure before changing rules.

