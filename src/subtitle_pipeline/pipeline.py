from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Callable

from subtitle_pipeline.audio_separation import (
    AudioSeparationError,
    SeparationArtifacts,
    run_uvr5_separation,
)
from subtitle_pipeline.content_detection import copy_music_only_video, detect_music_only_video
from subtitle_pipeline.dubbing import (
    create_dubbed_audio,
    detect_qa_dual_voice_plan,
    resolve_effective_audio_mix_mode,
)
from subtitle_pipeline.ffmpeg_tools import (
    choose_subtitle_stream,
    detect_subtitle_streams,
    extract_audio,
    extract_subtitle_stream,
    mux_audio_track,
    mux_soft_subtitles,
    probe_media,
    run_command,
)
from subtitle_pipeline.models import JobConfig, JobPaths, Segment
from subtitle_pipeline.renderer import render_hard_subtitle_video
from subtitle_pipeline.subtitles import (
    normalize_text,
    parse_segments_json,
    parse_srt,
    refine_segments_for_subtitles,
    write_segments_json,
    write_srt,
)
from subtitle_pipeline.transcribers import transcribe_audio
from subtitle_pipeline.translators import translate_segments


class PipelineError(RuntimeError):
    """Raised when the end-to-end subtitle pipeline cannot complete."""


ProgressCallback = Callable[[str, str, str, dict[str, object] | None], None]
CancelCheck = Callable[[], None]


class PipelineCancelled(PipelineError):
    """Raised when the user stops an in-flight batch."""


