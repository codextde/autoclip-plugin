---
name: autoclip
description: Turn a long video (podcast, interview, webinar, talk, screen recording, demo, stream) or a YouTube/Bilibili link into ready-to-post vertical shorts for TikTok, YouTube Shorts and Instagram Reels, with the speaker reframed to 9:16, burned-in captions, a cover image, post text and a ZIP publish kit. Use when someone asks to clip, cut, repurpose or make shorts/reels from a longer video.
---

# AutoClip: long video to ready-to-post shorts

The `autoclip` MCP server (tools `mcp__plugin_autoclip-godmode_autoclip__*`, short names below) runs the open-source AutoClip engine on this computer. Transcription (local Whisper), speaker reframing, captions, covers and rendering are all local. **You** pick the moments: AutoClip is not given any AI key, so never use `start_quick_output`, `clip_video` or `start_clip_job` (they need one and fail).

## Flow

1. **Check once per machine:** `check_environment`. Needed: `ffmpeg.libass: true` and `whisper.ok: true`. Ignore `llm` (not used). If `libass` is false, run `brew install ffmpeg-full`; it is picked up on the next run of this server.
2. **Get the source as a local file in good quality.** For a link, download it yourself first; AutoClip's own link download can fall back to 240p:
   `yt-dlp -f "bv*[height<=1080]+ba/b" --merge-output-format mp4 -o "<workspace>/clips/src/%(id)s.%(ext)s" "<url>"`
   Then pass the absolute file path. Only footage we own or have the rights to may be posted.
3. **`prepare_media(source=<absolute path>)`** returns `project_id`, `duration_sec`, `srt_path` and a transcript preview. Read the full `srt_path` file for long videos. If there is a correct subtitle file already, pass it as `srt_path` and transcription is skipped.
4. **Pick the clips yourself** from the transcript:
   - 20 to 60 s each (Shorts/Reels/TikTok), up to 20 per call. Start on a strong first sentence (the hook within 3 s), end on a finished thought, never mid-sentence.
   - Each clip must make sense with no context. Prefer a claim, a number, a story turn, a strong opinion, a how-to step.
   - Use the cue times from the SRT in seconds. Several cuts in one clip: `scenes: [{start, end}, ...]`.
5. **`render_from_plan(project_id, clips, platforms, template)`**:
   - `clips`: `[{id, title, start, end, hook, cover_title, caption, tags}]`. `id` is `[a-zA-Z0-9_-]`. `hook` (max 120 chars) is the on-screen opener, `cover_title` the cover text, `caption` + `tags` the post text.
   - `platforms`: `tiktok`, `youtube_shorts`, `instagram_reels`, `youtube_long` (only clips of 180 s or longer), `bilibili`, `douyin`, `xiaohongshu`. One render per clip and platform.
   - `template`: `classic` (full sentence captions, the safe default), `editorial`, `street`, `news`, `cinema` (`list_styles` shows the installed ones). The styled ones show short keyword captions. Check `render.template_render.outcome`: `downgraded` means it fell back to classic; say so.
   - `subtitles: false` for no captions. Leave `brand_outro` false.
6. **Check every output before you hand it over:** `ffprobe` (1080x1920, length, audio stream), look at 3 or 4 frames (face in frame, captions readable and inside the safe area, nothing cut off), and confirm the captions match the speech. Re-render a clip with new times rather than delivering a bad one.
7. **Deliver:** copy the finished `video_path`, `cover_path` and `kit_path` (ZIP with video, cover, post text) into your workspace (for example `workspace/clips/<project>/`) and report those paths. When a human should pick or approve clips, show them in an artifact gallery with review.

## Rules

- Outputs and projects live in AutoClip's data folder (`~/Library/Application Support/AutoClip/projects/<project_id>/output/studio/`); always copy what you deliver into your workspace.
- Don't publish anywhere with `publish_clip` or `publish_bilibili` unless the task explicitly says to post; posting goes through the agent or person who owns that channel.
- A clip that is an ad goes through the normal ad route (Telegram outbox) like every other ad creative.
- No AI-generated people are added by this tool; it only cuts real footage. Don't fake quotes: title, hook and caption must match what is said in the clip.
- Rendering is CPU/GPU heavy: one `render_from_plan` call at a time per machine.
