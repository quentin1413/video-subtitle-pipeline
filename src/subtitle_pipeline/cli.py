from __future__ import annotations

import argparse
import json
from pathlib import Path
from types import SimpleNamespace

from subtitle_pipeline.config import load_jobs
from subtitle_pipeline.ffmpeg_tools import detect_subtitle_streams, probe_media
from subtitle_pipeline.local_env import load_local_env
from subtitle_pipeline.manifest_tools import build_batch_manifest, discover_videos
from subtitle_pipeline.pipeline import PipelineError, run_job
from subtitle_pipeline.transcribers import TranscriberError
from subtitle_pipeline.translators import TranslationError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Batch subtitle extraction and processing.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run", help="Run all jobs from a TOML manifest.")
    run_parser.add_argument("manifest", type=Path, help="Path to the jobs TOML manifest.")
    run_parser.add_argument("--job", help="Only run a single job by ID.")

    inspect_parser = subparsers.add_parser("inspect", help="Inspect subtitle streams in a video.")
    inspect_parser.add_argument("video", type=Path, help="Path to the input video.")
    inspect_parser.add_argument("--ffprobe-bin", default="ffprobe", help="ffprobe binary to use.")

    scan_parser = subparsers.add_parser(
        "scan",
        help="Scan a directory of videos and generate a batch manifest.",
    )
    scan_parser.add_argument("input_dir", type=Path, help="Directory containing downloaded videos.")
    scan_parser.add_argument("manifest", type=Path, help="Where to write the generated TOML manifest.")
    scan_parser.add_argument(
        "--output-root",
        default="output",
        help="Output root folder to embed in the manifest.",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    load_local_env()
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "run":
            return run_command(args.manifest, args.job)
        if args.command == "inspect":
            return inspect_command(args.video, args.ffprobe_bin)
        if args.command == "scan":
            return scan_command(args.input_dir, args.manifest, args.output_root)
    except (PipelineError, TranscriberError, TranslationError, ValueError, FileNotFoundError) as exc:
        print(f"ERROR: {exc}")
        return 1
    return 0


def run_command(manifest_path: Path, selected_job: str | None) -> int:
    jobs = load_jobs(manifest_path)
    if selected_job:
        jobs = [job for job in jobs if job.id == selected_job]
        if not jobs:
            raise ValueError(f"Job not found in manifest: {selected_job}")

    for job in jobs:
        print(f"[START] {job.id}")
        paths = run_job(job)
        print(f"[DONE]  {job.id}")
        print(f"        source_srt: {paths.source_srt}")
        print(f"        target_srt: {paths.target_srt}")
    return 0


def inspect_command(video_path: Path, ffprobe_bin: str) -> int:
    if not video_path.exists():
        raise FileNotFoundError(video_path)

    probe_job = SimpleNamespace(input_path=video_path.resolve(), ffprobe_bin=ffprobe_bin)
    probe_data = probe_media(probe_job)
    subtitle_streams = detect_subtitle_streams(probe_data)
    payload = {
        "video": str(video_path.resolve()),
        "subtitle_streams": [stream.to_dict() for stream in subtitle_streams],
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


def scan_command(input_dir: Path, manifest_path: Path, output_root: str) -> int:
    input_dir = input_dir.resolve()
    manifest_path = manifest_path.resolve()
    if not input_dir.exists() or not input_dir.is_dir():
        raise FileNotFoundError(input_dir)

    videos = discover_videos(input_dir)
    if not videos:
        raise ValueError(f"No supported video files found in: {input_dir}")

    manifest_text = build_batch_manifest(input_dir, output_root, videos)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(manifest_text, encoding="utf-8")

    print(f"[DONE]  wrote {manifest_path}")
    print(f"        videos: {len(videos)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
