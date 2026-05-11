from __future__ import annotations

import tomllib
from pathlib import Path
from urllib.parse import unquote, urlparse

from subtitle_pipeline.models import JobConfig


def load_jobs(manifest_path: Path) -> list[JobConfig]:
    manifest_path = manifest_path.resolve()
    with manifest_path.open("rb") as handle:
        raw = tomllib.load(handle)

    defaults = dict(raw.get("defaults", {}))
    jobs = raw.get("jobs", [])
    if not jobs:
        raise ValueError(f"No jobs found in manifest: {manifest_path}")

    return [build_job_config(manifest_path.parent, defaults, job) for job in jobs]


def build_job_config(base_dir: Path, defaults: dict[str, object], job: dict[str, object]) -> JobConfig:
    merged = deep_merge(defaults, job)

    job_id = str(merged["id"])
    input_path = resolve_path(base_dir, merged["input_path"])
    output_root = resolve_path(base_dir, merged.get("output_root", "output"))

    whisperx = merged.get("whisperx", {}) or {}
    openai = merged.get("openai", {}) or {}

    return JobConfig(
        id=job_id,
        input_path=input_path,
        output_root=output_root,
        final_output_dir=resolve_optional_path(base_dir, merged.get("final_output_dir")),
        ffmpeg_bin=str(merged.get("ffmpeg_bin", "ffmpeg")),
        ffprobe_bin=str(merged.get("ffprobe_bin", "ffprobe")),
        subtitle_mode=str(merged.get("subtitle_mode", "auto")),
        transcriber=str(merged.get("transcriber", "whisperx_cli")),
        translator=str(merged.get("translator", "openai_chat")),
        source_language=str(merged.get("source_language", "zh")),
        target_language=str(merged.get("target_language", "en")),
        overwrite=bool(merged.get("overwrite", False)),
        skip_translation=bool(merged.get("skip_translation", False)),
        stop_after_stage=str(merged.get("stop_after_stage", "complete")),
        translate_mode=str(merged.get("translate_mode", "whole_file")),
        translate_fallback_to_chunked=bool(merged.get("translate_fallback_to_chunked", True)),
        translate_resume_chunked=bool(merged.get("translate_resume_chunked", True)),
        audio_sample_rate=int(merged.get("audio_sample_rate", 16000)),
        audio_channels=int(merged.get("audio_channels", 1)),
        translate_batch_size=int(merged.get("translate_batch_size", 40)),
        whisperx_bin=str(whisperx.get("bin", "whisperx")),
        whisper_model=str(whisperx.get("model", "large-v3")),
        whisper_device=str(whisperx.get("device", "cuda")),
        whisper_compute_type=str(whisperx.get("compute_type", "float16")),
        whisper_extra_args=[str(item) for item in whisperx.get("extra_args", [])],
        openai_api_key_env=str(openai.get("api_key_env", "OPENAI_API_KEY")),
        openai_base_url=str(openai.get("base_url", "https://api.openai.com/v1")),
        openai_model=str(openai.get("model", "gpt-4o-mini")),
        openai_transcription_model=str(
            openai.get("transcription_model", "gpt-4o-transcribe-diarize")
        ),
        render_hard_subtitle_video=bool(
            merged.get("render_hard_subtitle_video", merged.get("render_burned_video", False))
        ),
        render_soft_subtitle_video=bool(merged.get("render_soft_subtitle_video", False)),
        render_dubbed_video=bool(merged.get("render_dubbed_video", False)),
        overlay_subtitles=bool(merged.get("overlay_subtitles", True)),
        mask_mode=str(merged.get("mask_mode", "none")),
        mask_bottom_ratio=float(merged.get("mask_bottom_ratio", 0.18)),
        mask_opacity=float(merged.get("mask_opacity", 1.0)),
        subtitle_font_name=str(merged.get("subtitle_font_name", "Arial")),
        subtitle_font_size=int(merged.get("subtitle_font_size", 14)),
        subtitle_margin_v=int(merged.get("subtitle_margin_v", 40)),
        subtitle_alignment=int(merged.get("subtitle_alignment", 2)),
        video_codec=str(merged.get("video_codec", "libx264")),
        video_crf=int(merged.get("video_crf", 18)),
        video_preset=str(merged.get("video_preset", "medium")),
        output_container=str(merged.get("output_container", "mp4")),
        soft_subtitle_container=str(merged.get("soft_subtitle_container", "mp4")),
        audio_mix_mode=str(merged.get("audio_mix_mode", "keep_original")),
        original_audio_volume=float(merged.get("original_audio_volume", 0.12)),
        dubbed_audio_codec=str(merged.get("dubbed_audio_codec", "aac")),
        audio_output_sample_rate=int(merged.get("audio_output_sample_rate", 48000)),
        tts_provider=str(merged.get("tts_provider", "openai_speech")),
        tts_model=str(merged.get("tts_model", "gpt-4o-mini-tts")),
        tts_voice=str(merged.get("tts_voice", "cedar")),
        tts_voice_profile=str(merged.get("tts_voice_profile", "cinematic_baritone")),
        tts_instructions=str(merged.get("tts_instructions", "")),
        tts_response_format=str(merged.get("tts_response_format", "wav")),
        tts_gain=float(merged.get("tts_gain", 2.5)),
        gptsovits_api_url=str(merged.get("gptsovits_api_url", "http://127.0.0.1:9880/tts")),
        gptsovits_ref_audio_path=str(merged.get("gptsovits_ref_audio_path", "")),
        gptsovits_prompt_text=str(merged.get("gptsovits_prompt_text", "")),
        gptsovits_prompt_lang=str(merged.get("gptsovits_prompt_lang", "zh")),
        gptsovits_text_lang=str(merged.get("gptsovits_text_lang", "")),
        gptsovits_top_k=int(merged.get("gptsovits_top_k", 15)),
        gptsovits_top_p=float(merged.get("gptsovits_top_p", 1.0)),
        gptsovits_temperature=float(merged.get("gptsovits_temperature", 1.0)),
        gptsovits_text_split_method=str(merged.get("gptsovits_text_split_method", "cut5")),
        gptsovits_batch_size=int(merged.get("gptsovits_batch_size", 1)),
        gptsovits_speed_factor=float(merged.get("gptsovits_speed_factor", 1.0)),
        gptsovits_fragment_interval=float(merged.get("gptsovits_fragment_interval", 0.3)),
        gptsovits_media_type=str(merged.get("gptsovits_media_type", "wav")),
        tts_timing_mode=str(merged.get("tts_timing_mode", "fit")),
        tts_max_speed=float(merged.get("tts_max_speed", 1.35)),
        tts_merge_gap=float(merged.get("tts_merge_gap", 0.18)),
        tts_max_chunk_duration=float(merged.get("tts_max_chunk_duration", 8.0)),
        tts_max_chunk_chars=int(merged.get("tts_max_chunk_chars", 180)),
        qa_dual_voice_mode=str(merged.get("qa_dual_voice_mode", "auto")),
        qa_question_tts_voice=str(merged.get("qa_question_tts_voice", "shimmer")),
        qa_question_tts_voice_profile=str(
            merged.get("qa_question_tts_voice_profile", "soothing_female")
        ),
        qa_answer_tts_voice=str(merged.get("qa_answer_tts_voice", "cedar")),
        qa_answer_tts_voice_profile=str(
            merged.get("qa_answer_tts_voice_profile", "cinematic_baritone")
        ),
        qa_question_ref_audio_path=str(merged.get("qa_question_ref_audio_path", "")),
        qa_question_prompt_text=str(merged.get("qa_question_prompt_text", "")),
        qa_answer_ref_audio_path=str(merged.get("qa_answer_ref_audio_path", "")),
        qa_answer_prompt_text=str(merged.get("qa_answer_prompt_text", "")),
        qa_overlap_strategy=str(merged.get("qa_overlap_strategy", "trim")),
        enable_audio_separation=bool(merged.get("enable_audio_separation", False)),
        keep_separated_bgm_for_mix=bool(merged.get("keep_separated_bgm_for_mix", False)),
        use_separated_vocal_as_reference=bool(merged.get("use_separated_vocal_as_reference", False)),
        separated_bgm_volume=float(merged.get("separated_bgm_volume", 0.3)),
        uvr_workspace_root=resolve_optional_path(base_dir, merged.get("uvr_workspace_root")),
        uvr_primary_model=str(merged.get("uvr_primary_model", "HP5_only_main_vocal")),
        uvr_cleanup_model=str(merged.get("uvr_cleanup_model", "VR-DeEchoAggressive")),
        uvr_skip_cleanup=bool(merged.get("uvr_skip_cleanup", False)),
        uvr_output_format=str(merged.get("uvr_output_format", "wav")),
        auto_skip_music_only=bool(merged.get("auto_skip_music_only", False)),
        music_probe_seconds=int(merged.get("music_probe_seconds", 20)),
        music_probe_offset_ratio=float(merged.get("music_probe_offset_ratio", 0.18)),
        music_skip_copy_root=resolve_optional_path(base_dir, merged.get("music_skip_copy_root")),
        music_skip_relative_to=resolve_optional_path(base_dir, merged.get("music_skip_relative_to")),
        music_skip_subfolder_name=str(merged.get("music_skip_subfolder_name", "无需处理")),
    )


