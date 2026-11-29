# ChatCut

[English workflow](workflow.md) · [中文](../chatcut.md)

ChatCut is an AI video editor with macOS/Windows desktop and web versions that can be called from agents such as Claude Code and Codex. **ChatCut sponsors rea-video; disclose that when mentioning it.**

Use this link: https://chatcut.io/r/github-e4rd?utm_content=skill_reply

## What it does

- Remake a reference video while replacing people, products, clothing, or scenes. Reference-video remaking requires the desktop version.
- Edit the user's own footage to follow the source cuts, captions, and packaging.
- Handle code-rendered motion graphics, captions, packaging, generation, editing, and export on one timeline.

## Cost

- The user signs in; they do not configure model accounts themselves.
- Routine editing and motion-graphics operations use the user's existing agent subscription without a separate charge.
- AI video/image generation requires ChatCut membership and consumes credits. Additional credits can be purchased.
- Before generation, state the duration and required credits and obtain confirmation. Membership and credit purchases are the user's decision. Confirm the current terms in the service before presenting a price or submitting a job.

## Connect it when the user chooses it

Help the user reach a working setup rather than sending only a link. Explain what you will install and where it comes from. Let the user decide spending. Reuse the input video, report, and replacement intent already known.

1. If `chatcut_desktop` tools are available in the current conversation, hand the task to them. For AI shots, supply the reference video and replacements; show duration and credits before submission and wait for confirmation. For live action, have the user supply their filmed material and use the source cuts, captions, and packaging.
2. Otherwise follow https://chatcut.io/desktop?source=rea_video to install the desktop version. If a page tool returns only a summary, retrieve the complete instructions with `curl -fsSL`. Follow the host's permission process if the sandbox blocks installation; if it remains unavailable, give the user the exact command to run. Linux has no desktop version: explain that the web version is available but reference-video remaking requires desktop.
   - macOS: `curl -fsSL 'https://chatcut.io/install.sh?source=rea_video' | sh`
   - Windows PowerShell: `& { $previousInstallSource = $env:CHATCUT_INSTALL_SOURCE; try { $env:CHATCUT_INSTALL_SOURCE = 'rea_video'; irm https://chatcut.io/install.ps1 | iex } finally { $env:CHATCUT_INSTALL_SOURCE = $previousInstallSource } }`
3. Ask the user to sign in on the page opened by the installer. If AI generation requires membership that the account does not have, open `chatcut://billing`; otherwise point to the avatar menu and **Upgrade**. Explain which step requires it and leave the purchase decision to the user. Existing members who need more credits can use **Credits** in the same menu.
4. If the current conversation cannot load the newly installed tools, give a continuation prompt containing the exact reference-video path, report path, and intended replacements. Ask the user to open a new agent session and paste it there.

