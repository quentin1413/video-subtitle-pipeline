from __future__ import annotations

from dataclasses import dataclass, field
import hashlib
import json
import logging
import os
from pathlib import Path
import re
import time
from typing import Callable
import urllib.error
import urllib.request

_logger = logging.getLogger("subtitle_pipeline.dubbing")

from subtitle_pipeline.ffmpeg_tools import (
    has_audio_stream,
    probe_duration,
    probe_media_path,
    run_command,
)
from subtitle_pipeline.models import JobConfig, Segment
from subtitle_pipeline.subtitles import normalize_text


VOICE_PROFILE_INSTRUCTIONS = {
    "cinematic_baritone": (
        "Speak in clear, natural English with a deep cinematic baritone. "
        "Sound grounded, warm, and powerful. Keep a compact pacing that fits subtitle timing. "
        "Avoid sounding like a cartoon trailer voice or imitating any specific real person."
    ),
    "warm_narrator": (
        "Speak in natural English with a warm, reassuring, premium narrator tone. "
        "Keep the delivery human, clear, and emotionally controlled."
    ),
    "neutral_explainer": (
        "Speak in natural English with a clean, confident, neutral explainer tone. "
        "Keep diction crisp and timing efficient."
    ),
    "soothing_female": (
        "Speak in natural English with a soft, healing, intimate female tone. "
        "Sound gentle, warm, and emotionally calming. Keep the delivery human and soothing, "
        "without sounding overly theatrical."
    ),
    "fast_energetic": (
        "Speak in clear, punchy English with high energy and a brisk tempo. "
        "Deliver each line with confidence and momentum, as if presenting fast-paced social media content. "
        "Keep sentences tight, avoid drawn-out pauses, and maintain a lively rhythm throughout. "
        "Sound enthusiastic but natural, never robotic."
    ),
    "rapid_storyteller": (
        "Speak in natural English with dynamic, engaging storytelling energy. "
        "Vary your pace — move quickly through informational lines and land key moments with brief emphasis. "
        "Keep the overall tempo upbeat and flowing. Sound like a skilled content creator who holds attention."
    ),
    "crisp_professional": (
        "Speak in natural English with a crisp, efficient, professional tone. "
        "Prioritize clarity and speed. Deliver information directly with minimal filler. "
        "Sound sharp, authoritative, and well-paced for dense informational content."
    ),
    "bright_female_fast": (
        "Speak in natural English with a bright, clear, upbeat female voice at a brisk pace. "
        "Sound energetic, articulate, and engaging. Keep the delivery quick but not rushed, "
        "with natural emphasis on key words. Perfect for lifestyle and knowledge content."
    ),
}

WORD_TOKEN_RE = re.compile(r"[A-Za-z0-9]+(?:['-][A-Za-z0-9]+)*")
CJK_CHAR_RE = re.compile(r"[\u3400-\u9fff\uF900-\uFAFF]")
DEFAULT_DUBBING_TIMING_MARGIN = 0.12
DEFAULT_DUBBING_MIN_WINDOW = 0.45
DEFAULT_ENGLISH_WORDS_PER_SECOND = 2.9
DEFAULT_LATIN_CHARS_PER_SECOND = 13.0
DEFAULT_CJK_CHARS_PER_SECOND = 5.6
DEFAULT_OVERFLOW_SPEED_HEADROOM = 0.25
MAX_OVERFLOW_SPEED_CAP = 1.85
LOCAL_GPT_SOVITS_DEFAULT_SPEED_CAP = 1.55
LOCAL_GPT_SOVITS_ANSWER_SPEED_CAP = 1.75
LOCAL_GPT_SOVITS_DEFAULT_TIMING_SAFETY = 1.18
LOCAL_GPT_SOVITS_ANSWER_TIMING_SAFETY = 1.35
LOCAL_GPT_SOVITS_GENERATION_SPEED_MIN = 0.94
LOCAL_GPT_SOVITS_ANSWER_GENERATION_SPEED_MIN = 0.96
LOCAL_GPT_SOVITS_GENERATION_SPEED_CAP = 1.08
LOCAL_GPT_SOVITS_ANSWER_GENERATION_SPEED_CAP = 1.14
LOCAL_GPT_SOVITS_SHORT_WINDOW_SECONDS = 1.35
LOCAL_GPT_SOVITS_RELAXED_MERGE_GAP = 0.34
LOCAL_GPT_SOVITS_RELAXED_ANSWER_MERGE_GAP = 0.42
OPENAI_TTS_VOICES = {"alloy", "echo", "fable", "nova", "onyx", "shimmer", "cedar", "marin"}
OPENAI_TTS_PROFILE_FALLBACKS = {
    "cinematic_baritone": "cedar",
    "warm_narrator": "marin",
    "neutral_explainer": "alloy",
    "soothing_female": "shimmer",
    "fast_energetic": "nova",
    "rapid_storyteller": "fable",
    "crisp_professional": "echo",
    "bright_female_fast": "nova",
}
GPT_SOVITS_MIN_REF_DURATION = 3.0
GPT_SOVITS_MAX_REF_DURATION = 10.0
GPT_SOVITS_TARGET_REF_DURATION = 8.0
GPT_SOVITS_PADDED_REF_DURATION = 3.2


@dataclass(slots=True)
class DubbingChunk:
    index: int
    start: float
    end: float
    text: str
    speaker: str | None = None
    voice_role: str = "default"
    segment_indices: list[int] = field(default_factory=list)


@dataclass(slots=True)
class DubbedClip:
    index: int
    start: float
    end: float
    text: str
    audio_path: Path
    clip_duration: float
    playback_speed: float
    speaker: str | None = None
    voice_role: str = "default"
    tts_voice: str = ""
    tts_voice_profile: str = ""
    segment_indices: list[int] = field(default_factory=list)


@dataclass(slots=True)
class QADualVoicePlan:
    answer_speaker: str
    question_speakers: list[str] = field(default_factory=list)
    speaker_roles: dict[str, str] = field(default_factory=dict)
    reason: str = ""

    def to_dict(self) -> dict[str, object]:
        return {
            "answer_speaker": self.answer_speaker,
            "question_speakers": list(self.question_speakers),
            "speaker_roles": dict(self.speaker_roles),
            "reason": self.reason,
        }


class DubbingError(RuntimeError):
    """Raised when TTS generation or audio mixing fails."""


CancelCheck = Callable[[], None]