def run_job(
    job: JobConfig,
    progress: ProgressCallback | None = None,
    cancel_check: CancelCheck | None = None,
) -> JobPaths:
    ensure_not_cancelled(cancel_check)
    try:
        input_exists = job.input_path.exists()
    except PermissionError as exc:
        raise PipelineError(
            f"Cannot access input video due to permission/share restrictions: {job.input_path}"
        ) from exc

    if not input_exists:
        raise PipelineError(f"Input video does not exist: {job.input_path}")

    paths = prepare_paths(job)
    emit_progress(progress, "source", "running", "Inspecting input video and subtitle tracks.")
    ensure_not_cancelled(cancel_check)
    probe_data = probe_media(job)
    subtitle_streams = detect_subtitle_streams(probe_data)

    music_only_decision = None
    try:
        music_only_decision = detect_music_only_video(job, probe_data)
    except Exception as exc:  # noqa: BLE001
        emit_progress(
            progress,
            "source",
            "running",
            "Music-only auto-skip check was inconclusive, so the video will continue through the normal pipeline.",
            {"music_detection_warning": str(exc)},
        )
    if music_only_decision is not None:
        if music_only_decision.should_skip:
            copied_path = copy_music_only_video(job)
            music_only_decision.copied_path = copied_path
            emit_progress(
                progress,
                "source",
                "done",
                "Detected a music-only / song-style video with no usable spoken narration. Copied it to the no-processing folder and skipped localization.",
                {
                    "skipped_copy": str(copied_path),
                    "skip_reason": music_only_decision.reason,
                },
            )
            emit_progress(progress, "translation", "skipped", "Skipped because this video was classified as music-only.")
            emit_progress(progress, "dubbing", "skipped", "Skipped because this video was classified as music-only.")
            emit_progress(progress, "hardsub", "skipped", "Skipped because this video was classified as music-only.")
            emit_progress(progress, "softsub", "skipped", "Skipped because this video was classified as music-only.")
            metadata = build_metadata(
                job=job,
                paths=paths,
                subtitle_streams=subtitle_streams,
                source_method="music_only_skip",
                dubbed_audio=None,
                dubbed_video=None,
                hard_subtitle_video=None,
                soft_subtitle_video=None,
                dubbing_metadata=[],
                skip_processing_reason=music_only_decision.reason,
                skip_copy_destination=str(copied_path),
                music_detection={
                    "label": music_only_decision.label,
                    "reason": music_only_decision.reason,
                    "transcript_text": music_only_decision.transcript_text,
                    "transcript_segment_count": music_only_decision.transcript_segment_count,
                    "sample_audio_path": str(music_only_decision.sample_audio_path) if music_only_decision.sample_audio_path else "",
                },
            )
            write_metadata(paths, metadata)
            emit_progress(progress, "metadata", "done", "Run metadata written to metadata.json.")
            return paths

        message = (
            "Music-only auto-skip check decided this video still needs normal subtitle processing."
            if music_only_decision.label == "narration_or_dialogue"
            else "Music-only auto-skip check was inconclusive, so the video will continue through the normal pipeline."
        )
        emit_progress(
            progress,
            "source",
            "running",
            message,
            {
                "music_detection_label": music_only_decision.label,
                "music_detection_reason": music_only_decision.reason,
            },
        )

    source_segments: list[Segment] | None = None
    source_method = "unknown"
    separation_artifacts: SeparationArtifacts | None = None
    auto_reference_audio_path: Path | None = None
    auto_reference_prompt_text = ""
    auto_reference_audio_by_role: dict[str, Path] = {}
    auto_reference_prompt_text_by_role: dict[str, str] = {}
    source_dual_voice_plan = detect_qa_dual_voice_plan(job, source_segments) if source_segments else None

    if paths.source_json.exists() and not job.overwrite:
        source_segments = refine_segments_for_subtitles(
            parse_segments_json(paths.source_json, source="cached_source_json"),
            language_hint=job.source_language,
        )
        if source_segments:
            source_method = "cached_source_json"
            emit_progress(
                progress,
                "source",
                "running",
                "Reusing previously extracted Chinese subtitles with speaker metadata.",
                {
                    "source_srt": str(paths.source_srt),
                    "source_json": str(paths.source_json),
                },
            )
    elif paths.source_srt.exists() and not job.overwrite:
        source_segments = refine_segments_for_subtitles(
            parse_srt(paths.source_srt, source="cached_source_srt"),
            language_hint=job.source_language,
        )
        if source_segments:
            source_method = "cached_source_srt"
            emit_progress(
                progress,
                "source",
                "running",
                "Reusing previously extracted Chinese subtitles.",
                {
                    "source_srt": str(paths.source_srt),
                    "source_json": str(paths.source_json),
                },
            )

    if source_segments is None and job.subtitle_mode in {"auto", "extract"}:
        selected_stream = choose_subtitle_stream(subtitle_streams, job.source_language)
        if selected_stream is not None:
            emit_progress(
                progress,
                "source",
                "running",
                f"Extracting embedded subtitle stream #{selected_stream.index}.",
            )
            extracted_source_srt = paths.work_dir / f"{job.id}.embedded.source.srt"
            extract_subtitle_stream(job, selected_stream, extracted_source_srt)
            source_segments = refine_segments_for_subtitles(
                parse_srt(extracted_source_srt),
                language_hint=job.source_language,
            )
            source_method = "embedded_subtitle"
        elif job.subtitle_mode == "extract":
            raise PipelineError("No text subtitle stream was found, but subtitle_mode='extract'.")

    if source_segments is None:
        ensure_not_cancelled(cancel_check)
        emit_progress(
            progress,
            "source",
            "running",
            "No reusable text subtitles were found. Falling back to speech transcription.",
        )
        extract_audio(job, paths.extracted_audio)
        ensure_not_cancelled(cancel_check)
        transcription = transcribe_audio(job, paths.extracted_audio, paths.work_dir)
        source_segments = refine_segments_for_subtitles(
            transcription.segments,
            language_hint=job.source_language,
        )
        source_method = transcription.provider

    write_srt(paths.source_srt, source_segments)
    write_segments_json(paths.source_json, source_segments)
    emit_progress(
        progress,
        "source",
        "done",
        "Chinese subtitle draft saved. You can inspect it before translation.",
        {
            "source_srt": str(paths.source_srt),
            "source_json": str(paths.source_json),
            "source_method": source_method,
        },
    )

    if should_stop_after(job, "source"):
        metadata = build_metadata(
            job=job,
            paths=paths,
            subtitle_streams=subtitle_streams,
            source_method=source_method,
            dubbed_audio=None,
            dubbed_video=None,
            hard_subtitle_video=None,
            soft_subtitle_video=None,
            dubbing_metadata=[],
            separation_artifacts=None,
        )
        write_metadata(paths, metadata)
        emit_progress(progress, "metadata", "done", "Stopped after source subtitle extraction.")
        return paths

    if should_run_audio_separation(job):
        ensure_not_cancelled(cancel_check)
        emit_progress(
            progress,
            "dubbing",
            "running",
            "Running local vocal/BGM separation. The separated BGM can be reused in the dubbed video, and the separated vocal can optionally become the GPT-SoVITS reference voice.",
        )
        try:
            separation_artifacts = run_uvr5_separation(
                workspace_root=(job.uvr_workspace_root or Path(r"F:\AI_Workspace")),
                input_path=job.input_path,
                output_root=paths.separation_root,
                primary_model=job.uvr_primary_model,
                cleanup_model=job.uvr_cleanup_model,
                skip_cleanup=job.uvr_skip_cleanup,
                output_format=job.uvr_output_format,
                overwrite=job.overwrite,
            )
        except AudioSeparationError as exc:
            raise PipelineError(f"Local vocal/BGM separation failed: {exc}") from exc

        if job.use_separated_vocal_as_reference:
            auto_reference_audio_path = separation_artifacts.reference_candidate_path
            auto_reference_prompt_text = derive_auto_reference_prompt_text(source_segments)
            try:
                auto_reference_audio_by_role, auto_reference_prompt_text_by_role = build_role_specific_auto_references(
                    job=job,
                    vocal_audio_path=separation_artifacts.final_vocal_file,
                    segments=source_segments,
                    dual_voice_plan=source_dual_voice_plan,
                    output_dir=paths.work_dir / "auto_role_refs",
                )
            except Exception as exc:  # noqa: BLE001
                raise PipelineError(f"Failed to prepare role-specific separated voice references: {exc}") from exc

            emit_progress(
                progress,
                "dubbing",
                "running",
            "Local vocal/BGM separation finished. The project will continue into English dubbing with the separated assets.",
                {
                    "separated_reference_audio": str(separation_artifacts.reference_candidate_path),
                    "separated_bgm_audio": str(separation_artifacts.primary_other_file),
                    "separation_summary_json": str(separation_artifacts.summary_path),
                    "role_reference_audio": {key: str(value) for key, value in auto_reference_audio_by_role.items()},
                },
            )

    emit_progress(progress, "translation", "running", "Translating subtitle segments into the target language.")
    if paths.target_json.exists() and not job.overwrite:
        translated_segments = refine_segments_for_subtitles(
            parse_segments_json(paths.target_json, source="cached_target_json"),
            language_hint=job.target_language,
        )
        emit_progress(
            progress,
            "translation",
            "running",
            "Reusing previously translated subtitle file with speaker metadata.",
            {
                "target_srt": str(paths.target_srt),
                "target_json": str(paths.target_json),
            },
        )
    elif paths.target_srt.exists() and not job.overwrite:
        translated_segments = refine_segments_for_subtitles(
            parse_srt(paths.target_srt, source="cached_target_srt"),
            language_hint=job.target_language,
        )
        emit_progress(
            progress,
            "translation",
            "running",
            "Reusing previously translated subtitle file.",
            {
                "target_srt": str(paths.target_srt),
                "target_json": str(paths.target_json),
            },
        )
    else:
        ensure_not_cancelled(cancel_check)
        translated_segments = refine_segments_for_subtitles(
            translate_segments(job, source_segments),
            language_hint=job.target_language,
        )
        write_segments_json(paths.target_json, translated_segments)

    write_srt(paths.target_srt, translated_segments)
    if not paths.target_json.exists() or job.overwrite:
        write_segments_json(paths.target_json, translated_segments)
    emit_progress(
        progress,
        "translation",
        "done",
        "Translated subtitle files saved.",
        {
            "target_srt": str(paths.target_srt),
            "target_json": str(paths.target_json),
        },
    )

    if should_stop_after(job, "translation"):
        metadata = build_metadata(
            job=job,
            paths=paths,
            subtitle_streams=subtitle_streams,
            source_method=source_method,
            dubbed_audio=None,
            dubbed_video=None,
            hard_subtitle_video=None,
            soft_subtitle_video=None,
            dubbing_metadata=[],
            separation_artifacts=separation_artifacts,
        )
        write_metadata(paths, metadata)
        emit_progress(progress, "metadata", "done", "Stopped after subtitle translation.")
        return paths

    output_video_source = job.input_path
    dubbed_video = None
    dubbed_audio = None
    dubbing_metadata: list[dict[str, object]] = []
    dual_voice_plan = None
    if job.render_dubbed_video:
        ensure_not_cancelled(cancel_check)
        emit_progress(progress, "dubbing", "running", "Generating English dubbing and mixing the new audio track.")
        dual_voice_plan = source_dual_voice_plan or detect_qa_dual_voice_plan(job, translated_segments)
        if dual_voice_plan is not None:
            emit_progress(
                progress,
                "dubbing",
                "running",
                "Detected a question-answer style dubbing pattern. The video will use separate question and answer voices.",
                {"dual_voice_plan": dual_voice_plan.to_dict()},
            )
        if should_reuse_dubbing_artifacts(job, paths):
            dubbed_clips = []
            emit_progress(
                progress,
                "dubbing",
                "running",
                "Reusing previously generated dubbing artifacts.",
                {
                    "dubbed_audio": str(paths.dubbed_audio),
                    "dubbed_video": str(paths.dubbed_video),
                },
            )
        else:
            prepare_regenerated_output(paths.dubbed_audio, overwrite=job.overwrite)
            prepare_regenerated_output(paths.dubbed_video, overwrite=job.overwrite)
            dubbed_clips = create_dubbed_audio(
                job=job,
                source_video=job.input_path,
                segments=translated_segments,
                tts_dir=paths.tts_dir,
                output_audio=paths.dubbed_audio,
                dual_voice_plan=dual_voice_plan,
                cancel_check=cancel_check,
                background_audio_path=(
                    separation_artifacts.primary_other_file
                    if separation_artifacts is not None and job.keep_separated_bgm_for_mix
                    else None
                ),
                auto_reference_audio_path=auto_reference_audio_path,
                auto_reference_prompt_text=auto_reference_prompt_text,
                auto_reference_audio_by_role=auto_reference_audio_by_role,
                auto_reference_prompt_text_by_role=auto_reference_prompt_text_by_role,
            )
            ensure_not_cancelled(cancel_check)
            mux_audio_track(
                ffmpeg_bin=job.ffmpeg_bin,
                source_video=job.input_path,
                audio_path=paths.dubbed_audio,
                output_path=paths.dubbed_video,
                overwrite=job.overwrite,
                audio_codec=job.dubbed_audio_codec,
            )
        output_video_source = paths.dubbed_video
        dubbed_audio = str(paths.dubbed_audio)
        dubbed_video = str(paths.dubbed_video)
        dubbing_metadata = [
            {
                "index": clip.index,
                "start": clip.start,
                "end": clip.end,
                "audio_path": str(clip.audio_path),
                "clip_duration": clip.clip_duration,
                "playback_speed": clip.playback_speed,
                "speaker": clip.speaker,
                "voice_role": clip.voice_role,
                "tts_voice": clip.tts_voice,
                "tts_voice_profile": clip.tts_voice_profile,
                "segment_indices": clip.segment_indices,
            }
            for clip in dubbed_clips
        ]
        emit_progress(
            progress,
            "dubbing",
            "done",
            "English dubbing artifacts saved.",
            {
                "dubbed_audio": dubbed_audio,
                "dubbed_video": dubbed_video,
            },
        )
    else:
        emit_progress(progress, "dubbing", "skipped", "English dubbing is disabled for this run.")

    if should_stop_after(job, "dubbing"):
        metadata = build_metadata(
            job=job,
            paths=paths,
            subtitle_streams=subtitle_streams,
            source_method=source_method,
            dubbed_audio=dubbed_audio,
            dubbed_video=dubbed_video,
            hard_subtitle_video=None,
            soft_subtitle_video=None,
            dubbing_metadata=dubbing_metadata,
            dual_voice_plan=dual_voice_plan.to_dict() if dual_voice_plan is not None else None,
            separation_artifacts=separation_artifacts,
        )
        write_metadata(paths, metadata)
        emit_progress(progress, "metadata", "done", "Stopped after dubbing stage.")
        return paths

    hard_subtitle_video = None
    if job.render_hard_subtitle_video:
        ensure_not_cancelled(cancel_check)
        emit_progress(progress, "hardsub", "running", "Rendering hard-subtitled MP4.")
        regenerate_hardsub = should_regenerate_output(
            paths.hard_subtitle_video,
            dependencies=[Path(output_video_source), paths.target_srt],
            overwrite=job.overwrite,
        )
        if regenerate_hardsub:
            prepare_regenerated_output(paths.hard_subtitle_video, overwrite=job.overwrite)
            render_hard_subtitle_video(
                job,
                output_video_source,
                paths.target_srt if job.overlay_subtitles else None,
                paths.hard_subtitle_video,
            )
        hard_subtitle_video = str(paths.hard_subtitle_video)
        emit_progress(
            progress,
            "hardsub",
            "done",
            "Hard-subtitled MP4 saved.",
            {"hard_subtitle_video": hard_subtitle_video},
        )
    else:
        emit_progress(progress, "hardsub", "skipped", "Hard subtitle rendering is disabled for this run.")

    soft_subtitle_video = None
    if job.render_soft_subtitle_video:
        ensure_not_cancelled(cancel_check)
        emit_progress(progress, "softsub", "running", "Muxing English soft subtitles into the output video.")
        regenerate_softsub = should_regenerate_output(
            paths.soft_subtitle_video,
            dependencies=[Path(output_video_source), paths.target_srt],
            overwrite=job.overwrite,
        )
        if regenerate_softsub:
            prepare_regenerated_output(paths.soft_subtitle_video, overwrite=job.overwrite)
            mux_soft_subtitles(
                ffmpeg_bin=job.ffmpeg_bin,
                source_video=output_video_source,
                subtitle_path=paths.target_srt,
                output_path=paths.soft_subtitle_video,
                overwrite=job.overwrite,
                language=job.target_language,
                keep_original_audio=not (not job.render_dubbed_video and job.audio_mix_mode == "mute_original"),
            )
        soft_subtitle_video = str(paths.soft_subtitle_video)
        emit_progress(
            progress,
            "softsub",
            "done",
            "Soft-subtitle MP4 saved.",
            {"soft_subtitle_video": soft_subtitle_video},
        )
    else:
        emit_progress(progress, "softsub", "skipped", "Soft subtitle rendering is disabled for this run.")

    metadata = build_metadata(
        job=job,
        paths=paths,
        subtitle_streams=subtitle_streams,
        source_method=source_method,
        dubbed_audio=dubbed_audio,
        dubbed_video=dubbed_video,
        hard_subtitle_video=hard_subtitle_video,
        soft_subtitle_video=soft_subtitle_video,
        dubbing_metadata=dubbing_metadata,
        dual_voice_plan=dual_voice_plan.to_dict() if dual_voice_plan is not None else None,
        separation_artifacts=separation_artifacts,
    )
    write_metadata(paths, metadata)
    emit_progress(progress, "metadata", "done", "Run metadata written to metadata.json.")
    return paths


