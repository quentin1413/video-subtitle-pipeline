from __future__ import annotations

import json
import os
import shutil
import subprocess
import uuid
from pathlib import Path
import urllib.error
import urllib.request

from subtitle_pipeline.models import JobConfig, Segment, TranscriptionResult
from subtitle_pipeline.subtitles import normalize_text


class TranscriberError(RuntimeError):
    """Raised when subtitle transcription fails."""


def transcribe_audio(job: JobConfig, audio_path: Path, output_dir: Path) -> TranscriptionResult:
    if job.transcriber == "whisperx_cli":
        return whisperx_cli_transcribe(job, audio_path, output_dir)
    if job.transcriber == "openai_transcribe_diarize":
        return openai_transcribe_diarize(job, audio_path, output_dir)
    raise TranscriberError(f"Unsupported transcriber: {job.transcriber}")


def whisperx_cli_transcribe(job: JobConfig, audio_path: Path, output_dir: Path) -> TranscriptionResult:
    if not shutil.which(job.whisperx_bin):
        raise TranscriberError(
            f"WhisperX CLI not found: {job.whisperx_bin}. Install whisperx or change the transcriber."
        )

    output_dir.mkdir(parents=True, exist_ok=True)
    command = [
        job.whisperx_bin,
        str(audio_path),
        "--model",
        job.whisper_model,
        "--language",
        job.source_language,
        "--device",
        job.whisper_device,
        "--compute_type",
        job.whisper_compute_type,
        "--output_dir",
        str(output_dir),
        "--output_format",
        "json",
    ]
    command.extend(job.whisper_extra_args)

    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip() or "WhisperX failed."
        raise TranscriberError(detail)

    raw_path = output_dir / f"{audio_path.stem}.json"
    if not raw_path.exists():
        raise TranscriberError(f"WhisperX completed but did not produce JSON output: {raw_path}")

    payload = json.loads(raw_path.read_text(encoding="utf-8"))
    segments = build_segments_from_whisperx(payload)
    return TranscriptionResult(segments=segments, raw_path=raw_path, provider="whisperx_cli")


def openai_transcribe_diarize(job: JobConfig, audio_path: Path, output_dir: Path) -> TranscriptionResult:
    api_key = os.environ.get(job.openai_api_key_env)
    if not api_key:
        raise TranscriberError(
            f"Environment variable {job.openai_api_key_env} is not set for OpenAI transcription."
        )

    output_dir.mkdir(parents=True, exist_ok=True)
    endpoint = job.openai_base_url.rstrip("/") + "/audio/transcriptions"
    payload, content_type = build_multipart_payload(
        fields={
            "model": job.openai_transcription_model,
            "response_format": "diarized_json",
            "chunking_strategy": "auto",
        },
        file_field="file",
        file_path=audio_path,
    )
    request = urllib.request.Request(
        endpoint,
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": content_type,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=600) as response:
            body = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise TranscriberError(f"OpenAI transcription error: {detail}") from exc
    except urllib.error.URLError as exc:
        raise TranscriberError(f"OpenAI transcription unreachable: {exc}") from exc

    raw_path = output_dir / f"{audio_path.stem}.openai.diarized.json"
    raw_path.write_text(body, encoding="utf-8")

    payload_json = json.loads(body)
    segments = build_segments_from_openai(payload_json)
    return TranscriptionResult(
        segments=segments,
        raw_path=raw_path,
        provider="openai_transcribe_diarize",
    )


def build_segments_from_whisperx(payload: dict[str, object]) -> list[Segment]:
    raw_segments = payload.get("segments", [])
    segments: list[Segment] = []
    for index, item in enumerate(raw_segments, start=1):
        text = normalize_text(str(item.get("text", "")))
        if not text:
            continue
        start = float(item.get("start", 0.0))
        end = float(item.get("end", start))
        segments.append(
            Segment(
                index=index,
                start=start,
                end=end,
                text=text,
                speaker=item.get("speaker"),
                source="whisperx_cli",
            )
        )

    if not segments:
        raise TranscriberError("WhisperX returned no subtitle segments.")
    return segments


def build_segments_from_openai(payload: dict[str, object]) -> list[Segment]:
    raw_segments = payload.get("segments", [])
    segments: list[Segment] = []
    for index, item in enumerate(raw_segments, start=1):
        text = normalize_text(str(item.get("text", "")))
        if not text:
            continue
        start = float(item.get("start", 0.0))
        end = float(item.get("end", start))
        segments.append(
            Segment(
                index=index,
                start=start,
                end=end,
                text=text,
                speaker=item.get("speaker"),
                source="openai_transcribe_diarize",
            )
        )

    if not segments:
        raw_text = normalize_text(str(payload.get("text", "")))
        if raw_text:
            segments.append(
                Segment(
                    index=1,
                    start=0.0,
                    end=0.0,
                    text=raw_text,
                    source="openai_transcribe_diarize",
                )
            )

    if not segments:
        raise TranscriberError(
            "OpenAI transcription returned no subtitle segments. "
            "This usually means the clip contains no clearly recognizable spoken narration, "
            "or the audio is mostly music / ambience / low-confidence speech."
        )
    return segments


def build_multipart_payload(
    fields: dict[str, str],
    file_field: str,
    file_path: Path,
) -> tuple[bytes, str]:
    boundary = f"----SubtitlePipeline{uuid.uuid4().hex}"
    chunks: list[bytes] = []

    for name, value in fields.items():
        chunks.extend(
            [
                f"--{boundary}\r\n".encode("utf-8"),
                f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode("utf-8"),
                str(value).encode("utf-8"),
                b"\r\n",
            ]
        )

    chunks.extend(
        [
            f"--{boundary}\r\n".encode("utf-8"),
            (
                f'Content-Disposition: form-data; name="{file_field}"; '
                f'filename="{file_path.name}"\r\n'
            ).encode("utf-8"),
            b"Content-Type: application/octet-stream\r\n\r\n",
            file_path.read_bytes(),
            b"\r\n",
            f"--{boundary}--\r\n".encode("utf-8"),
        ]
    )
    content_type = f"multipart/form-data; boundary={boundary}"
    return b"".join(chunks), content_type
