from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

from subtitle_pipeline.models import JobConfig, SubtitleStream, TEXT_SUBTITLE_CODECS


class ExternalToolError(RuntimeError):
    """Raised when ffmpeg, ffprobe, or another external tool fails."""


def ensure_binary_available(binary: str) -> None:
    if shutil.which(binary):
        return
    raise ExternalToolError(
        f"Required binary not found: {binary}. Add it to PATH or set it explicitly in the manifest."
    )


def probe_media(job: JobConfig) -> dict[str, object]:
    return probe_media_path(job.ffprobe_bin, job.input_path)


def probe_media_path(ffprobe_bin: str, input_path: Path) -> dict[str, object]:
    ensure_binary_available(ffprobe_bin)
    ensure_media_path_readable(input_path)
    command = [
        ffprobe_bin,
        "-v",
        "error",
        "-show_streams",
        "-show_format",
        "-print_format",
        "json",
        str(input_path),
    ]
    result = run_command(command)
    stdout_text = result.stdout.strip()
    if not stdout_text:
        raise ExternalToolError(f"ffprobe returned no JSON output for: {input_path}")
    try:
        return json.loads(stdout_text)
    except json.JSONDecodeError as exc:
        preview = stdout_text[:400]
        raise ExternalToolError(f"ffprobe returned invalid JSON for {input_path}: {preview}") from exc


def detect_subtitle_streams(probe_data: dict[str, object]) -> list[SubtitleStream]:
    streams: list[SubtitleStream] = []
    for stream in probe_data.get("streams", []):
        if stream.get("codec_type") != "subtitle":
            continue
        codec_name = str(stream.get("codec_name", "unknown"))
        tags = stream.get("tags", {}) or {}
        streams.append(
            SubtitleStream(
                index=int(stream.get("index", -1)),
                codec_name=codec_name,
                codec_type="subtitle",
                language=tags.get("language"),
                title=tags.get("title"),
                text_based=codec_name in TEXT_SUBTITLE_CODECS,
            )
        )
    return streams


def choose_subtitle_stream(streams: list[SubtitleStream], language_hint: str) -> SubtitleStream | None:
    text_streams = [stream for stream in streams if stream.text_based]
    if not text_streams:
        return None

    normalized_hint = normalize_language(language_hint)
    for stream in text_streams:
        if normalize_language(stream.language) == normalized_hint:
            return stream
    return text_streams[0]


def extract_subtitle_stream(job: JobConfig, stream: SubtitleStream, destination: Path) -> None:
    ensure_binary_available(job.ffmpeg_bin)
    destination.parent.mkdir(parents=True, exist_ok=True)
    command = [
        job.ffmpeg_bin,
        "-y" if job.overwrite else "-n",
        "-i",
        str(job.input_path),
        "-map",
        f"0:{stream.index}",
        "-c:s",
        "srt",
        str(destination),
    ]
    run_command(command)


def extract_audio(job: JobConfig, destination: Path) -> None:
    ensure_binary_available(job.ffmpeg_bin)
    destination.parent.mkdir(parents=True, exist_ok=True)
    command = [
        job.ffmpeg_bin,
        "-y" if job.overwrite else "-n",
        "-i",
        str(job.input_path),
        "-vn",
        "-ac",
        str(job.audio_channels),
        "-ar",
        str(job.audio_sample_rate),
        "-c:a",
        "pcm_s16le",
        str(destination),
    ]
    run_command(command)


def extract_audio_excerpt(
    job: JobConfig,
    destination: Path,
    *,
    start_seconds: float,
    duration_seconds: float,
) -> None:
    ensure_binary_available(job.ffmpeg_bin)
    destination.parent.mkdir(parents=True, exist_ok=True)
    command = [
        job.ffmpeg_bin,
        "-y" if job.overwrite else "-n",
        "-ss",
        f"{max(0.0, start_seconds):.3f}",
        "-t",
        f"{max(0.1, duration_seconds):.3f}",
        "-i",
        str(job.input_path),
        "-vn",
        "-ac",
        str(job.audio_channels),
        "-ar",
        str(job.audio_sample_rate),
        "-c:a",
        "pcm_s16le",
        str(destination),
    ]
    run_command(command)