def build_metadata(
    job: JobConfig,
    paths: JobPaths,
    subtitle_streams: list,
    source_method: str,
    dubbed_audio: str | None,
    dubbed_video: str | None,
    hard_subtitle_video: str | None,
    soft_subtitle_video: str | None,
    dubbing_metadata: list[dict[str, object]],
    dual_voice_plan: dict[str, object] | None = None,
    skip_processing_reason: str | None = None,
    skip_copy_destination: str | None = None,
    music_detection: dict[str, object] | None = None,
    separation_artifacts: SeparationArtifacts | None = None,
) -> dict[str, object]:
    return {
        "job_id": job.id,
        "input_path": str(job.input_path),
        "source_language": job.source_language,
        "target_language": job.target_language,
        "subtitle_mode": job.subtitle_mode,
        "source_method": source_method,
        "stop_after_stage": job.stop_after_stage,
        "translate_mode": job.translate_mode,
        "translate_fallback_to_chunked": job.translate_fallback_to_chunked,
        "translate_resume_chunked": job.translate_resume_chunked,
        "transcriber": job.transcriber,
        "translator": job.translator,
        "render_dubbed_video": job.render_dubbed_video,
        "render_hard_subtitle_video": job.render_hard_subtitle_video,
        "render_soft_subtitle_video": job.render_soft_subtitle_video,
        "enable_audio_separation": job.enable_audio_separation,
        "keep_separated_bgm_for_mix": job.keep_separated_bgm_for_mix,
        "use_separated_vocal_as_reference": job.use_separated_vocal_as_reference,
        "separated_bgm_volume": job.separated_bgm_volume,
        "requested_audio_mix_mode": job.audio_mix_mode,
        "effective_audio_mix_mode": resolve_effective_audio_mix_mode(job),
        "auto_skip_music_only": job.auto_skip_music_only,
        "subtitle_streams": [stream.to_dict() for stream in subtitle_streams],
        "skip_processing_reason": skip_processing_reason,
        "skip_copy_destination": skip_copy_destination,
        "music_detection": music_detection or {},
        "dual_voice_plan": dual_voice_plan or {},
        "dubbing_config": build_dubbing_config(job),
        "artifacts": {
            "source_srt": str(paths.source_srt),
            "target_srt": str(paths.target_srt),
            "source_json": str(paths.source_json),
            "target_json": str(paths.target_json),
            "extracted_audio": str(paths.extracted_audio),
            "dubbed_audio": dubbed_audio,
            "dubbed_video": dubbed_video,
            "hard_subtitle_video": hard_subtitle_video,
            "soft_subtitle_video": soft_subtitle_video,
        },
        "audio_separation": (
            {
                "run_root": str(separation_artifacts.run_root),
                "source_audio_path": str(separation_artifacts.source_audio_path),
                "primary_vocal_file": str(separation_artifacts.primary_vocal_file),
                "primary_other_file": str(separation_artifacts.primary_other_file),
                "final_vocal_file": str(separation_artifacts.final_vocal_file),
                "reference_candidate_path": str(separation_artifacts.reference_candidate_path),
                "summary_path": str(separation_artifacts.summary_path),
                "device": separation_artifacts.device,
                "primary_model": separation_artifacts.primary_model,
                "cleanup_model": separation_artifacts.cleanup_model,
            }
            if separation_artifacts is not None
            else {}
        ),
        "dubbing_chunks": dubbing_metadata,
    }


