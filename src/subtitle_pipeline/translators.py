from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import urllib.error
import urllib.request

from subtitle_pipeline.models import JobConfig, Segment


class TranslationError(RuntimeError):
    """Raised when translation fails."""


def translate_segments(job: JobConfig, segments: list[Segment]) -> list[Segment]:
    if job.skip_translation or job.target_language == job.source_language:
        return clone_segments(segments)

    if job.translator == "none":
        raise TranslationError(
            "Translation is required for the target language, but translator is set to 'none'."
        )
    if job.translator != "openai_chat":
        raise TranslationError(f"Unsupported translator: {job.translator}")

    return openai_chat_translate(job, segments)


def openai_chat_translate(job: JobConfig, segments: list[Segment]) -> list[Segment]:
    api_key = os.environ.get(job.openai_api_key_env)
    if not api_key:
        raise TranslationError(
            f"Environment variable {job.openai_api_key_env} is not set for translator openai_chat."
        )

    translate_mode = normalize_translate_mode(job.translate_mode)
    if translate_mode == "whole_file":
        try:
            response_items = request_translation_batch(job, api_key, segments, whole_file=True)
            return merge_chunk_translation(segments, response_items)
        except TranslationError as exc:
            if not should_fallback_to_chunked(job, exc):
                raise TranslationError(
                    f"{exc} If this subtitle file is large, switch translate_mode to 'chunked'."
                ) from exc
            return translate_segments_chunked(
                job,
                segments,
                api_key,
                fallback_reason=str(exc),
            )

    return translate_segments_chunked(job, segments, api_key)


def translate_segments_chunked(
    job: JobConfig,
    segments: list[Segment],
    api_key: str,
    fallback_reason: str | None = None,
) -> list[Segment]:
    translated: list[Segment] = []
    checkpoint_dir = get_translation_checkpoint_dir(job)
    if job.translate_resume_chunked:
        checkpoint_dir.mkdir(parents=True, exist_ok=True)

    chunk_size = resolve_effective_chunk_size(job, segments, fallback_reason=fallback_reason)
    for chunk_number, chunk in enumerate(chunk_segments(segments, chunk_size), start=1):
        response_items: list[dict[str, object]] | None = None
        checkpoint_path = checkpoint_dir / build_chunk_checkpoint_name(job, chunk_number, chunk)

        if job.translate_resume_chunked and not job.overwrite:
            response_items = load_chunk_checkpoint(checkpoint_path)

        if response_items is not None:
            try:
                translated.extend(merge_chunk_translation(chunk, response_items))
                continue
            except TranslationError:
                response_items = None

        response_items, translated_chunk = translate_chunk_with_auto_split(
            job=job,
            api_key=api_key,
            chunk=chunk,
            fallback_reason=fallback_reason,
        )
        if job.translate_resume_chunked and response_items is not None:
            write_chunk_checkpoint(
                checkpoint_path=checkpoint_path,
                job=job,
                chunk_number=chunk_number,
                chunk=chunk,
                response_items=response_items,
                fallback_reason=fallback_reason,
            )
        translated.extend(translated_chunk)
    return translated


