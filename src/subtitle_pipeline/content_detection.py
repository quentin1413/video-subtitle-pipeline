from __future__ import annotations

from dataclasses import dataclass
import json
import os
from pathlib import Path
import shutil
import urllib.error
import urllib.request

from subtitle_pipeline.ffmpeg_tools import (
    detect_subtitle_streams,
    extract_audio_excerpt,
    has_audio_stream,
    probe_duration,
)
from subtitle_pipeline.models import JobConfig
from subtitle_pipeline.transcribers import TranscriberError, transcribe_audio
from subtitle_pipeline.translators import TranslationError, extract_message_content, strip_code_fences


@dataclass(slots=True)
class MusicOnlyDecision:
    should_skip: bool
    reason: str
    label: str
    transcript_text: str
    transcript_segment_count: int
    sample_audio_path: Path | None = None
    copied_path: Path | None = None


def detect_music_only_video(job: JobConfig, probe_data: dict[str, object]) -> MusicOnlyDecision | None:
    if not job.auto_skip_music_only:
        return None

    subtitle_streams = detect_subtitle_streams(probe_data)
    if subtitle_streams:
        return MusicOnlyDecision(
            should_skip=False,
            reason="Embedded subtitle streams exist, so the video still needs normal processing.",
            label="process",
            transcript_text="",
            transcript_segment_count=0,
        )

    if not has_audio_stream(probe_data):
        return MusicOnlyDecision(
            should_skip=True,
            reason="No subtitle streams and no audio stream were found.",
            label="no_audio",
            transcript_text="",
            transcript_segment_count=0,
        )

    api_key = os.environ.get(job.openai_api_key_env, "").strip()
    if not api_key:
        return MusicOnlyDecision(
            should_skip=False,
            reason="OpenAI API key is unavailable, so music-only detection was skipped conservatively.",
            label="inconclusive",
            transcript_text="",
            transcript_segment_count=0,
        )

    sample_audio_path = job.work_dir / f"{job.id}.music_probe.wav"
    start_seconds = pick_probe_start_seconds(job, probe_data)
    extract_audio_excerpt(
        job,
        sample_audio_path,
        start_seconds=start_seconds,
        duration_seconds=max(6, job.music_probe_seconds),
    )

    transcript_text, segment_count = transcribe_probe(job, sample_audio_path)
    normalized_text = transcript_text.strip()
    if not normalized_text:
        return MusicOnlyDecision(
            should_skip=True,
            reason="No spoken transcript was detected in the sampled audio window.",
            label="no_speech",
            transcript_text="",
            transcript_segment_count=0,
            sample_audio_path=sample_audio_path,
        )

    label, reason = classify_transcript(job, api_key, normalized_text, segment_count)
    return MusicOnlyDecision(
        should_skip=label == "song_or_music_only",
        reason=reason,
        label=label,
        transcript_text=normalized_text,
        transcript_segment_count=segment_count,
        sample_audio_path=sample_audio_path,
    )


def copy_music_only_video(job: JobConfig) -> Path:
    if job.music_skip_copy_root is None:
        raise ValueError("music_skip_copy_root is required when auto_skip_music_only is enabled.")

    relative_root = job.music_skip_relative_to or job.input_path.parent
    try:
        relative_path = job.input_path.resolve().relative_to(relative_root.resolve())
    except ValueError:
        relative_path = Path(job.input_path.name)

    destination_root = job.music_skip_copy_root
    if job.music_skip_subfolder_name.strip():
        destination_root = destination_root / job.music_skip_subfolder_name.strip()

    destination = destination_root / relative_path
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists() and not job.overwrite:
        return destination
    shutil.copy2(job.input_path, destination)
    return destination


def pick_probe_start_seconds(job: JobConfig, probe_data: dict[str, object]) -> float:
    format_info = probe_data.get("format", {}) or {}
    duration_raw = format_info.get("duration")
    if duration_raw is None:
        duration_seconds = probe_duration(job.ffprobe_bin, job.input_path)
    else:
        duration_seconds = float(duration_raw)

    probe_seconds = max(6, job.music_probe_seconds)
    if duration_seconds <= probe_seconds + 1:
        return 0.0

    remaining = max(duration_seconds - probe_seconds, 0.0)
    offset_ratio = min(max(job.music_probe_offset_ratio, 0.0), 0.85)
    return remaining * offset_ratio


def transcribe_probe(job: JobConfig, sample_audio_path: Path) -> tuple[str, int]:
    probe_dir = job.work_dir / "music_probe"
    try:
        result = transcribe_audio(job, sample_audio_path, probe_dir)
    except TranscriberError as exc:
        message = str(exc).lower()
        if "returned no subtitle segments" in message or "returned no subtitle" in message:
            return "", 0
        raise

    text = " ".join(segment.text for segment in result.segments).strip()
    return text, len(result.segments)


def classify_transcript(job: JobConfig, api_key: str, transcript_text: str, segment_count: int) -> tuple[str, str]:
    endpoint = job.openai_base_url.rstrip("/") + "/chat/completions"
    system_prompt = (
        "You classify whether a short video audio excerpt is spoken narration/dialogue or only song/music. "
        "Return raw JSON only with keys 'label' and 'reason'. "
        "Allowed labels: 'narration_or_dialogue', 'song_or_music_only', 'uncertain'. "
        "Treat singing lyrics, hooks, chants, humming, and instrumental music as 'song_or_music_only'. "
        "If there is any real spoken explanation, storytelling, sales pitch, or dialogue, choose 'narration_or_dialogue'. "
        "If you cannot tell reliably, choose 'uncertain'."
    )
    payload = {
        "model": job.openai_model,
        "temperature": 0,
        "messages": [
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": (
                    f"Sample transcript segment count: {segment_count}\n"
                    "Transcript excerpt:\n"
                    f"{transcript_text}"
                ),
            },
        ],
    }
    request = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            body = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise TranslationError(f"Music-only classification API error: {detail}") from exc
    except urllib.error.URLError as exc:
        raise TranslationError(f"Music-only classification API unreachable: {exc}") from exc

    parsed = json.loads(body)
    raw_content = extract_message_content(parsed)
    cleaned = strip_code_fences(raw_content)
    result = json.loads(cleaned)
    label = str(result.get("label", "uncertain")).strip().lower()
    reason = str(result.get("reason", "")).strip() or "No classifier reason was returned."
    if label not in {"narration_or_dialogue", "song_or_music_only", "uncertain"}:
        label = "uncertain"
    return label, reason