def write_metadata(paths: JobPaths, metadata: dict[str, object]) -> None:
    paths.metadata_json.write_text(json.dumps(metadata, indent=2), encoding="utf-8")


def should_stop_after(job: JobConfig, stage: str) -> bool:
    normalized = (job.stop_after_stage or "complete").strip().lower()
    aliases = {
        "source_subtitles": "source",
        "extract": "source",
        "dub": "dubbing",
        "full": "complete",
        "all": "complete",
    }
    normalized = aliases.get(normalized, normalized)
    return normalized == stage


def emit_progress(
    progress: ProgressCallback | None,
    stage: str,
    status: str,
    message: str,
    artifacts: dict[str, object] | None = None,
) -> None:
    if progress is None:
        return
    progress(stage, status, message, artifacts or None)


def ensure_not_cancelled(cancel_check: CancelCheck | None) -> None:
    if cancel_check is None:
        return
    cancel_check()


def should_regenerate_output(
    output_path: Path,
    *,
    dependencies: list[Path],
    overwrite: bool,
) -> bool:
    if overwrite or not output_path.exists():
        return True

    try:
        output_mtime = output_path.stat().st_mtime
    except OSError:
        return True

    for dependency in dependencies:
        if not dependency.exists():
            continue
        try:
            if dependency.stat().st_mtime > output_mtime:
                return True
        except OSError:
            continue
    return False