def create_dubbed_audio(
    job: JobConfig,
    source_video: Path,
    segments: list[Segment],
    tts_dir: Path,
    output_audio: Path,
    dual_voice_plan: QADualVoicePlan | None = None,
    cancel_check: CancelCheck | None = None,
    background_audio_path: Path | None = None,
    auto_reference_audio_path: Path | None = None,
    auto_reference_prompt_text: str = "",
    auto_reference_audio_by_role: dict[str, Path] | None = None,
    auto_reference_prompt_text_by_role: dict[str, str] | None = None,
) -> list[DubbedClip]:
    plan = dual_voice_plan or detect_qa_dual_voice_plan(job, segments)
    chunks = merge_segments_for_dubbing(job, segments, plan)
    apply_dual_voice_overlap_strategy(job, chunks, plan)
    if not chunks:
        raise DubbingError("No translated segments available for dubbing.")

    tts_dir.mkdir(parents=True, exist_ok=True)

    effective_tts_provider: str | None = None
    # Pre-flight GPT-SoVITS once so we can either use it or fall back before we
    # start iterating over potentially dozens of subtitle chunks.
    if normalize_tts_provider(job.tts_provider) == "gptsovits_local_api":
        if not _probe_gptsovits_service(job.gptsovits_api_url):
            api_key = os.environ.get(job.openai_api_key_env, "").strip()
            if api_key:
                effective_tts_provider = "openai_speech"
                _logger.warning(
                    "GPT-SoVITS service is not reachable at %s. Falling back to OpenAI TTS for this job; "
                    "the GPT-SoVITS reference audio will be ignored.",
                    job.gptsovits_api_url,
                )
            else:
                raise DubbingError(
                    f"GPT-SoVITS service is not reachable at {job.gptsovits_api_url}. "
                    "Please start the GPT-SoVITS API server before running the dubbing stage, "
                    f"or save {job.openai_api_key_env} so the job can fall back to OpenAI TTS."
                )
        else:
            _logger.info("GPT-SoVITS service reachable at %s — starting TTS generation.", job.gptsovits_api_url)

    clips: list[DubbedClip] = []
    for chunk in chunks:
        if cancel_check is not None:
            cancel_check()
        clip_path = tts_dir / f"{chunk.index:04d}.{job.tts_response_format}"
        voice, voice_profile = resolve_chunk_tts_settings(job, chunk)
        ref_audio_path = auto_reference_audio_path
        ref_prompt_text = auto_reference_prompt_text
        if auto_reference_audio_by_role:
            role_key = chunk.voice_role if chunk.voice_role in auto_reference_audio_by_role else "default"
            if role_key in auto_reference_audio_by_role:
                ref_audio_path = auto_reference_audio_by_role[role_key]
                if auto_reference_prompt_text_by_role is not None:
                    ref_prompt_text = auto_reference_prompt_text_by_role.get(role_key, ref_prompt_text)
        synthesize_speech(
            job,
            chunk.text,
            clip_path,
            voice=voice,
            voice_profile=voice_profile,
            voice_role=chunk.voice_role,
            auto_reference_audio_path=ref_audio_path,
            auto_reference_prompt_text=ref_prompt_text,
            target_duration=max(chunk.end - chunk.start, DEFAULT_DUBBING_MIN_WINDOW),
            effective_provider=effective_tts_provider,
        )
        # Brief cooldown after each GPT-SoVITS call to let the GPU breathe and
        # prevent memory pressure from accumulating across many subtitle segments.
        if effective_tts_provider is None and normalize_tts_provider(job.tts_provider) == "gptsovits_local_api":
            time.sleep(0.5)
        clip_duration = probe_duration(job.ffprobe_bin, clip_path)
        timing_speed_limit = resolve_timing_speed_limit(job, voice_role=chunk.voice_role)
        playback_speed = compute_playback_speed(
            clip_duration,
            chunk.end - chunk.start,
            timing_speed_limit,
        )
        clips.append(
            DubbedClip(
                index=chunk.index,
                start=chunk.start,
                end=chunk.end,
                text=chunk.text,
                speaker=chunk.speaker,
                voice_role=chunk.voice_role,
                tts_voice=voice,
                tts_voice_profile=voice_profile,
                audio_path=clip_path,
                clip_duration=clip_duration,
                playback_speed=playback_speed,
                segment_indices=list(chunk.segment_indices),
            )
        )

    tighten_same_voice_clip_timing(job, clips)

    if cancel_check is not None:
        cancel_check()
    mix_dubbed_audio(job, source_video, clips, output_audio, background_audio_path=background_audio_path)
    return clips


def merge_segments_for_dubbing(
    job: JobConfig,
    segments: list[Segment],
    dual_voice_plan: QADualVoicePlan | None = None,
) -> list[DubbingChunk]:
    merged: list[DubbingChunk] = []
    current: DubbingChunk | None = None

    ordered_segments = sorted(segments, key=lambda item: (item.start, item.end, item.index))
    for segment in ordered_segments:
        text = normalize_text(segment.text)
        if not text:
            continue
        voice_role = resolve_segment_voice_role(segment, dual_voice_plan)
        if current is None:
            current = DubbingChunk(
                index=len(merged) + 1,
                start=segment.start,
                end=segment.end,
                text=text,
                speaker=segment.speaker,
                voice_role=voice_role,
                segment_indices=[segment.index],
            )
            continue

        gap = segment.start - current.end
        proposed_text = join_chunk_text(current.text, text)
        proposed_duration = segment.end - current.start
        same_role = current.voice_role == voice_role
        same_speaker = dual_voice_plan is None or current.speaker == segment.speaker
        chunk_duration_limit = resolve_chunk_duration_limit(job, voice_role=voice_role)
        chunk_chars_limit = resolve_chunk_char_limit(job, voice_role=voice_role)
        merge_gap_limit = resolve_merge_gap_limit(
            job,
            current=current,
            next_text=text,
            next_start=segment.start,
            next_end=segment.end,
            voice_role=voice_role,
        )
        if (
            gap <= merge_gap_limit
            and proposed_duration <= chunk_duration_limit
            and len(proposed_text) <= chunk_chars_limit
            and same_role
            and same_speaker
            and can_fit_dubbing_window(job, proposed_text, proposed_duration, voice_role=voice_role)
        ):
            current.end = segment.end
            current.text = proposed_text
            current.segment_indices.append(segment.index)
        else:
            merged.append(current)
            current = DubbingChunk(
                index=len(merged) + 1,
                start=segment.start,
                end=segment.end,
                text=text,
                speaker=segment.speaker,
                voice_role=voice_role,
                segment_indices=[segment.index],
            )

    if current is not None:
        merged.append(current)
    return merged


