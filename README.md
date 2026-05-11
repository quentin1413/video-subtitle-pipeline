# Video Subtitle And Dubbing Pipeline

This project is a local-first Windows pipeline for downloaded short videos such as Douyin exports.

Current capabilities:

1. Detect and extract embedded text subtitle tracks when available
2. Fall back to speech-to-text when the video has no usable text subtitle stream
3. Translate source subtitles into English
4. Export sidecar subtitle artifacts (`.srt` and `.json`)
5. Generate English AI dubbing with an OpenAI TTS voice profile
6. Produce hard-subtitled video with either a black band or blurred subtitle area
7. Produce soft-subtitled video by muxing an English subtitle track into the output container
8. Batch process a folder of videos through a manifest

## Requirements

- Python 3.11+
- `ffmpeg` and `ffprobe` available in `PATH`
- `OPENAI_API_KEY` set in the shell when using OpenAI transcription, translation, or dubbing
- Optional: `whisperx` if you want a fully local transcription path later

## Quick start

Check local dependencies:

```powershell
F:\Codex_Project\Video_Subtitle_Pipeline\scripts\check_env.ps1
```

Create a project-local Conda environment outside `C:`:

```powershell
F:\Codex_Project\Video_Subtitle_Pipeline\scripts\setup_conda_env.ps1
```

This setup script will try to auto-detect Conda from common installs such as `E:\MiniConda`, so it does not have to be in `PATH` first.

Activate it in your current PowerShell session:

```powershell
. F:\Codex_Project\Video_Subtitle_Pipeline\scripts\enter_env.ps1
```

Or run one command in the project env without activating:

```powershell
F:\Codex_Project\Video_Subtitle_Pipeline\scripts\run_in_env.ps1 python -m subtitle_pipeline --help
```

Once `F:\Codex_Project\Video_Subtitle_Pipeline\.conda-env` exists, `run_in_env.ps1`, `enter_env.ps1`, and `launch_gui.ps1` can use it directly even if the current shell does not recognize the `conda` command.

Launch the browser-based local control center:

```powershell
F:\Codex_Project\Video_Subtitle_Pipeline\scripts\launch_gui.ps1
```

Or double-click:

```text
F:\Codex_Project\Video_Subtitle_Pipeline\launch_gui.cmd
```

The launcher now starts a local web UI at:

```text
http://127.0.0.1:8765
```

This page is opened in your default browser and includes:

- a step-by-step quick-start guide
- API key storage in the project directory
- batch folder input and manifest generation
- subtitle masking and dubbing controls
- live run logs

The browser UI includes an `OpenAI API Key` field and can save it to:

```text
F:\Codex_Project\Video_Subtitle_Pipeline\.env.local
```

CLI commands also auto-load `F:\Codex_Project\Video_Subtitle_Pipeline\.env.local`, so you do not have to export the key globally.

If `launch_gui.cmd` fails, the window now stays open so you can read the actual error message instead of seeing it disappear immediately.

Run a manifest:

```powershell
$env:PYTHONPATH = "F:\Codex_Project\Video_Subtitle_Pipeline\src"
python -m subtitle_pipeline run F:\Codex_Project\Video_Subtitle_Pipeline\jobs.example.toml
```

Generate a batch manifest from a folder of downloaded videos:

```powershell
$env:PYTHONPATH = "F:\Codex_Project\Video_Subtitle_Pipeline\src"
python -m subtitle_pipeline scan F:\videos\douyin F:\videos\douyin\batch_jobs.toml
```

Inspect embedded subtitle streams in a specific video:

```powershell
$env:PYTHONPATH = "F:\Codex_Project\Video_Subtitle_Pipeline\src"
python -m subtitle_pipeline inspect F:\videos\douyin\sample.mp4
```

## Local web UI workflow

1. Open `http://127.0.0.1:8765` through `F:\Codex_Project\Video_Subtitle_Pipeline\launch_gui.cmd`.
2. Save your `OpenAI API Key` to `F:\Codex_Project\Video_Subtitle_Pipeline\.env.local`.
3. Enter the folder that contains the downloaded videos.
   This can be a local folder, a mapped drive such as `Z:\team_videos`, a UNC path such as `\\nas01\video_team\account_a`, or a file URI such as `file://nas01/video_team/account_a/`.
4. Decide whether to stop after source extraction, translation, dubbing, or run the full pipeline.
5. Choose whether translation runs on the whole subtitle file at once or in chunked requests.
6. Confirm output strategy, masking mode, subtitle rendering, and dubbing mode.
7. Generate `batch_jobs.toml`.
8. Start the batch run and watch the live log panel and per-video step board.

The default output pattern is:

```text
input_folder\
  video_a.mp4
  output\
    video_a\
      video_a.source.srt
      video_a.en.srt
      video_a.dubbed.mp4
      video_a.hardsub.mp4
      video_a.softsub.mp4
```

## About sharing a URL

The current browser UI is a local web app, not a public website yet. That means:

- it looks and behaves like a web product in the browser
- video processing still happens on this Windows machine
- the URL is local to the current computer by default

If you later want to send one URL to other people and let them use it directly, the next step is to deploy the backend pipeline, FFmpeg runtime, task queue, and storage to a server or cloud environment.

## Step-by-step processing

The browser UI now exposes a staged workflow so you can debug intermediate results:

