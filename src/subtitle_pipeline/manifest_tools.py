from __future__ import annotations

from pathlib import Path
import re


VIDEO_EXTENSIONS = {".mp4", ".mov", ".mkv", ".m4v", ".webm"}

DEFAULT_BATCH_OPTIONS: dict[str, object] = {
    "subtitle_mode": "auto",
    "transcriber": "openai_transcribe_diarize",
    "translator": "openai_chat",
    "source_language": "zh",
    "target_language": "en",
    "overwrite": False,
    "skip_translation": False,
    "stop_after_stage": "complete",
    "translate_mode": "whole_file",
    "translate_fallback_to_chunked": True,
    "translate_resume_chunked": True,
    "audio_sample_rate": 16000,
    "audio_channels": 1,
    "translate_batch_size": 40,
    "render_dubbed_video": True,
    "render_hard_subtitle_video": True,
    "render_soft_subtitle_video": True,
    "overlay_subtitles": True,
    "mask_mode": "black_bar",
    "mask_bottom_ratio": 0.18,
    "mask_opacity": 1.0,
    "subtitle_font_name": "Arial",
    "subtitle_font_size": 14,
    "subtitle_margin_v": 40,
    "subtitle_alignment": 2,
    "video_codec": "libx264",
    "video_crf": 18,
    "video_preset": "medium",
    "output_container": "mp4",
    "soft_subtitle_container": "mp4",
    "audio_mix_mode": "tts_only",
    "original_audio_volume": 0.0,
    "dubbed_audio_codec": "aac",
    "audio_output_sample_rate": 48000,
    "tts_provider": "openai_speech",
    "tts_model": "gpt-4o-mini-tts",
    "tts_voice": "shimmer",
    "tts_voice_profile": "soothing_female",
    "tts_instructions": "",
    "tts_response_format": "wav",
    "tts_gain": 2.5,
    "gptsovits_api_url": "http://127.0.0.1:9880/tts",
    "gptsovits_ref_audio_path": "",
    "gptsovits_prompt_text": "",
    "gptsovits_prompt_lang": "zh",
    "gptsovits_text_lang": "",
    "gptsovits_top_k": 15,
    "gptsovits_top_p": 1.0,
    "gptsovits_temperature": 1.0,
    "gptsovits_text_split_method": "cut5",
    "gptsovits_batch_size": 1,
    "gptsovits_speed_factor": 1.0,
    "gptsovits_fragment_interval": 0.3,
    "gptsovits_media_type": "wav",
    "tts_timing_mode": "fit",
    "tts_max_speed": 1.65,
    "tts_merge_gap": 0.18,
    "tts_max_chunk_duration": 8.0,
    "tts_max_chunk_chars": 180,
    "qa_dual_voice_mode": "auto",
    "qa_question_tts_voice": "shimmer",
    "qa_question_tts_voice_profile": "soothing_female",
    "qa_answer_tts_voice": "cedar",
    "qa_answer_tts_voice_profile": "cinematic_baritone",
    "qa_question_ref_audio_path": "",
    "qa_question_prompt_text": "",
    "qa_answer_ref_audio_path": "",
    "qa_answer_prompt_text": "",
    "qa_overlap_strategy": "trim",
    "enable_audio_separation": False,
    "keep_separated_bgm_for_mix": False,
    "use_separated_vocal_as_reference": False,
    "separated_bgm_volume": 0.30,
    "uvr_workspace_root": r"F:\AI_Workspace",
    "uvr_primary_model": "HP5_only_main_vocal",
    "uvr_cleanup_model": "VR-DeEchoAggressive",
    "uvr_skip_cleanup": False,
    "uvr_output_format": "wav",
    "auto_skip_music_only": False,
    "music_probe_seconds": 20,
    "music_probe_offset_ratio": 0.18,
    "music_skip_copy_root": "",
    "music_skip_relative_to": "",
    "music_skip_subfolder_name": "无需处理",
}

DEFAULT_WHISPERX_OPTIONS: dict[str, object] = {
    "bin": "whisperx",
    "model": "large-v3",
    "device": "cuda",
    "compute_type": "float16",
    "extra_args": [],
}

DEFAULT_OPENAI_OPTIONS: dict[str, object] = {
    "api_key_env": "OPENAI_API_KEY",
    "base_url": "https://api.openai.com/v1",
    "model": "gpt-4o-mini",
    "transcription_model": "gpt-4o-transcribe-diarize",
}


