from __future__ import annotations

from pathlib import Path

from subtitle_pipeline.ffmpeg_tools import ensure_binary_available, run_command
from subtitle_pipeline.models import JobConfig


class RenderError(RuntimeError):
    """Raised when preview video rendering fails."""


def render_hard_subtitle_video(
    job: JobConfig,
    source_video: Path,
    subtitle_path: Path | None,
    output_path: Path,
) -> None:
    ensure_binary_available(job.ffmpeg_bin)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    filter_complex = build_video_filter(job, subtitle_path)
    keep_original_audio = should_keep_original_audio(job)
    command = [
        job.ffmpeg_bin,
        "-y" if job.overwrite else "-n",
        "-i",
        str(source_video),
        "-filter_complex",
        filter_complex,
        "-map",
        "[vout]",
        "-c:v",
        job.video_codec,
        "-preset",
        job.video_preset,
        "-crf",
        str(job.video_crf),
    ]
    if keep_original_audio:
        command.extend([
            "-map",
            "0:a?",
            "-c:a",
            "copy",
        ])
    else:
        command.append("-an")
    if output_path.suffix.lower() == ".mp4":
        command.extend(["-movflags", "+faststart"])
    command.append(str(output_path))
    try:
        run_command(command)
    except RuntimeError as exc:
        raise RenderError(str(exc)) from exc


def build_video_filter(job: JobConfig, subtitle_path: Path | None) -> str:
    mask_mode = normalize_mask_mode(job.mask_mode)
    if mask_mode == "blur_band":
        filter_lines = [
            "[0:v]split=2[vbase][vmasksrc]",
            (
                "[vmasksrc]"
                f"crop=w=iw:h=ih*{job.mask_bottom_ratio}:x=0:y=ih*(1-{job.mask_bottom_ratio}),"
                "boxblur=luma_radius=24:luma_power=1:chroma_radius=12:chroma_power=1[vblur]"
            ),
            "[vbase][vblur]overlay=0:H-h[vmasked]",
        ]
    else:
        base_filter = "[0:v]"
        if mask_mode == "black_bar":
            base_filter += (
                "drawbox="
                f"x=0:y=ih*(1-{job.mask_bottom_ratio}):"
                f"w=iw:h=ih*{job.mask_bottom_ratio}:"
                f"color=black@{job.mask_opacity}:t=fill"
            )
        else:
            base_filter += "null"
        filter_lines = [base_filter + "[vmasked]"]

    if job.overlay_subtitles and subtitle_path is not None:
        filter_lines.append(
            "[vmasked]"
            "subtitles="
            f"filename='{escape_filter_path(subtitle_path.resolve())}':"
            f"force_style='{build_force_style(job)}'"
            "[vout]"
        )
    else:
        filter_lines.append("[vmasked]null[vout]")
    return ";".join(filter_lines)


def build_force_style(job: JobConfig) -> str:
    font_size = resolve_effective_font_size(job)
    margin_v = max(40, int(job.subtitle_margin_v))
    style_parts = [
        f"FontName={sanitize_style_value(job.subtitle_font_name)}",
        f"FontSize={font_size}",
        "PrimaryColour=&H00FFFFFF",
        "OutlineColour=&H00101010",
        "BackColour=&H00000000",
        "Bold=0",
        "BorderStyle=1",
        "Outline=1",
        "Shadow=0",
        "Spacing=0.15",
        "WrapStyle=2",
        f"Alignment={job.subtitle_alignment}",
        "MarginL=28",
        "MarginR=28",
        f"MarginV={margin_v}",
    ]
    return ",".join(style_parts)


def normalize_mask_mode(value: str) -> str:
    aliases = {
        "bottom_band": "black_bar",
        "black_bar": "black_bar",
        "blur_band": "blur_band",
        "none": "none",
        "": "none",
    }
    normalized = aliases.get(value.lower(), value.lower())
    if normalized not in {"none", "black_bar", "blur_band"}:
        raise RenderError(f"Unsupported mask_mode: {value}")
    return normalized


def escape_filter_path(path: Path) -> str:
    escaped = path.as_posix().replace(":", r"\:")
    return escaped.replace("'", r"\'")


def sanitize_style_value(value: str) -> str:
    return value.replace(",", " ").replace("'", "")


def resolve_effective_font_size(job: JobConfig) -> int:
    requested = max(10, int(job.subtitle_font_size))
    return min(requested, 14)


def should_keep_original_audio(job: JobConfig) -> bool:
    return not (not job.render_dubbed_video and job.audio_mix_mode == "mute_original")