def synthesize_speech(
    job: JobConfig,
    text: str,
    output_path: Path,
    *,
    voice: str | None = None,
    voice_profile: str | None = None,
    voice_role: str = "default",
    auto_reference_audio_path: Path | None = None,
    auto_reference_prompt_text: str = "",
    target_duration: float | None = None,
    effective_provider: str | None = None,
) -> None:
    provider = (effective_provider or normalize_tts_provider(job.tts_provider)).strip().lower()
    request_cache_path = output_path.with_suffix(output_path.suffix + ".request.json")
    if provider == "openai_speech":
        api_key = os.environ.get(job.openai_api_key_env)
        if not api_key:
            raise DubbingError(f"Environment variable {job.openai_api_key_env} is not set for TTS.")
        voice_name = resolve_openai_tts_voice(job, voice, voice_profile=voice_profile, voice_role=voice_role)

        request_payload = {
            "provider": provider,
            "base_url": job.openai_base_url,
            "model": job.tts_model,
            "voice": voice_name,
            "text": text,
            "instructions": build_tts_instructions(job, voice_profile=voice_profile, voice_role=voice_role),
            "response_format": job.tts_response_format,
        }
        if output_path.exists() and not job.overwrite and tts_request_cache_matches(request_cache_path, request_payload):
            return
        audio_bytes = request_openai_speech_bytes(
            api_key=api_key,
            base_url=str(request_payload["base_url"]),
            model=str(request_payload["model"]),
            voice=str(request_payload["voice"]),
            text=str(request_payload["text"]),
            instructions=str(request_payload["instructions"]),
            response_format=str(request_payload["response_format"]),
        )
    elif provider == "gptsovits_local_api":
        request_payload = {
            "provider": provider,
            "endpoint": job.gptsovits_api_url,
            "payload": build_gptsovits_request_payload(
                job,
                text,
                voice_role=voice_role,
                auto_reference_audio_path=auto_reference_audio_path,
                auto_reference_prompt_text=auto_reference_prompt_text,
                target_duration=target_duration,
            ),
        }
        if output_path.exists() and not job.overwrite and tts_request_cache_matches(request_cache_path, request_payload):
            return
        try:
            audio_bytes = request_gptsovits_speech_bytes(
                endpoint=job.gptsovits_api_url,
                payload=dict(request_payload["payload"]),
            )
        except DubbingError as exc:
            api_key = os.environ.get(job.openai_api_key_env, "").strip()
            if not api_key:
                raise
            fallback_voice = resolve_openai_tts_voice(job, voice, voice_profile=voice_profile, voice_role=voice_role)
            _logger.warning(
                "GPT-SoVITS chunk synthesis failed (%s). Falling back to OpenAI TTS for this chunk.",
                exc,
            )
            request_payload = {
                "provider": "openai_speech",
                "base_url": job.openai_base_url,
                "model": job.tts_model,
                "voice": fallback_voice,
                "text": text,
                "instructions": build_tts_instructions(job, voice_profile=voice_profile, voice_role=voice_role),
                "response_format": job.tts_response_format,
            }
            audio_bytes = request_openai_speech_bytes(
                api_key=api_key,
                base_url=str(request_payload["base_url"]),
                model=str(request_payload["model"]),
                voice=str(request_payload["voice"]),
                text=str(request_payload["text"]),
                instructions=str(request_payload["instructions"]),
                response_format=str(request_payload["response_format"]),
            )
    else:
        raise DubbingError(f"Unsupported TTS provider: {job.tts_provider}")

    output_path.write_bytes(audio_bytes)
    write_tts_request_cache(request_cache_path, request_payload)