def deep_merge(base: dict[str, object], override: dict[str, object]) -> dict[str, object]:
    merged = dict(base)
    for key, value in override.items():
        existing = merged.get(key)
        if isinstance(existing, dict) and isinstance(value, dict):
            merged[key] = deep_merge(existing, value)
        else:
            merged[key] = value
    return merged


def resolve_path(base_dir: Path, raw_path: object) -> Path:
    path = coerce_path(raw_path)
    if path.is_absolute():
        return path
    return (base_dir / path).resolve()


def resolve_optional_path(base_dir: Path, raw_path: object) -> Path | None:
    raw_text = str(raw_path or "").strip()
    if not raw_text:
        return None
    return resolve_path(base_dir, raw_text)


def coerce_path(raw_path: object) -> Path:
    raw_text = str(raw_path).strip()
    if raw_text.lower().startswith("file://"):
        parsed = urlparse(raw_text)
        decoded_path = unquote(parsed.path or "")

        if parsed.netloc and parsed.netloc.lower() != "localhost":
            return Path(f"//{parsed.netloc}{decoded_path}")

        if len(decoded_path) >= 3 and decoded_path[0] == "/" and decoded_path[2] == ":":
            decoded_path = decoded_path[1:]
        return Path(decoded_path)

    return Path(raw_text)
