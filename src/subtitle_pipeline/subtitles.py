from __future__ import annotations

import json
import re
from pathlib import Path

from subtitle_pipeline.models import Segment


SRT_BLOCK_RE = re.compile(
    r"(?P<index>\d+)\s+"
    r"(?P<start>\d{2}:\d{2}:\d{2},\d{3})\s+-->\s+"
    r"(?P<end>\d{2}:\d{2}:\d{2},\d{3})\s+"
    r"(?P<text>.*?)(?=\n{2,}|\Z)",
    re.DOTALL,
)

DEFAULT_SUBTITLE_MIN_DURATION = 1.5
DEFAULT_SUBTITLE_MAX_CHARS_PER_LINE_SPACED = 20
DEFAULT_SUBTITLE_MAX_CHARS_PER_LINE_COMPACT = 12
DEFAULT_SUBTITLE_MAX_LINES = 2
DEFAULT_SUBTITLE_MAX_CHARS_PER_SEGMENT_SPACED = (
    DEFAULT_SUBTITLE_MAX_CHARS_PER_LINE_SPACED * DEFAULT_SUBTITLE_MAX_LINES
)
DEFAULT_SUBTITLE_MAX_CHARS_PER_SEGMENT_COMPACT = (
    DEFAULT_SUBTITLE_MAX_CHARS_PER_LINE_COMPACT * DEFAULT_SUBTITLE_MAX_LINES
)
DEFAULT_SUBTITLE_MAX_DURATION = 3.6
SENTENCE_BREAK_RE = re.compile(r"(?<=[。！？!?；;])\s+")
CLAUSE_BREAK_RE = re.compile(r"(?<=[，,、：:])\s*")


def parse_srt(path: Path, source: str = "embedded_subtitle") -> list[Segment]:
    content = path.read_text(encoding="utf-8-sig")
    normalized = content.replace("\r\n", "\n").replace("\r", "\n")
    segments: list[Segment] = []
    for match in SRT_BLOCK_RE.finditer(normalized):
        text = normalize_text(match.group("text").replace("\n", " "))
        if not text:
            continue
        segments.append(
            Segment(
                index=int(match.group("index")),
                start=parse_srt_timestamp(match.group("start")),
                end=parse_srt_timestamp(match.group("end")),
                text=text,
                source=source,
            )
        )
    return segments


def parse_segments_json(path: Path, source: str = "cached_json") -> list[Segment]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    segments: list[Segment] = []
    for item in payload:
        text = normalize_text(str(item.get("text", "")))
        if not text:
            continue
        segments.append(
            Segment(
                index=int(item.get("index", len(segments) + 1)),
                start=float(item.get("start", 0.0)),
                end=float(item.get("end", item.get("start", 0.0))),
                text=text,
                speaker=item.get("speaker"),
                source=str(item.get("source", source) or source),
            )
        )
    return segments


def write_srt(path: Path, segments: list[Segment]) -> None:
    lines: list[str] = []
    for idx, segment in enumerate(segments, start=1):
        lines.append(str(idx))
        lines.append(f"{format_srt_timestamp(segment.start)} --> {format_srt_timestamp(segment.end)}")
        lines.append(wrap_subtitle_text(segment.text.strip()))
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def write_segments_json(path: Path, segments: list[Segment]) -> None:
    payload = [segment.to_dict() for segment in segments]
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def normalize_text(text: str) -> str:
    text = text.replace("\u3000", " ")
    return re.sub(r"\s+", " ", text).strip()