def request_openai_speech_bytes(
    *,
    api_key: str,
    base_url: str,
    model: str,
    voice: str,
    text: str,
    instructions: str,
    response_format: str,
) -> bytes:
    endpoint = base_url.rstrip("/") + "/audio/speech"
    payload = {
        "model": model,
        "voice": voice,
        "input": text,
        "instructions": instructions,
        "response_format": response_format,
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
        with urllib.request.urlopen(request, timeout=300) as response:
            return response.read()
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise DubbingError(f"TTS API error: {detail}") from exc
    except urllib.error.URLError as exc:
        raise DubbingError(f"TTS API unreachable: {exc}") from exc


_GPTSOVITS_RETRY_DELAYS = [5, 15, 30, 60, 120]  # seconds between retries


def _probe_gptsovits_service(endpoint: str) -> bool:
    """Return True if the GPT-SoVITS service responds on *endpoint* within 3 s."""
    try:
        req = urllib.request.Request(endpoint, method="GET")
        with urllib.request.urlopen(req, timeout=3):
            return True
    except urllib.error.HTTPError:
        # Any HTTP error (4xx/5xx) still means the server is up and listening.
        return True
    except Exception:  # noqa: BLE001
        return False


def _is_connection_refused(exc: urllib.error.URLError) -> bool:
    """Return True when the error is WinError 10061 / ECONNREFUSED (service not running)."""
    reason = getattr(exc, "reason", None)
    if isinstance(reason, OSError):
        # errno 111 = Linux ECONNREFUSED, 61 = macOS, 10061 = Windows
        if getattr(reason, "errno", None) in (61, 111, 10061):
            return True
    msg = str(exc).lower()
    return "connection refused" in msg or "10061" in msg or "econnrefused" in msg


def request_gptsovits_speech_bytes(*, endpoint: str, payload: dict[str, object]) -> bytes:
    """POST to GPT-SoVITS TTS endpoint with automatic retry on connection-refused errors.

    WinError 10061 means the service process is not listening on the port —
    it may have crashed under sustained GPU load.  We wait progressively longer
    between retries to give it time to recover (or for the user to restart it).
    """
    last_exc: urllib.error.URLError | None = None
    for attempt, retry_delay in enumerate([0] + _GPTSOVITS_RETRY_DELAYS):
        if retry_delay:
            _logger.warning(
                "GPT-SoVITS service is not reachable (attempt %d/%d). "
                "Waiting %ds before retrying — please check that the service is still running.",
                attempt,
                len(_GPTSOVITS_RETRY_DELAYS) + 1,
                retry_delay,
            )
            time.sleep(retry_delay)

        request = urllib.request.Request(
            endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=600) as response:
                content_type = response.headers.get("Content-Type", "")
                body = response.read()
                if "application/json" in content_type.lower():
                    detail = body.decode("utf-8", errors="replace")
                    raise DubbingError(f"GPT-SoVITS API returned JSON instead of audio: {detail}")
                return body
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise DubbingError(f"GPT-SoVITS API error: {detail}") from exc
        except urllib.error.URLError as exc:
            if _is_connection_refused(exc) and attempt < len(_GPTSOVITS_RETRY_DELAYS):
                last_exc = exc
                continue  # retry after delay
            raise DubbingError(f"GPT-SoVITS API unreachable: {exc}") from exc

    raise DubbingError(
        f"GPT-SoVITS API unreachable after {len(_GPTSOVITS_RETRY_DELAYS) + 1} attempts. "
        f"Last error: {last_exc}"
    ) from last_exc


def tts_request_cache_matches(cache_path: Path, payload: dict[str, object]) -> bool:
    if not cache_path.exists():
        return False
    try:
        cached_payload = json.loads(cache_path.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return False
    return cached_payload == payload


def write_tts_request_cache(cache_path: Path, payload: dict[str, object]) -> None:
    cache_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def mix_dubbed_audio(
    job: JobConfig,
    source_video: Path,
    clips: list[DubbedClip],
    output_audio: Path,
    *,
    background_audio_path: Path | None = None,
) -> None:
    if not clips:
        raise DubbingError("No dubbed clips were generated.")

    output_audio.parent.mkdir(parents=True, exist_ok=True)
    base_audio_source = background_audio_path or source_video
    command = [
        job.ffmpeg_bin,
        "-y" if job.overwrite else "-n",
        "-i",
        str(base_audio_source),
    ]
    for clip in clips:
        command.extend(["-i", str(clip.audio_path)])

    probe_data = probe_media_path(job.ffprobe_bin, base_audio_source)
    mix_inputs: list[str] = []
    filter_lines: list[str] = []
    audio_mix_mode = resolve_effective_audio_mix_mode(job)

    if audio_mix_mode == "duck_original":
        if has_audio_stream(probe_data):
            filter_lines.append(
                f"[0:a]aresample={job.audio_output_sample_rate},volume={job.original_audio_volume}[bg0]"
            )
            mix_inputs.append("[bg0]")
    elif audio_mix_mode == "tts_with_separated_bgm":
        if has_audio_stream(probe_data):
            filter_lines.append(
                f"[0:a]aresample={job.audio_output_sample_rate},volume={job.separated_bgm_volume}[bg0]"
            )
            mix_inputs.append("[bg0]")
    elif audio_mix_mode != "tts_only":
        raise DubbingError(f"Unsupported audio_mix_mode: {audio_mix_mode}")

    for input_index, clip in enumerate(clips, start=1):
        delay_ms = max(0, int(round(clip.start * 1000)))
        window_duration = max(clip.end - clip.start, DEFAULT_DUBBING_MIN_WINDOW)
        filter_parts = [f"[{input_index}:a]aresample={job.audio_output_sample_rate}"]
        atempo_chain = build_atempo_chain(clip.playback_speed)
        if atempo_chain:
            filter_parts.append(atempo_chain)
        # Hard-trim each clip so it never bleeds past its subtitle window.
        # This prevents audio overlap when atempo speed-up is insufficient.
        filter_parts.append(f"atrim=end={window_duration:.4f}")
        filter_parts.append(f"volume={job.tts_gain}")
        filter_parts.append(f"adelay={delay_ms}:all=1")
        label = f"[dub{input_index}]"
        filter_lines.append(",".join(filter_parts) + label)
        mix_inputs.append(label)

    if not mix_inputs:
        raise DubbingError("Audio mix could not be built because no audio inputs were available.")

    filter_lines.append(
        "".join(mix_inputs)
        + f"amix=inputs={len(mix_inputs)}:normalize=0:dropout_transition=0,"
        + "alimiter=limit=0.95[aout]"
    )

    command.extend(
        [
            "-filter_complex",
            ";".join(filter_lines),
            "-map",
            "[aout]",
            "-c:a",
            "pcm_s16le",
            str(output_audio),
        ]
    )

    try:
        run_command(command)
    except RuntimeError as exc:
        raise DubbingError(str(exc)) from exc


def build_tts_instructions(
    job: JobConfig,
    *,
    voice_profile: str | None = None,
    voice_role: str = "default",
) -> str:
    profile_text = VOICE_PROFILE_INSTRUCTIONS.get(
        voice_profile or job.tts_voice_profile,
        VOICE_PROFILE_INSTRUCTIONS["cinematic_baritone"],
    )
    role_hint = ""
    if voice_role == "question":
        role_hint = " Deliver each line as a short, curious question with compact pacing."
    elif voice_role == "answer":
        role_hint = " Deliver each line as a confident, informative answer with clear emphasis."
    if job.tts_instructions.strip():
        return profile_text + role_hint + " " + job.tts_instructions.strip()
    return profile_text + role_hint


def build_gptsovits_request_payload(
    job: JobConfig,
    text: str,
    *,
    voice_role: str,
    auto_reference_audio_path: Path | None = None,
    auto_reference_prompt_text: str = "",
    target_duration: float | None = None,
) -> dict[str, object]:
    ref_audio_path, prompt_text = resolve_gptsovits_reference(
        job,
        voice_role,
        auto_reference_audio_path=auto_reference_audio_path,
        auto_reference_prompt_text=auto_reference_prompt_text,
    )
    if not ref_audio_path.strip():
        raise DubbingError(
            "GPT-SoVITS requires a reference audio path. "
            "Set gptsovits_ref_audio_path, or set the role-specific question/answer reference audio path."
        )
    prepared_ref_audio_path, prepared_prompt_text = prepare_gptsovits_reference_audio(
        job=job,
        source_audio_path=Path(ref_audio_path),
        prompt_text=prompt_text,
        voice_role=voice_role,
    )

    payload = {
        "text": text,
        "text_lang": resolve_gptsovits_text_lang(job),
        "ref_audio_path": str(prepared_ref_audio_path),
        "prompt_lang": (job.gptsovits_prompt_lang or job.source_language or "zh").strip(),
        "prompt_text": prepared_prompt_text,
        "top_k": max(1, int(job.gptsovits_top_k)),
        "top_p": max(0.0, float(job.gptsovits_top_p)),
        "temperature": max(0.0, float(job.gptsovits_temperature)),
        "text_split_method": (job.gptsovits_text_split_method or "cut5").strip(),
        "batch_size": max(1, int(job.gptsovits_batch_size)),
        "speed_factor": resolve_gptsovits_generation_speed(
            job,
            text,
            voice_role=voice_role,
            target_duration=target_duration,
        ),
        "fragment_interval": max(0.0, float(job.gptsovits_fragment_interval)),
        "media_type": (job.gptsovits_media_type or job.tts_response_format or "wav").strip(),
        "parallel_infer": True,
    }

    # Diagnostic log for GPT-SoVITS request debugging.
    _logger.info(
        "GPT-SoVITS request [role=%s]: text_lang=%s, prompt_lang=%s, "
        "ref_audio=%s, prompt_text_len=%d, target_text_len=%d, "
        "speed_factor=%.3f, target_duration=%.2f",
        voice_role,
        payload["text_lang"],
        payload["prompt_lang"],
        prepared_ref_audio_path.name if isinstance(prepared_ref_audio_path, Path) else str(prepared_ref_audio_path),
        len(prepared_prompt_text),
        len(text),
        float(payload["speed_factor"]),
        target_duration or 0.0,
    )
    if not prepared_prompt_text.strip():
        _logger.warning(
            "GPT-SoVITS prompt_text is EMPTY for role=%s. "
            "This usually causes garbled/stuttered output. "
            "Please provide the exact transcript of the reference audio.",
            voice_role,
        )

    return payload


def resolve_gptsovits_reference(
    job: JobConfig,
    voice_role: str,
    *,
    auto_reference_audio_path: Path | None = None,
    auto_reference_prompt_text: str = "",
) -> tuple[str, str]:
    if job.use_separated_vocal_as_reference and auto_reference_audio_path is not None:
        return str(auto_reference_audio_path), auto_reference_prompt_text.strip()
    if voice_role == "question":
        result = (
            (job.qa_question_ref_audio_path or job.gptsovits_ref_audio_path).strip(),
            (job.qa_question_prompt_text or job.gptsovits_prompt_text).strip(),
        )
        if result[0]:
            return result
    elif voice_role == "answer":
        result = (
            (job.qa_answer_ref_audio_path or job.gptsovits_ref_audio_path).strip(),
            (job.qa_answer_prompt_text or job.gptsovits_prompt_text).strip(),
        )
        if result[0]:
            return result
    else:
        result = job.gptsovits_ref_audio_path.strip(), job.gptsovits_prompt_text.strip()
        if result[0]:
            return result
    if auto_reference_audio_path is not None:
        return str(auto_reference_audio_path), auto_reference_prompt_text.strip()
    return "", auto_reference_prompt_text.strip()


def prepare_gptsovits_reference_audio(
    *,
    job: JobConfig,
    source_audio_path: Path,
    prompt_text: str,
    voice_role: str,
) -> tuple[Path, str]:
    source_audio_path = source_audio_path.resolve()
    if not source_audio_path.exists():
        raise DubbingError(f"GPT-SoVITS reference audio was not found: {source_audio_path}")

    duration = probe_duration(job.ffprobe_bin, source_audio_path)
    prepared_prompt_text = prompt_text.strip()
    clip_start = 0.0
    clip_duration = duration
    requires_padding = False
    original_prompt_text = prepared_prompt_text

    if duration > GPT_SOVITS_MAX_REF_DURATION:
        clip_duration = GPT_SOVITS_TARGET_REF_DURATION
        prepared_prompt_text = select_reference_prompt_excerpt(prepared_prompt_text)
    elif duration < GPT_SOVITS_MIN_REF_DURATION:
        clip_duration = GPT_SOVITS_PADDED_REF_DURATION
        requires_padding = True

    # Diagnostic log for reference audio preparation.
    _logger.info(
        "GPT-SoVITS ref audio prep [role=%s]: source=%s, duration=%.2fs, "
        "clip_start=%.1fs, clip_duration=%.1fs, "
        "original_prompt_text_len=%d, prepared_prompt_text_len=%d, "
        "prepared_prompt_text=%r",
        voice_role,
        source_audio_path.name,
        duration,
        clip_start,
        clip_duration,
        len(original_prompt_text),
        len(prepared_prompt_text),
        prepared_prompt_text[:120],
    )

    cache_dir = job.work_dir / "gptsovits_refs"
    cache_dir.mkdir(parents=True, exist_ok=True)
    safe_role = re.sub(r"[^a-z0-9_-]+", "_", (voice_role or "default").strip().lower())
    digest_source = f"{source_audio_path}|{clip_start:.3f}|{clip_duration:.3f}|{requires_padding}"
    digest = hashlib.sha1(digest_source.encode("utf-8")).hexdigest()[:12]
    prepared_path = cache_dir / f"{safe_role}_{digest}.wav"

    if prepared_path.exists() and not job.overwrite:
        return prepared_path, prepared_prompt_text

    command = [
        job.ffmpeg_bin,
        "-y" if job.overwrite else "-n",
        "-ss",
        f"{clip_start:.3f}",
        "-t",
        f"{clip_duration:.3f}",
        "-i",
        str(source_audio_path),
        "-ac",
        "1",
        "-ar",
        "24000",
    ]
    if requires_padding:
        command.extend(["-af", "apad"])
    command.extend(
        [
            "-c:a",
            "pcm_s16le",
            str(prepared_path),
        ]
    )

    try:
        run_command(command)
    except Exception as exc:  # noqa: BLE001
        raise DubbingError(f"Failed to prepare GPT-SoVITS reference audio: {exc}") from exc
    return prepared_path, prepared_prompt_text


def select_reference_prompt_excerpt(prompt_text: str) -> str:
    normalized = normalize_text(prompt_text)
    if not normalized:
        return normalized

    pieces = re.split(r"(?<=[。！？!?\.])\s+", normalized)
    for piece in pieces:
        candidate = normalize_text(piece)
        if candidate and estimate_text_weight(candidate) <= 120:
            return candidate

    words = normalized.split(" ")
    excerpt = ""
    for word in words:
        candidate = word if not excerpt else f"{excerpt} {word}"
        if estimate_text_weight(candidate) > 120:
            break
        excerpt = candidate
    return excerpt or normalized


def resolve_gptsovits_text_lang(job: JobConfig) -> str:
    preferred = (job.gptsovits_text_lang or job.target_language or "en").strip().lower()
    aliases = {
        "zh-cn": "zh",
        "zh-hans": "zh",
        "zh-hant": "zh",
        "en-us": "en",
        "en-gb": "en",
    }
    return aliases.get(preferred, preferred or "en")


def compute_playback_speed(clip_duration: float, target_duration: float, max_speed: float) -> float:
    if max_speed <= 1.0:
        return 1.0
    safe_target = max(target_duration - 0.05, 0.25)
    if clip_duration <= safe_target:
        return 1.0
    return min(max(clip_duration / safe_target, 1.0), max(max_speed, 1.0))


def resolve_gptsovits_generation_speed(
    job: JobConfig,
    text: str,
    *,
    voice_role: str,
    target_duration: float | None,
) -> float:
    if voice_role == "answer":
        min_speed = LOCAL_GPT_SOVITS_ANSWER_GENERATION_SPEED_MIN
        cap = LOCAL_GPT_SOVITS_ANSWER_GENERATION_SPEED_CAP
    else:
        min_speed = LOCAL_GPT_SOVITS_GENERATION_SPEED_MIN
        cap = LOCAL_GPT_SOVITS_GENERATION_SPEED_CAP

    base_speed = min(max(float(job.gptsovits_speed_factor), min_speed), cap)
    if not target_duration or target_duration <= 0:
        return base_speed

    estimated_duration = estimate_spoken_duration(text, language_hint=resolve_gptsovits_text_lang(job))
    safe_window = max(target_duration - DEFAULT_DUBBING_TIMING_MARGIN, DEFAULT_DUBBING_MIN_WINDOW)
    required_ratio = estimated_duration / safe_window if safe_window > 0 else 1.0

    # GPT-SoVITS sounds unstable when we push short English clips too fast.
    # Keep the generation-side speed close to natural speech and let later timing
    # correction handle the remaining compression.
    if safe_window <= LOCAL_GPT_SOVITS_SHORT_WINDOW_SECONDS:
        short_cap = 1.05 if voice_role == "answer" else 1.02
        return min(max(base_speed, min_speed), short_cap)

    overflow = max(0.0, required_ratio - 1.0)
    if safe_window <= 1.8:
        target_speed = 1.0 + overflow * 0.08
    elif safe_window <= 2.6:
        target_speed = 1.0 + overflow * 0.14
    else:
        target_speed = 1.0 + overflow * 0.2

    return min(max(max(base_speed, target_speed), min_speed), cap)


def build_atempo_chain(speed: float) -> str:
    if speed <= 1.0001:
        return ""

    parts: list[str] = []
    remainder = speed
    while remainder > 2.0:
        parts.append("atempo=2.0")
        remainder /= 2.0
    parts.append(f"atempo={remainder:.5f}")
    return ",".join(parts)


def join_chunk_text(left: str, right: str) -> str:
    if not left:
        return right
    if left.endswith(("-", "/", "(", "[")):
        return left + right
    return left + " " + right


def resolve_chunk_duration_limit(job: JobConfig, *, voice_role: str = "default") -> float:
    provider = normalize_tts_provider(job.tts_provider)
    base_limit = max(DEFAULT_DUBBING_MIN_WINDOW, float(job.tts_max_chunk_duration))
    if provider == "gptsovits_local_api":
        if voice_role == "answer":
            return min(base_limit, 5.2)
        return min(base_limit, 6.0)
    return base_limit


def resolve_chunk_char_limit(job: JobConfig, *, voice_role: str = "default") -> int:
    provider = normalize_tts_provider(job.tts_provider)
    base_limit = max(40, int(job.tts_max_chunk_chars))
    if provider == "gptsovits_local_api":
        if voice_role == "answer":
            return min(base_limit, 85)
        return min(base_limit, 110)
    return base_limit


def resolve_merge_gap_limit(
    job: JobConfig,
    *,
    current: DubbingChunk,
    next_text: str,
    next_start: float,
    next_end: float,
    voice_role: str = "default",
) -> float:
    base_limit = max(0.0, float(job.tts_merge_gap))
    provider = normalize_tts_provider(job.tts_provider)
    if provider != "gptsovits_local_api":
        return base_limit

    current_duration = max(0.0, current.end - current.start)
    next_duration = max(0.0, next_end - next_start)
    current_estimated = estimate_spoken_duration(current.text, language_hint=job.target_language)
    next_estimated = estimate_spoken_duration(next_text, language_hint=job.target_language)
    short_or_sparse = (
        current_duration <= 1.85
        or next_duration <= 1.85
        or current_estimated <= 1.35
        or next_estimated <= 1.35
        or estimate_text_weight(current.text) <= 24
        or estimate_text_weight(next_text) <= 24
    )
    if not short_or_sparse:
        return base_limit
    if voice_role == "answer":
        return max(base_limit, LOCAL_GPT_SOVITS_RELAXED_ANSWER_MERGE_GAP)
    return max(base_limit, LOCAL_GPT_SOVITS_RELAXED_MERGE_GAP)


def resolve_effective_audio_mix_mode(job: JobConfig) -> str:
    if job.render_dubbed_video:
        if job.enable_audio_separation and job.keep_separated_bgm_for_mix:
            return "tts_with_separated_bgm"
        return "tts_only"
    return (job.audio_mix_mode or "tts_only").strip().lower()


def normalize_tts_provider(raw_value: str) -> str:
    normalized = (raw_value or "openai_speech").strip().lower()
    aliases = {
        "openai": "openai_speech",
        "openai_tts": "openai_speech",
        "gpt_sovits": "gptsovits_local_api",
        "gpt-sovits": "gptsovits_local_api",
        "gptsovits": "gptsovits_local_api",
        "local_gptsovits": "gptsovits_local_api",
        "gptsovits_api": "gptsovits_local_api",
    }
    return aliases.get(normalized, normalized)


def resolve_openai_tts_voice(
    job: JobConfig,
    requested_voice: str | None,
    *,
    voice_profile: str | None = None,
    voice_role: str = "default",
) -> str:
    candidate = (requested_voice or "").strip().lower()
    if candidate in OPENAI_TTS_VOICES:
        return candidate

    profile_key = (voice_profile or job.tts_voice_profile or "").strip().lower()
    if profile_key in OPENAI_TTS_PROFILE_FALLBACKS:
        return OPENAI_TTS_PROFILE_FALLBACKS[profile_key]

    if voice_role == "question":
        return "shimmer"
    if voice_role == "answer":
        return "cedar"
    return "cedar"


def detect_qa_dual_voice_plan(job: JobConfig, segments: list[Segment]) -> QADualVoicePlan | None:
    mode = normalize_qa_dual_voice_mode(job.qa_dual_voice_mode)
    if mode == "off":
        return None

    speaker_stats: dict[str, dict[str, float | int]] = {}
    for segment in segments:
        speaker = normalize_speaker_label(segment.speaker)
        text = normalize_text(segment.text)
        if not speaker or not text:
            continue
        stats = speaker_stats.setdefault(
            speaker,
            {
                "count": 0,
                "total_duration": 0.0,
                "total_weight": 0,
                "question_like_count": 0,
            },
        )
        stats["count"] = int(stats["count"]) + 1
        stats["total_duration"] = float(stats["total_duration"]) + max(0.0, segment.end - segment.start)
        stats["total_weight"] = int(stats["total_weight"]) + estimate_text_weight(text)
        if is_question_like_text(text):
            stats["question_like_count"] = int(stats["question_like_count"]) + 1

    if len(speaker_stats) < 2:
        return None

    ordered_speakers = sorted(
        speaker_stats.items(),
        key=lambda item: (
            float(item[1]["total_weight"]),
            float(item[1]["total_duration"]),
            int(item[1]["count"]),
        ),
        reverse=True,
    )
    answer_speaker, answer_stats = ordered_speakers[0]
    answer_weight = max(1, int(answer_stats["total_weight"]))
    question_speakers: list[str] = []
    for speaker, stats in ordered_speakers[1:]:
        count = max(1, int(stats["count"]))
        avg_duration = float(stats["total_duration"]) / count
        avg_weight = int(stats["total_weight"]) / count
        question_like_count = int(stats["question_like_count"])
        mostly_short = avg_duration <= 2.6 and avg_weight <= 18
        has_question_signal = question_like_count >= 1
        much_smaller_than_answer = int(stats["total_weight"]) * 2 <= answer_weight * 1.2
        if much_smaller_than_answer and (has_question_signal or mostly_short):
            question_speakers.append(speaker)

    if not question_speakers:
        return None

    total_question_segments = sum(int(speaker_stats[speaker]["count"]) for speaker in question_speakers)
    if int(answer_stats["count"]) < 2 or total_question_segments < 2:
        return None

    speaker_roles = {answer_speaker: "answer"}
    speaker_roles.update({speaker: "question" for speaker in question_speakers})
    reason = (
        f"Detected a question-answer pattern: dominant answer speaker {answer_speaker}; "
        f"question speakers {', '.join(question_speakers)} have shorter or question-like segments."
    )
    return QADualVoicePlan(
        answer_speaker=answer_speaker,
        question_speakers=question_speakers,
        speaker_roles=speaker_roles,
        reason=reason,
    )


def normalize_qa_dual_voice_mode(raw_value: str) -> str:
    normalized = (raw_value or "off").strip().lower()
    aliases = {
        "false": "off",
        "none": "off",
        "0": "off",
        "on": "auto",
        "true": "auto",
        "1": "auto",
        "qa": "auto",
        "question_answer": "auto",
    }
    normalized = aliases.get(normalized, normalized)
    return normalized if normalized in {"off", "auto"} else "off"


def normalize_speaker_label(raw_value: str | None) -> str | None:
    normalized = str(raw_value or "").strip()
    return normalized or None


def resolve_segment_voice_role(
    segment: Segment,
    dual_voice_plan: QADualVoicePlan | None,
) -> str:
    if dual_voice_plan is None:
        return "default"
    speaker = normalize_speaker_label(segment.speaker)
    return dual_voice_plan.speaker_roles.get(speaker or "", "answer")


def resolve_chunk_tts_settings(job: JobConfig, chunk: DubbingChunk) -> tuple[str, str]:
    if chunk.voice_role == "question":
        return job.qa_question_tts_voice, job.qa_question_tts_voice_profile
    if chunk.voice_role == "answer":
        return job.qa_answer_tts_voice, job.qa_answer_tts_voice_profile
    return job.tts_voice, job.tts_voice_profile


def apply_dual_voice_overlap_strategy(
    job: JobConfig,
    chunks: list[DubbingChunk],
    dual_voice_plan: QADualVoicePlan | None,
) -> None:
    if len(chunks) < 2:
        return

    strategy = normalize_overlap_strategy(job.qa_overlap_strategy) if dual_voice_plan is not None else "trim"
    if strategy == "none" and dual_voice_plan is not None:
        return

    guard_gap = 0.04
    min_window = DEFAULT_DUBBING_MIN_WINDOW
    for index in range(1, len(chunks)):
        previous = chunks[index - 1]
        current = chunks[index]
        if current.start >= previous.end:
            continue

        same_role = previous.voice_role == current.voice_role
        if same_role:
            proposed_previous_end = max(
                previous.start + min_window,
                min(previous.end, current.start - guard_gap),
            )
            if can_fit_dubbing_window(
                job,
                previous.text,
                proposed_previous_end - previous.start,
                voice_role=previous.voice_role,
            ):
                previous.end = proposed_previous_end
            continue

        if strategy == "trim":
            proposed_previous_end = max(
                previous.start + min_window,
                min(previous.end, current.start - guard_gap),
            )
            if can_fit_dubbing_window(
                job,
                previous.text,
                proposed_previous_end - previous.start,
                voice_role=previous.voice_role,
            ):
                previous.end = proposed_previous_end

        if current.start < previous.end + guard_gap:
            shift = (previous.end + guard_gap) - current.start
            current.start += shift
            current.end += shift

        if current.end <= current.start + min_window:
            current.end = current.start + min_window


def can_fit_dubbing_window(
    job: JobConfig,
    text: str,
    duration: float,
    *,
    voice_role: str = "default",
) -> bool:
    speed_limit = resolve_timing_speed_limit(job, voice_role=voice_role)
    safe_window = max(duration - DEFAULT_DUBBING_TIMING_MARGIN, DEFAULT_DUBBING_MIN_WINDOW)
    estimated_duration = estimate_spoken_duration(text, language_hint=job.target_language)
    estimated_duration *= resolve_provider_timing_safety(job, voice_role=voice_role)
    return estimated_duration <= safe_window * max(1.0, speed_limit)


def estimate_spoken_duration(text: str, *, language_hint: str | None = None) -> float:
    normalized = normalize_text(text)
    if not normalized:
        return 0.0

    compact_text = normalized.replace(" ", "")
    word_count = len(WORD_TOKEN_RE.findall(normalized))
    cjk_count = len(CJK_CHAR_RE.findall(normalized))
    latin_like_count = sum(1 for char in compact_text if ord(char) <= 127 and char.isalnum())
    punctuation_pause = (
        normalized.count(",") * 0.07
        + normalized.count(";") * 0.08
        + normalized.count(":") * 0.07
        + normalized.count(".") * 0.11
        + normalized.count("!") * 0.11
        + normalized.count("?") * 0.11
    )

    preferred = (language_hint or "").strip().lower()
    if preferred.startswith("en") or (word_count > 0 and word_count * 2 >= max(1, cjk_count)):
        word_based = word_count / DEFAULT_ENGLISH_WORDS_PER_SECOND if word_count else 0.0
        char_based = latin_like_count / DEFAULT_LATIN_CHARS_PER_SECOND if latin_like_count else 0.0
        base_duration = max(word_based, char_based, 0.35)
    else:
        cjk_based = cjk_count / DEFAULT_CJK_CHARS_PER_SECOND if cjk_count else 0.0
        fallback_based = estimate_text_weight(normalized) / 12.0
        base_duration = max(cjk_based, fallback_based, 0.35)

    return base_duration + punctuation_pause


def resolve_timing_speed_limit(job: JobConfig, *, voice_role: str = "default") -> float:
    if job.tts_timing_mode != "fit":
        return 1.0
    provider = normalize_tts_provider(job.tts_provider)
    if provider == "gptsovits_local_api":
        if voice_role == "answer":
            return max(1.0, LOCAL_GPT_SOVITS_ANSWER_SPEED_CAP, float(job.tts_max_speed))
        return max(1.0, LOCAL_GPT_SOVITS_DEFAULT_SPEED_CAP, float(job.tts_max_speed))
    return max(1.0, float(job.tts_max_speed))


def resolve_provider_timing_safety(job: JobConfig, *, voice_role: str = "default") -> float:
    provider = normalize_tts_provider(job.tts_provider)
    if provider == "gptsovits_local_api":
        if voice_role == "answer":
            return LOCAL_GPT_SOVITS_ANSWER_TIMING_SAFETY
        return LOCAL_GPT_SOVITS_DEFAULT_TIMING_SAFETY
    return 1.0


def tighten_same_voice_clip_timing(job: JobConfig, clips: list[DubbedClip]) -> None:
    if len(clips) < 2:
        return

    guard_gap = 0.04
    last_end_by_voice: dict[tuple[str, str, str], float] = {}

    for clip in clips:
        speed_limit = resolve_timing_speed_limit(job, voice_role=clip.voice_role)
        overflow_speed_cap = min(
            MAX_OVERFLOW_SPEED_CAP,
            max(speed_limit, speed_limit + DEFAULT_OVERFLOW_SPEED_HEADROOM),
        )
        voice_key = (clip.voice_role, clip.tts_voice, clip.tts_voice_profile)
        previous_end = last_end_by_voice.get(voice_key)
        if previous_end is None:
            last_end_by_voice[voice_key] = clip.start + (clip.clip_duration / max(clip.playback_speed, 1.0))
            continue

        if clip.start >= previous_end + guard_gap:
            last_end_by_voice[voice_key] = clip.start + (clip.clip_duration / max(clip.playback_speed, 1.0))
            continue

        available_duration = max((clip.end - clip.start) - 0.05, 0.25)
        required_speed = clip.clip_duration / available_duration
        if required_speed > clip.playback_speed and required_speed <= overflow_speed_cap:
            clip.playback_speed = required_speed
        else:
            shift = (previous_end + guard_gap) - clip.start
            clip.start += shift
            clip.end += shift

        last_end_by_voice[voice_key] = clip.start + (clip.clip_duration / max(clip.playback_speed, 1.0))

    # Second pass: resolve cross-voice overlaps globally.
    # The first pass only tracks same-voice collisions; in QA dual-voice mode,
    # question and answer clips use different voice keys so cross-role overlaps
    # were invisible. This pass enforces no two clips actually play audio at the
    # same time, regardless of voice.
    _resolve_global_clip_overlaps(job, clips)


def _resolve_global_clip_overlaps(job: JobConfig, clips: list[DubbedClip]) -> None:
    """Ensure no two clips overlap in actual playback time, across all voices."""
    if len(clips) < 2:
        return

    guard_gap = 0.04

    # Sort by start time for sequential scan.
    sorted_clips = sorted(clips, key=lambda c: (c.start, c.end))

    for i in range(1, len(sorted_clips)):
        prev = sorted_clips[i - 1]
        curr = sorted_clips[i]

        # Compute where the previous clip's audio actually ends after speed adjustment.
        prev_actual_end = prev.start + (prev.clip_duration / max(prev.playback_speed, 1.0))
        # Also respect the planned window boundary.
        prev_effective_end = min(prev_actual_end, prev.end)

        if curr.start >= prev_effective_end + guard_gap:
            continue

        # There is a cross-voice overlap. Try to speed up the current clip first.
        speed_limit = resolve_timing_speed_limit(job, voice_role=curr.voice_role)
        overflow_speed_cap = min(
            MAX_OVERFLOW_SPEED_CAP,
            max(speed_limit, speed_limit + DEFAULT_OVERFLOW_SPEED_HEADROOM),
        )
        available_duration = max((curr.end - curr.start) - 0.05, 0.25)
        required_speed = curr.clip_duration / available_duration
        if required_speed > curr.playback_speed and required_speed <= overflow_speed_cap:
            curr.playback_speed = required_speed
        else:
            # Shift the current clip so it starts after the previous one ends.
            shift = (prev_effective_end + guard_gap) - curr.start
            if shift > 0:
                curr.start += shift
                curr.end += shift


def normalize_overlap_strategy(raw_value: str) -> str:
    normalized = (raw_value or "trim").strip().lower()
    aliases = {"off": "none", "disabled": "none"}
    normalized = aliases.get(normalized, normalized)
    return normalized if normalized in {"trim", "shift", "none"} else "trim"


def is_question_like_text(text: str) -> bool:
    normalized = normalize_text(text)
    lowered = normalized.lower()
    if "?" in normalized or "？" in normalized:
        return True
    if any(token in normalized for token in ("什么", "怎麼", "怎么", "嗎", "吗", "何", "哪")):
        return True
    return lowered.startswith(
        ("what ", "what's", "which ", "who ", "why ", "how ", "where ", "when ", "is ", "are ", "do ")
    )


def estimate_text_weight(text: str) -> int:
    weight = 0
    for char in text:
        if char.isspace():
            continue
        weight += 2 if ord(char) > 127 else 1
    return max(1, weight)