def discover_videos(input_dir: Path, recursive: bool = False) -> list[Path]:
    iterator = input_dir.rglob("*") if recursive else input_dir.iterdir()
    videos = [
        path
        for path in sorted(iterator)
        if path.is_file() and path.suffix.lower() in VIDEO_EXTENSIONS
    ]
    return videos


def build_batch_manifest(
    input_dir: Path,
    output_root: str,
    videos: list[Path],
    overrides: dict[str, object] | None = None,
    openai_overrides: dict[str, object] | None = None,
    whisperx_overrides: dict[str, object] | None = None,
    job_overrides: list[dict[str, object]] | None = None,
    forced_job_ids: list[str | None] | None = None,
) -> str:
    return build_manifest_text(
        videos=videos,
        output_root=output_root,
        overrides=overrides,
        openai_overrides=openai_overrides,
        whisperx_overrides=whisperx_overrides,
        job_overrides=job_overrides,
        forced_job_ids=forced_job_ids,
    )


def build_single_manifest(
    video_path: Path,
    output_root: str,
    overrides: dict[str, object] | None = None,
    openai_overrides: dict[str, object] | None = None,
    whisperx_overrides: dict[str, object] | None = None,
    job_id: str | None = None,
) -> str:
    return build_manifest_text(
        videos=[video_path],
        output_root=output_root,
        overrides=overrides,
        openai_overrides=openai_overrides,
        whisperx_overrides=whisperx_overrides,
        forced_job_ids=[job_id] if job_id else None,
        job_overrides=[{}],
    )


def build_manifest_text(
    videos: list[Path],
    output_root: str,
    overrides: dict[str, object] | None = None,
    openai_overrides: dict[str, object] | None = None,
    whisperx_overrides: dict[str, object] | None = None,
    forced_job_ids: list[str | None] | None = None,
    job_overrides: list[dict[str, object]] | None = None,
) -> str:
    defaults = dict(DEFAULT_BATCH_OPTIONS)
    defaults["output_root"] = output_root
    defaults["ffmpeg_bin"] = "ffmpeg"
    defaults["ffprobe_bin"] = "ffprobe"
    if overrides:
        defaults.update(overrides)

    openai_defaults = dict(DEFAULT_OPENAI_OPTIONS)
    if openai_overrides:
        openai_defaults.update(openai_overrides)

    whisperx_defaults = dict(DEFAULT_WHISPERX_OPTIONS)
    if whisperx_overrides:
        whisperx_defaults.update(whisperx_overrides)

    sections = [
        render_table("defaults", defaults),
        "",
        render_table("defaults.whisperx", whisperx_defaults),
        "",
        render_table("defaults.openai", openai_defaults),
    ]

    used_ids: set[str] = set()
    for index, video in enumerate(videos):
        preferred_id = None
        if forced_job_ids and index < len(forced_job_ids):
            preferred_id = forced_job_ids[index]
        base_id = slugify(preferred_id or video.stem)
        job_id = make_unique_id(base_id, used_ids)
        relative_path = format_manifest_path(video.resolve())
        job_lines = [
            "",
            "[[jobs]]",
            f'id = "{job_id}"',
            f'input_path = "{relative_path}"',
        ]
        if job_overrides and index < len(job_overrides):
            for key, value in job_overrides[index].items():
                if key in {"id", "input_path"}:
                    continue
                job_lines.append(f"{key} = {format_toml_value(value)}")
        sections.extend(job_lines)
    return "\n".join(sections) + "\n"


def render_table(table_name: str, values: dict[str, object]) -> str:
    lines = [f"[{table_name}]"]
    for key, value in values.items():
        lines.append(f"{key} = {format_toml_value(value)}")
    return "\n".join(lines)


def format_toml_value(value: object) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return f"{value:g}"
    if isinstance(value, list):
        return "[" + ", ".join(format_toml_value(item) for item in value) + "]"
    return f'"{escape_toml_string(str(value))}"'


def escape_toml_string(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "_", value).strip("_").lower()
    return slug or "video"


def make_unique_id(base_id: str, used_ids: set[str]) -> str:
    candidate = base_id
    counter = 2
    while candidate in used_ids:
        candidate = f"{base_id}_{counter}"
        counter += 1
    used_ids.add(candidate)
    return candidate


def format_manifest_path(path: Path) -> str:
    return path.as_posix()