def refine_segments_for_subtitles(
    segments: list[Segment],
    *,
    language_hint: str | None = None,
) -> list[Segment]:
    refined: list[Segment] = []
    for segment in segments:
        text = normalize_text(segment.text)
        if not text:
            continue

        start = max(0.0, float(segment.start))
        end = max(start, float(segment.end))
        duration = end - start
        if duration <= 0:
            duration = estimate_minimum_duration(text)
            end = start + duration

        pieces = split_segment_text(text, language_hint=language_hint)
        if not pieces:
            continue
        timed_pieces = assign_piece_timings(start, end, pieces)
        for piece_start, piece_end, piece_text in timed_pieces:
            refined.append(
                Segment(
                    index=segment.index,
                    start=piece_start,
                    end=piece_end,
                    text=piece_text,
                    speaker=segment.speaker,
                    source=segment.source,
                )
            )

    ordered = sorted(refined, key=lambda item: (item.start, item.end, item.index))
    return [
        Segment(
            index=position,
            start=segment.start,
            end=segment.end,
            text=segment.text,
            speaker=segment.speaker,
            source=segment.source,
        )
        for position, segment in enumerate(ordered, start=1)
    ]


def parse_srt_timestamp(raw: str) -> float:
    hours, minutes, seconds_ms = raw.split(":")
    seconds, milliseconds = seconds_ms.split(",")
    return (
        int(hours) * 3600
        + int(minutes) * 60
        + int(seconds)
        + int(milliseconds) / 1000
    )


