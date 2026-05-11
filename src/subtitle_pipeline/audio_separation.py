from __future__ import annotations

import json
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path


class AudioSeparationError(RuntimeError):
    """Raised when the UVR5-based source-separation flow fails."""


@dataclass(slots=True)
class SeparationArtifacts:
    run_root: Path
    source_audio_path: Path
    primary_vocal_file: Path
    primary_other_file: Path
    final_vocal_file: Path
    reference_candidate_path: Path
    summary_path: Path
    device: str
    primary_model: str
    cleanup_model: str | None

    @classmethod
    def from_summary(cls, summary_path: Path) -> "SeparationArtifacts":
        payload = json.loads(summary_path.read_text(encoding="utf-8"))
        return cls(
            run_root=summary_path.parent,
            source_audio_path=Path(payload["source_audio_path"]).resolve(),
            primary_vocal_file=Path(payload["primary_vocal_file"]).resolve(),
            primary_other_file=Path(payload["primary_other_file"]).resolve(),
            final_vocal_file=Path(payload["final_vocal_file"]).resolve(),
            reference_candidate_path=Path(payload["reference_candidate_path"]).resolve(),
            summary_path=summary_path.resolve(),
            device=str(payload.get("device", "")),
            primary_model=str(payload.get("primary_model", "")),
            cleanup_model=(
                None if payload.get("cleanup_model") in {None, ""} else str(payload["cleanup_model"])
            ),
        )


def run_uvr5_separation(
    *,
    workspace_root: Path,
    input_path: Path,
    output_root: Path,
    primary_model: str,
    cleanup_model: str,
    skip_cleanup: bool,
    output_format: str,
    overwrite: bool,
) -> SeparationArtifacts:
    workspace_root = workspace_root.resolve()
    input_path = input_path.resolve()
    output_root = output_root.resolve()
    script_path = workspace_root / "extract_reference_voice.ps1"

    if not input_path.exists():
        raise AudioSeparationError(f"Input file not found for source separation: {input_path}")
    if not script_path.exists():
        raise AudioSeparationError(f"UVR5 wrapper script not found: {script_path}")

    run_root = output_root / input_path.stem
    summary_path = run_root / "run_summary.json"
    if summary_path.exists() and not overwrite:
        return SeparationArtifacts.from_summary(summary_path)

    output_root.mkdir(parents=True, exist_ok=True)
    shell = shutil.which("pwsh") or shutil.which("powershell")
    if not shell:
        raise AudioSeparationError("PowerShell was not found. UVR5 source separation requires pwsh or powershell.")

    command = [
        shell,
        "-NoProfile",
        "-ExecutionPolicy",
        "Bypass",
        "-File",
        str(script_path),
        "-InputPath",
        str(input_path),
        "-OutputRoot",
        str(output_root),
        "-PrimaryModel",
        primary_model,
        "-CleanupModel",
        cleanup_model,
        "-Format",
        output_format,
    ]
    if skip_cleanup:
        command.append("-SkipCleanup")

    result = subprocess.run(command, capture_output=True, text=False, check=False)
    if result.returncode != 0:
        detail = _decode_output(result.stderr) or _decode_output(result.stdout) or "Unknown UVR5 error."
        raise AudioSeparationError(detail.strip())

    if not summary_path.exists():
        raise AudioSeparationError(f"UVR5 completed without writing a summary file: {summary_path}")
    return SeparationArtifacts.from_summary(summary_path)


def _decode_output(raw: bytes | None) -> str:
    if raw is None:
        return ""
    for encoding in ("utf-8", "gb18030", "gbk"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")