def translate_chunk_with_auto_split(
    *,
    job: JobConfig,
    api_key: str,
    chunk: list[Segment],
    fallback_reason: str | None,
) -> tuple[list[dict[str, object]] | None, list[Segment]]:
    try:
        response_items = request_translation_batch(job, api_key, chunk, whole_file=False)
        translated_chunk = merge_chunk_translation(chunk, response_items)
        return response_items, translated_chunk
    except TranslationError as exc:
        if len(chunk) <= 1:
            raise exc

        midpoint = max(1, len(chunk) // 2)
        left_chunk = chunk[:midpoint]
        right_chunk = chunk[midpoint:]
        if not left_chunk or not right_chunk:
            raise exc

        left_translated = translate_chunk_with_auto_split(
            job=job,
            api_key=api_key,
            chunk=left_chunk,
            fallback_reason=fallback_reason or str(exc),
        )[1]
        right_translated = translate_chunk_with_auto_split(
            job=job,
            api_key=api_key,
            chunk=right_chunk,
            fallback_reason=fallback_reason or str(exc),
        )[1]
        return None, left_translated + right_translated


def request_translation_batch(
    job: JobConfig,
    api_key: str,
    segments: list[Segment],
    *,
    whole_file: bool,
) -> list[dict[str, object]]:
    endpoint = job.openai_base_url.rstrip("/") + "/chat/completions"
    system_prompt = (
        f"You translate subtitle segments from {job.source_language} to natural {job.target_language} "
        "for video localization and English dubbing. "
        "Each translated line must be compact enough to speak inside the source timing window. "
        "Prefer short, natural spoken English over literal wording. "
        "If the source line is dense, shorten aggressively while preserving the core meaning, names, and order. "
        "Avoid filler, repetition, and overly formal phrasing. "
        "Keep one output item per input item. Do not merge, split, annotate, or explain. "
        "Return raw JSON only as an array of objects with keys 'index' and 'text'."
    )
    user_payload = [
        {
            "index": segment.index,
            "start": segment.start,
            "end": segment.end,
            "duration_seconds": round(max(0.0, segment.end - segment.start), 3),
            "text": segment.text,
        }
        for segment in segments
    ]
    request_label = "whole subtitle file" if whole_file else "subtitle chunk"
    payload = {
        "model": job.openai_model,
        "temperature": 0.2,
        "messages": [
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": (
                    f"Translate from {job.source_language} to {job.target_language}. "
                    f"This request contains a {request_label}. "
                    "Return the translated result for every item in the same order. "
                    "Each item includes start, end, and duration_seconds. "
                    "Very short windows must stay very short in English so they can be dubbed cleanly. "
                    f"Subtitle segments:\n{json.dumps(user_payload, ensure_ascii=False)}"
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
        raise TranslationError(f"Translation API error: {detail}") from exc
    except urllib.error.URLError as exc:
        raise TranslationError(f"Translation API unreachable: {exc}") from exc

    parsed = json.loads(body)
    raw_content = extract_message_content(parsed)
    cleaned = strip_code_fences(raw_content)
    data = json.loads(cleaned)
    if not isinstance(data, list):
        raise TranslationError("Translation response was not a JSON array.")
    return data


def extract_message_content(payload: dict[str, object]) -> str:
    choices = payload.get("choices", [])
    if not choices:
        raise TranslationError("Translation response contained no choices.")
    message = choices[0].get("message", {}) or {}
    content = message.get("content")
    if not isinstance(content, str) or not content.strip():
        raise TranslationError("Translation response did not include text content.")
    return content


def strip_code_fences(raw: str) -> str:
    stripped = raw.strip()
    if stripped.startswith("```"):
        lines = stripped.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].startswith("```"):
            lines = lines[:-1]
        return "\n".join(lines).strip()
    return stripped


def merge_chunk_translation(chunk: list[Segment], response_items: list[dict[str, object]]) -> list[Segment]:
    translated_by_index: dict[int, str] = {}
    for item in response_items:
        try:
            index = int(item["index"])
        except (KeyError, TypeError, ValueError) as exc:
            raise TranslationError("Translated item missing a valid index.") from exc
        text = str(item.get("text", "")).strip()
        translated_by_index[index] = text

    translated: list[Segment] = []
    for segment in chunk:
        text = translated_by_index.get(segment.index)
        if not text:
            raise TranslationError(f"Missing translated text for subtitle segment {segment.index}.")
        translated.append(
            Segment(
                index=segment.index,
                start=segment.start,
                end=segment.end,
                text=text,
                speaker=segment.speaker,
                source="openai_chat",
            )
        )
    return translated


def chunk_segments(segments: list[Segment], batch_size: int) -> list[list[Segment]]:
    effective_batch_size = max(1, batch_size)
    return [segments[i : i + effective_batch_size] for i in range(0, len(segments), effective_batch_size)]


def resolve_effective_chunk_size(
    job: JobConfig,
    segments: list[Segment],
    *,
    fallback_reason: str | None = None,
) -> int:
    configured = max(1, int(job.translate_batch_size))
    if not fallback_reason:
        return configured

    segment_count = len(segments)
    if segment_count <= 1:
        return 1
    if configured < segment_count:
        return configured

    reduced = min(20, max(10, segment_count // 2))
    return max(1, min(reduced, segment_count - 1))


def normalize_translate_mode(raw_value: str) -> str:
    normalized = (raw_value or "whole_file").strip().lower()
    aliases = {
        "whole": "whole_file",
        "file": "whole_file",
        "entire_file": "whole_file",
        "full_file": "whole_file",
        "chunks": "chunked",
    }
    normalized = aliases.get(normalized, normalized)
    if normalized not in {"whole_file", "chunked"}:
        raise TranslationError(f"Unsupported translate_mode: {raw_value}")
    return normalized


def should_fallback_to_chunked(job: JobConfig, exc: TranslationError) -> bool:
    if not job.translate_fallback_to_chunked:
        return False

    message = str(exc).lower()
    hard_fail_signals = [
        "environment variable",
        "invalid_api_key",
        "incorrect api key",
        "unauthorized",
        "authentication",
        "translation api unreachable",
    ]
    if any(signal in message for signal in hard_fail_signals):
        return False
    return True


def get_translation_checkpoint_dir(job: JobConfig) -> Path:
    return job.work_dir / "translation_chunks"


def build_chunk_checkpoint_name(job: JobConfig, chunk_number: int, chunk: list[Segment]) -> str:
    payload = {
        "job_id": job.id,
        "model": job.openai_model,
        "source_language": job.source_language,
        "target_language": job.target_language,
        "chunk": [
            {
                "index": segment.index,
                "start": segment.start,
                "end": segment.end,
                "text": segment.text,
            }
            for segment in chunk
        ],
    }
    digest = hashlib.sha1(json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:12]
    return f"chunk_{chunk_number:04d}_{digest}.json"


def load_chunk_checkpoint(checkpoint_path: Path) -> list[dict[str, object]] | None:
    if not checkpoint_path.exists():
        return None

    try:
        payload = json.loads(checkpoint_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None

    items = payload.get("items")
    if not isinstance(items, list):
        return None
    return items


def write_chunk_checkpoint(
    checkpoint_path: Path,
    job: JobConfig,
    chunk_number: int,
    chunk: list[Segment],
    response_items: list[dict[str, object]],
    fallback_reason: str | None,
) -> None:
    payload = {
        "job_id": job.id,
        "chunk_number": chunk_number,
        "translate_mode": "chunked",
        "translate_batch_size": job.translate_batch_size,
        "source_language": job.source_language,
        "target_language": job.target_language,
        "model": job.openai_model,
        "fallback_reason": fallback_reason,
        "segments": [
            {
                "index": segment.index,
                "start": segment.start,
                "end": segment.end,
                "text": segment.text,
            }
            for segment in chunk
        ],
        "items": response_items,
    }
    checkpoint_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def clone_segments(segments: list[Segment]) -> list[Segment]:
    return [
        Segment(
            index=segment.index,
            start=segment.start,
            end=segment.end,
            text=segment.text,
            speaker=segment.speaker,
            source=segment.source,
        )
        for segment in segments
    ]