def format_srt_timestamp(seconds: float) -> str:
    total_ms = max(0, int(round(seconds * 1000)))
    hours, remainder = divmod(total_ms, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    secs, milliseconds = divmod(remainder, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{milliseconds:03d}"


def split_segment_text(text: str, *, language_hint: str | None = None) -> list[str]:
    max_chars = get_segment_char_limit(text, language_hint=language_hint)
    pieces = split_with_boundaries(text, max_chars, SENTENCE_BREAK_RE)
    pieces = flatten_overlong_pieces(pieces, max_chars)
    pieces = split_for_reading_pace(pieces, language_hint=language_hint)
    pieces = merge_tiny_pieces(pieces, max_chars=max_chars)
    return [piece for piece in pieces if piece]


def split_with_boundaries(text: str, max_chars: int, splitter: re.Pattern[str]) -> list[str]:
    text = normalize_text(text)
    if not text:
        return []
    if text_display_length(text) <= max_chars:
        return [text]

    parts = [normalize_text(item) for item in splitter.split(text) if normalize_text(item)]
    if len(parts) <= 1:
        return split_long_text(text, max_chars)

    merged: list[str] = []
    current = ""
    for part in parts:
        candidate = part if not current else f"{current} {part}"
        if text_display_length(candidate) <= max_chars:
            current = candidate
            continue
        if current:
            merged.append(current)
        if text_display_length(part) <= max_chars:
            current = part
        else:
            merged.extend(split_long_text(part, max_chars))
            current = ""
    if current:
        merged.append(current)
    return merged


def flatten_overlong_pieces(pieces: list[str], max_chars: int) -> list[str]:
    flattened: list[str] = []
    for piece in pieces:
        if text_display_length(piece) <= max_chars:
            flattened.append(piece)
            continue
        subpieces = split_with_boundaries(piece, max_chars, CLAUSE_BREAK_RE)
        if len(subpieces) == 1 and text_display_length(subpieces[0]) > max_chars:
            subpieces = split_long_text(subpieces[0], max_chars)
        flattened.extend(subpieces)
    return flattened


def split_long_text(text: str, max_chars: int) -> list[str]:
    text = normalize_text(text)
    if not text:
        return []

    if " " in text:
        words = text.split(" ")
        chunks: list[str] = []
        current = ""
        for word in words:
            candidate = word if not current else f"{current} {word}"
            if current and text_display_length(candidate) > max_chars:
                chunks.append(current)
                current = word
            else:
                current = candidate
        if current:
            chunks.append(current)
        return chunks

    chunks: list[str] = []
    current = ""
    current_len = 0
    for char in text:
        char_len = text_display_length(char)
        if current and current_len + char_len > max_chars:
            chunks.append(current)
            current = char
            current_len = char_len
            continue
        current += char
        current_len += char_len
    if current:
        chunks.append(current)
    return chunks


def assign_piece_timings(start: float, end: float, pieces: list[str]) -> list[tuple[float, float, str]]:
    duration = max(end - start, estimate_minimum_duration(" ".join(pieces)))
    segment_limit = get_segment_char_limit(" ".join(pieces))
    allowed_piece_count = max(
        1,
        max(
            int(duration // DEFAULT_SUBTITLE_MIN_DURATION),
            int(duration // DEFAULT_SUBTITLE_MAX_DURATION) + 1,
        ),
    )
    normalized_pieces = merge_pieces_to_limit(pieces, allowed_piece_count, max_chars=segment_limit)
    normalized_pieces = flatten_overlong_pieces(normalized_pieces, segment_limit)
    normalized_pieces = merge_tiny_pieces(normalized_pieces, max_chars=segment_limit)
    weights = [max(1, text_display_length(piece)) for piece in normalized_pieces]
    total_weight = sum(weights)

    timed: list[tuple[float, float, str]] = []
    cursor = start
    for idx, piece in enumerate(normalized_pieces):
        if idx == len(normalized_pieces) - 1:
            piece_end = start + duration
        else:
            piece_duration = duration * (weights[idx] / total_weight)
            piece_end = cursor + piece_duration
        timed.append((cursor, piece_end, piece))
        cursor = piece_end
    return merge_short_duration_pieces(timed)


def merge_pieces_to_limit(pieces: list[str], limit: int, *, max_chars: int | None = None) -> list[str]:
    normalized = [normalize_text(piece) for piece in pieces if normalize_text(piece)]
    if not normalized:
        return []
    while len(normalized) > limit:
        merge_index = find_shortest_neighbor_pair(normalized, max_chars=max_chars)
        normalized[merge_index : merge_index + 2] = [
            normalize_text(f"{normalized[merge_index]} {normalized[merge_index + 1]}")
        ]
    return normalized


def find_shortest_neighbor_pair(pieces: list[str], *, max_chars: int | None = None) -> int:
    best_index = 0
    best_weight = None
    fallback_index = 0
    fallback_weight = None
    for index in range(len(pieces) - 1):
        weight = text_display_length(pieces[index]) + text_display_length(pieces[index + 1])
        if fallback_weight is None or weight < fallback_weight:
            fallback_weight = weight
            fallback_index = index
        if max_chars is not None and weight > max_chars:
            continue
        if best_weight is None or weight < best_weight:
            best_weight = weight
            best_index = index
    return best_index if best_weight is not None else fallback_index


def estimate_minimum_duration(text: str) -> float:
    words = len([item for item in normalize_text(text).split(" ") if item])
    estimated = max(DEFAULT_SUBTITLE_MIN_DURATION, words * 0.28)
    return min(estimated, 5.0)


def wrap_subtitle_text(text: str) -> str:
    normalized = normalize_text(text)
    if not normalized:
        return ""

    max_chars_per_line = get_line_char_limit(normalized)
    words = normalized.split(" ") if " " in normalized else list(normalized)
    lines: list[str] = []
    current = ""
    for item in words:
        separator = "" if not current or " " not in normalized else " "
        candidate = f"{current}{separator}{item}" if current else item
        if current and text_display_length(candidate) > max_chars_per_line and len(lines) < DEFAULT_SUBTITLE_MAX_LINES - 1:
            lines.append(current)
            current = item
        else:
            current = candidate
    if current:
        lines.append(current)
    if len(lines) > DEFAULT_SUBTITLE_MAX_LINES:
        head = lines[: DEFAULT_SUBTITLE_MAX_LINES - 1]
        tail = " ".join(lines[DEFAULT_SUBTITLE_MAX_LINES - 1 :]) if " " in normalized else "".join(lines[DEFAULT_SUBTITLE_MAX_LINES - 1 :])
        lines = head + [tail]
    return "\n".join(lines)


def get_segment_char_limit(text: str, *, language_hint: str | None = None) -> int:
    if is_compact_language_text(text, language_hint=language_hint):
        return DEFAULT_SUBTITLE_MAX_CHARS_PER_SEGMENT_COMPACT
    return DEFAULT_SUBTITLE_MAX_CHARS_PER_SEGMENT_SPACED


def get_line_char_limit(text: str) -> int:
    if is_compact_language_text(text):
        return DEFAULT_SUBTITLE_MAX_CHARS_PER_LINE_COMPACT
    return DEFAULT_SUBTITLE_MAX_CHARS_PER_LINE_SPACED


def is_compact_language_text(text: str, *, language_hint: str | None = None) -> bool:
    normalized_hint = (language_hint or "").strip().lower()
    if normalized_hint.startswith(("zh", "ja", "ko")):
        return True
    return " " not in text


def text_display_length(text: str) -> int:
    length = 0
    for char in text:
        if char.isspace():
            continue
        if ord(char) > 127:
            length += 2
        else:
            length += 1
    return max(1, length)


def split_for_reading_pace(pieces: list[str], *, language_hint: str | None = None) -> list[str]:
    normalized_pieces = [normalize_text(piece) for piece in pieces if normalize_text(piece)]
    if not normalized_pieces:
        return []

    paced: list[str] = []
    if is_compact_language_text("".join(normalized_pieces), language_hint=language_hint):
        per_line_limit = DEFAULT_SUBTITLE_MAX_CHARS_PER_LINE_COMPACT
    else:
        per_line_limit = DEFAULT_SUBTITLE_MAX_CHARS_PER_LINE_SPACED
    aggressive_limit = max(10, per_line_limit + 2)
    for piece in normalized_pieces:
        if text_display_length(piece) <= aggressive_limit:
            paced.append(piece)
            continue
        split_again = split_with_boundaries(piece, aggressive_limit, CLAUSE_BREAK_RE)
        if len(split_again) == 1 and text_display_length(split_again[0]) > aggressive_limit:
            split_again = split_long_text(split_again[0], aggressive_limit)
        paced.extend(split_again)
    return paced


def merge_tiny_pieces(pieces: list[str], *, max_chars: int, min_chars: int = 10) -> list[str]:
    normalized = [normalize_text(piece) for piece in pieces if normalize_text(piece)]
    if len(normalized) <= 1:
        return normalized

    merged: list[str] = []
    for piece in normalized:
        if not merged:
            merged.append(piece)
            continue

        if text_display_length(piece) < min_chars:
            candidate = normalize_text(f"{merged[-1]} {piece}")
            if text_display_length(candidate) <= max_chars:
                merged[-1] = candidate
                continue

        if text_display_length(merged[-1]) < min_chars:
            candidate = normalize_text(f"{merged[-1]} {piece}")
            if text_display_length(candidate) <= max_chars:
                merged[-1] = candidate
                continue

        merged.append(piece)
    return merged


def merge_short_duration_pieces(
    timed_pieces: list[tuple[float, float, str]],
    *,
    min_duration: float = 0.8,
) -> list[tuple[float, float, str]]:
    merged = list(timed_pieces)
    index = 0
    while index < len(merged):
        piece_start, piece_end, piece_text = merged[index]
        duration = piece_end - piece_start
        if duration >= min_duration or len(merged) == 1:
            index += 1
            continue

        if index < len(merged) - 1:
            next_start, next_end, next_text = merged[index + 1]
            merged[index : index + 2] = [
                (piece_start, next_end, normalize_text(f"{piece_text} {next_text}"))
            ]
            continue

        prev_start, _prev_end, prev_text = merged[index - 1]
        merged[index - 1 : index + 1] = [
            (prev_start, piece_end, normalize_text(f"{prev_text} {piece_text}"))
        ]
        index = max(0, index - 1)
    return merged