- `stop_after_stage = "source"`
  Extract or transcribe Chinese subtitles only, then save `source.srt` and `source.json`.
- `stop_after_stage = "translation"`
  Extract Chinese subtitles, translate them, and save `en.srt` and `en.json`, then stop.
- `stop_after_stage = "dubbing"`
  Continue through English dubbing and save `dubbed.wav` and `dubbed.mp4`, then stop.
- `stop_after_stage = "complete"`
  Run the entire pipeline through hard-sub and soft-sub outputs.

The `translate_batch_size` value is the number of subtitle segments sent in one translation API request. It does not control how many videos are processed at once. You can set it to any positive integer such as `1`, `2`, `10`, or `40`.

The `translate_mode` option controls how one video's subtitle file is translated:

- `translate_mode = "whole_file"`
  Send the full subtitle file for that video in one translation request and write one complete target subtitle file.
- `translate_mode = "chunked"`
  Split one video's subtitle file into multiple translation requests based on `translate_batch_size`, then merge the results back into one complete target subtitle file.

For your short-video workflow, `whole_file` is the recommended default. If a longer subtitle file causes a translation-size problem, switch that job to `chunked`.

The current implementation now also does this automatically:

- if `whole_file` translation fails, it can fall back to `chunked`
- if `chunked` is being used, translated chunks can be checkpointed under `_work/translation_chunks/`
- on a rerun with `overwrite = false`, completed chunk checkpoints can be reused so only unfinished chunks need another API call

## Output files

Each job writes to `output/<job_id>/`:

- `<job_id>.source.srt`
- `<job_id>.source.json`
- `<job_id>.en.srt`
- `<job_id>.en.json`
- `<job_id>.dubbed.wav`
- `<job_id>.dubbed.mp4`
- `<job_id>.hardsub.mp4`
- `<job_id>.softsub.mp4`
- `metadata.json`
- `_work/tts/` for per-chunk generated TTS clips

## Key options

- `render_dubbed_video = true`
  Generates an English dubbed base video.
- `render_hard_subtitle_video = true`
  Burns English subtitles into the output video.
- `render_soft_subtitle_video = true`
  Muxes English subtitles as a soft subtitle track.
- `mask_mode = "black_bar"`
  Draws a solid band over the subtitle area.
- `mask_mode = "blur_band"`
  Blurs the lower subtitle area instead of covering it with black.
- `audio_mix_mode = "duck_original"`
  Keeps the original soundtrack quietly underneath the English dubbing to preserve ambience.
- `audio_mix_mode = "tts_only"`
  Outputs English dubbing only.
- `tts_voice = "cedar"`
  Default high-quality OpenAI voice.
- `tts_voice_profile = "cinematic_baritone"`
  Uses a deep, cinematic, friendly English delivery style without imitating any real actor.
- `tts_timing_mode = "fit"`
  Lightly speeds up TTS to fit subtitle timing when needed.
- `tts_timing_mode = "insert"`
  Keeps generated speech closer to its natural length and inserts it on the original timeline, allowing gaps or small overlaps.

## Notes

- If `conda run python -m subtitle_pipeline run F:\Codex_Project\Video_Subtitle_Pipeline\jobs.example.toml` reports a failure, read the lines above the Conda wrapper error first. In the current sample config, the common cause is simply that `F:\Codex_Project\Video_Subtitle_Pipeline\input\demo_video.mp4` does not exist yet.
- The current hard-mask logic targets the common case of bottom subtitles. It does not yet replace arbitrary Chinese text elsewhere in the frame.
- The current masking strategy assumes Douyin-style subtitles are fixed near the bottom of the frame. Automatic subtitle-area detection is the next upgrade path if fixed masking is not enough.
- Soft subtitles in MP4 use `mov_text`. If you prefer SRT-in-MKV, set `soft_subtitle_container = "mkv"`.
- The project currently preserves background feel by ducking the original mix. It does not yet perform full vocal separation.
- Re-running a job with `overwrite = false` reuses existing subtitle, TTS, and video artifacts where possible to avoid unnecessary API calls.
- If your team stores videos on a LAN share, this pipeline can read them directly from a mapped drive or UNC path. You do not have to manually copy every video to local storage first.
- The web UI can also accept `file://server/share/path/` style LAN links and convert them to normal Windows paths internally.
- For large LAN batches, local output is often faster than writing all artifacts back to the share; if needed, set `output_root` to an absolute local path.
- The project Conda env, package cache, model cache, and temp files can all live under `F:\Codex_Project\Video_Subtitle_Pipeline\` so runtime data stays off `C:`.
- OpenAI's speech-to-text guide notes a 25 MB upload limit for a single audio file on `/v1/audio/transcriptions`, so very long videos should be chunked in a later upgrade.
- OpenAI's text-to-speech guide recommends `gpt-4o-mini-tts` and notes that `cedar` or `marin` are the best-quality built-in voices.
- OpenAI requires disclosure to end users that the generated dubbing voice is AI-generated.

## Reference docs

- [Speech to text](https://platform.openai.com/docs/guides/speech-to-text?lang=curl)
- [Text to speech](https://platform.openai.com/docs/guides/text-to-speech)
- [GPT-4o mini TTS model](https://platform.openai.com/docs/models/gpt-4o-mini-tts)
- [FFmpeg filters](https://ffmpeg.org/ffmpeg-filters.html)



