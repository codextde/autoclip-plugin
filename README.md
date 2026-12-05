# AutoClip plugin for Godmode

Turns long videos and links into vertical shorts (TikTok, YouTube Shorts, Reels) with speaker reframing, burned-in captions, covers, post text and ZIP publish kits.

It runs the official [AutoClip](https://github.com/zhouxiaoka/autoclip) engine (`autoclip-mcp` from PyPI) unchanged. The agent picks the moments from the transcript itself, so no extra AI key is needed. The launcher in `server/launch.py` adds what the plain `uvx autoclip-mcp` setup lacks:

- a persistent data folder (`~/Library/Application Support/AutoClip`) instead of uv's cache
- local Whisper transcription (`faster-whisper`) and the Playwright runtime for the styled templates
- Homebrew `ffmpeg-full` when present (caption burning needs libass)
- analytics and crash reports off
- the styled templates without the "Made with AutoClip" badge, via AutoClip's own template override folder

Requirements: `uv` and, on macOS, `brew install ffmpeg-full`.