def probe_duration(ffprobe_bin: str, input_path: Path) -> float:
    probe_data = probe_media_path(ffprobe_bin, input_path)
    duration = probe_data.get("format", {}).get("duration")
    if duration is None:
        raise ExternalToolError(f"Could not determine media duration: {input_path}")
    return float(duration)


def has_audio_stream(probe_data: dict[str, object]) -> bool:
    return any(stream.get("codec_type") == "audio" for stream in probe_data.get("streams", []))


def mux_audio_track(
    ffmpeg_bin: str,
    source_video: Path,
    audio_path: Path,
    output_path: Path,
    overwrite: bool,
    audio_codec: str,
) -> None:
    ensure_binary_available(ffmpeg_bin)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    command = [
        ffmpeg_bin,
        "-y" if overwrite else "-n",
        "-i",
        str(source_video),
        "-i",
        str(audio_path),
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-c:v",
        "copy",
        "-c:a",
        audio_codec,
        "-shortest",
    ]
    if output_path.suffix.lower() == ".mp4":
        command.extend(["-movflags", "+faststart"])
    command.append(str(output_path))
    run_command(command)


def mux_soft_subtitles(
    ffmpeg_bin: str,
    source_video: Path,
    subtitle_path: Path,
    output_path: Path,
    overwrite: bool,
    language: str,
    keep_original_audio: bool = True,
) -> None:
    ensure_binary_available(ffmpeg_bin)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    container = output_path.suffix.lower()
    if container == ".mp4":
        subtitle_codec = "mov_text"
    elif container == ".mkv":
        subtitle_codec = "srt"
    else:
        raise ExternalToolError(f"Unsupported soft subtitle container: {output_path.suffix}")

    command = [
        ffmpeg_bin,
        "-y" if overwrite else "-n",
        "-i",
        str(source_video),
        "-i",
        str(subtitle_path),
        "-map",
        "0:v",
        "-map",
        "1:0",
        "-c:v",
        "copy",
        "-c:s",
        subtitle_codec,
        "-metadata:s:s:0",
        f"language={language}",
    ]
    if keep_original_audio:
        command.extend([
            "-map",
            "0:a?",
            "-c:a",
            "copy",
        ])
    if container == ".mp4":
        command.extend(["-movflags", "+faststart"])
    command.append(str(output_path))
    run_command(command)


def run_command(command: list[str]) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(command, capture_output=True, text=False, check=False)
    stdout_text = decode_process_output(result.stdout)
    stderr_text = decode_process_output(result.stderr)
    if result.returncode != 0:
        stderr = stderr_text.strip()
        stdout = stdout_text.strip()
        message = stderr or stdout or "Unknown external tool error."
        raise ExternalToolError(message)
    return subprocess.CompletedProcess(
        args=result.args,
        returncode=result.returncode,
        stdout=stdout_text,
        stderr=stderr_text,
    )


def decode_process_output(raw: bytes | None) -> str:
    if raw is None:
        return ""
    for encoding in ("utf-8", "gb18030", "gbk"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def ensure_media_path_readable(input_path: Path) -> None:
    try:
        os.stat(input_path)
    except PermissionError as exc:
        raise ExternalToolError(
            f"Cannot read input path due to permission/share access restrictions: {input_path}"
        ) from exc
    except FileNotFoundError as exc:
        raise ExternalToolError(f"Input media path not found: {input_path}") from exc


def normalize_language(value: str | None) -> str:
    if not value:
        return ""
    lowered = value.lower()
    aliases = {
        "chi": "zh",
        "zho": "zh",
        "zh-cn": "zh",
        "zh-hans": "zh",
        "eng": "en",
        "en-us": "en",
        "en-gb": "en",
    }
    return aliases.get(lowered, lowered.split("-")[0])