def prepare_regenerated_output(output_path: Path, *, overwrite: bool) -> None:
    if overwrite or not output_path.exists():
        return
    output_path.unlink()


def should_reuse_dubbing_artifacts(job: JobConfig, paths: JobPaths) -> bool:
    if job.overwrite:
        return False
    if not paths.dubbed_audio.exists() or not paths.dubbed_video.exists():
        return False
    if should_regenerate_output(
        paths.dubbed_audio,
        dependencies=[job.input_path, paths.target_srt],
        overwrite=False,
    ):
        return False
    if should_regenerate_output(
        paths.dubbed_video,
        dependencies=[job.input_path, paths.target_srt, paths.dubbed_audio],
        overwrite=False,
    ):
        return False

    metadata = read_existing_metadata(paths.metadata_json)
    if not metadata:
        return False
    if not metadata.get("render_dubbed_video"):
        return False
    if metadata.get("effective_audio_mix_mode") != resolve_effective_audio_mix_mode(job):
        return False
    if metadata.get("dubbing_config") != build_dubbing_config(job):
        return False
    return True


def read_existing_metadata(metadata_path: Path) -> dict[str, object]:
    if not metadata_path.exists():
        return {}
    try:
        return json.loads(metadata_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def build_dubbing_config(job: JobConfig) -> dict[str, object]:
    return {
        "tts_provider": job.tts_provider,
        "tts_model": job.tts_model,
        "tts_voice": job.tts_voice,
        "tts_voice_profile": job.tts_voice_profile,
        "tts_instructions": job.tts_instructions,
        "tts_response_format": job.tts_response_format,
        "gptsovits_api_url": job.gptsovits_api_url,
        "gptsovits_ref_audio_path": job.gptsovits_ref_audio_path,
        "gptsovits_prompt_text": job.gptsovits_prompt_text,
        "gptsovits_prompt_lang": job.gptsovits_prompt_lang,
        "gptsovits_text_lang": job.gptsovits_text_lang,
        "gptsovits_top_k": job.gptsovits_top_k,
        "gptsovits_top_p": job.gptsovits_top_p,
        "gptsovits_temperature": job.gptsovits_temperature,
        "gptsovits_text_split_method": job.gptsovits_text_split_method,
        "gptsovits_batch_size": job.gptsovits_batch_size,
        "gptsovits_speed_factor": job.gptsovits_speed_factor,
        "gptsovits_fragment_interval": job.gptsovits_fragment_interval,
        "gptsovits_media_type": job.gptsovits_media_type,
        "tts_timing_mode": job.tts_timing_mode,
        "tts_gain": job.tts_gain,
        "qa_dual_voice_mode": job.qa_dual_voice_mode,
        "qa_question_tts_voice": job.qa_question_tts_voice,
        "qa_question_tts_voice_profile": job.qa_question_tts_voice_profile,
        "qa_answer_tts_voice": job.qa_answer_tts_voice,
        "qa_answer_tts_voice_profile": job.qa_answer_tts_voice_profile,
        "qa_question_ref_audio_path": job.qa_question_ref_audio_path,
        "qa_question_prompt_text": job.qa_question_prompt_text,
        "qa_answer_ref_audio_path": job.qa_answer_ref_audio_path,
        "qa_answer_prompt_text": job.qa_answer_prompt_text,
        "qa_overlap_strategy": job.qa_overlap_strategy,
        "enable_audio_separation": job.enable_audio_separation,
        "keep_separated_bgm_for_mix": job.keep_separated_bgm_for_mix,
        "use_separated_vocal_as_reference": job.use_separated_vocal_as_reference,
        "separated_bgm_volume": job.separated_bgm_volume,
        "uvr_workspace_root": str(job.uvr_workspace_root) if job.uvr_workspace_root else "",
        "uvr_primary_model": job.uvr_primary_model,
        "uvr_cleanup_model": job.uvr_cleanup_model,
        "uvr_skip_cleanup": job.uvr_skip_cleanup,
        "uvr_output_format": job.uvr_output_format,
        "dubbed_audio_codec": job.dubbed_audio_codec,
        "audio_output_sample_rate": job.audio_output_sample_rate,
        "requested_audio_mix_mode": job.audio_mix_mode,
        "effective_audio_mix_mode": resolve_effective_audio_mix_mode(job),
        "original_audio_volume": job.original_audio_volume,
    }


def prepare_paths(job: JobConfig) -> JobPaths:
    job.job_dir.mkdir(parents=True, exist_ok=True)
    job.work_dir.mkdir(parents=True, exist_ok=True)
    final_output_dir = job.final_output_dir or job.job_dir
    final_output_dir.mkdir(parents=True, exist_ok=True)
    final_hardsub_name = f"{job.input_path.stem}.{job.output_container}"
    return JobPaths(
        job_dir=job.job_dir,
        work_dir=job.work_dir,
        tts_dir=job.work_dir / "tts",
        extracted_audio=job.work_dir / f"{job.id}.audio.wav",
        source_srt=job.job_dir / f"{job.id}.source.srt",
        target_srt=job.job_dir / f"{job.id}.{job.target_language}.srt",
        source_json=job.job_dir / f"{job.id}.source.json",
        target_json=job.job_dir / f"{job.id}.{job.target_language}.json",
        metadata_json=job.job_dir / "metadata.json",
        dubbed_audio=job.job_dir / f"{job.id}.dubbed.wav",
        dubbed_video=job.job_dir / f"{job.id}.dubbed.{job.output_container}",
        hard_subtitle_video=final_output_dir / final_hardsub_name,
        soft_subtitle_video=job.job_dir / f"{job.id}.softsub.{job.soft_subtitle_container}",
        separation_root=job.work_dir / "uvr5",
        separated_reference_audio=job.work_dir / "uvr5" / job.input_path.stem / f"reference_candidate.{job.uvr_output_format}",
        separated_bgm_audio=job.work_dir / "uvr5" / job.input_path.stem / "10_primary_other",
        separation_summary_json=job.work_dir / "uvr5" / job.input_path.stem / "run_summary.json",
    )


def should_run_audio_separation(job: JobConfig) -> bool:
    return (
        job.enable_audio_separation
        and job.render_dubbed_video
        and (job.keep_separated_bgm_for_mix or job.use_separated_vocal_as_reference)
    )


def derive_auto_reference_prompt_text(segments: list[Segment]) -> str:
    pieces: list[str] = []
    length = 0
    for segment in segments:
        text = normalize_text(segment.text)
        if not text:
            continue
        pieces.append(text)
        length += len(text)
        if length >= 28:
            break
    return "".join(pieces)[:48]


def build_role_specific_auto_references(
    *,
    job: JobConfig,
    vocal_audio_path: Path,
    segments: list[Segment],
    dual_voice_plan,
    output_dir: Path,
) -> tuple[dict[str, Path], dict[str, str]]:
    if dual_voice_plan is None:
        return {}, {}

    audio_by_role: dict[str, Path] = {}
    prompt_by_role: dict[str, str] = {}
    for role in ("question", "answer"):
        segment = select_best_role_reference_segment(segments, dual_voice_plan, role)
        if segment is None:
            continue
        prompt_text = normalize_text(segment.text)[:48]
        if not prompt_text:
            continue
        audio_by_role[role] = extract_role_reference_audio(
            job=job,
            vocal_audio_path=vocal_audio_path,
            segment=segment,
            role=role,
            output_dir=output_dir,
        )
        prompt_by_role[role] = prompt_text

    if not audio_by_role:
        return {}, {}
    return audio_by_role, prompt_by_role


def select_best_role_reference_segment(segments: list[Segment], dual_voice_plan, role: str) -> Segment | None:
    candidates: list[tuple[float, Segment]] = []
    for segment in segments:
        speaker = str(segment.speaker or "").strip()
        if not speaker:
            continue
        if dual_voice_plan.speaker_roles.get(speaker, "answer") != role:
            continue
        text = normalize_text(segment.text)
        if not text:
            continue
        duration = max(0.0, segment.end - segment.start)
        score = min(duration, 8.0) * 100.0 + min(len(text), 80)
        candidates.append((score, segment))
    if not candidates:
        return None
    candidates.sort(key=lambda item: item[0], reverse=True)
    return candidates[0][1]


def extract_role_reference_audio(
    *,
    job: JobConfig,
    vocal_audio_path: Path,
    segment: Segment,
    role: str,
    output_dir: Path,
) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    clip_start = max(0.0, float(segment.start))
    clip_duration = min(max(float(segment.end - segment.start), 0.8), 8.0)
    digest = hashlib.sha1(
        f"{vocal_audio_path.resolve()}|{role}|{clip_start:.3f}|{clip_duration:.3f}|{segment.index}".encode("utf-8")
    ).hexdigest()[:12]
    output_path = output_dir / f"{role}_{digest}.wav"
    if output_path.exists() and not job.overwrite:
        return output_path

    command = [
        job.ffmpeg_bin,
        "-y" if job.overwrite else "-n",
        "-ss",
        f"{clip_start:.3f}",
        "-t",
        f"{clip_duration:.3f}",
        "-i",
        str(vocal_audio_path),
        "-vn",
        "-ac",
        "1",
        "-ar",
        str(job.audio_sample_rate),
        "-c:a",
        "pcm_s16le",
        str(output_path),
    ]
    run_command(command)
    return output_path
