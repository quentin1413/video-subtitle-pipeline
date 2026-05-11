from __future__ import annotations

from dataclasses import dataclass, field
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
import os
from pathlib import Path
import re
import shutil
import threading
import time
import traceback
from urllib.parse import parse_qs, quote, unquote, urlparse

from subtitle_pipeline.config import coerce_path, load_jobs
from subtitle_pipeline.dubbing import DubbingError, request_openai_speech_bytes
from subtitle_pipeline.ffmpeg_tools import (
    ExternalToolError,
    detect_subtitle_streams,
    ensure_media_path_readable,
    has_audio_stream,
    probe_duration,
    probe_media_path,
)
from subtitle_pipeline.local_env import load_local_env, save_local_env
from subtitle_pipeline.manifest_tools import (
    VIDEO_EXTENSIONS,
    build_batch_manifest,
    build_single_manifest,
    discover_videos,
    slugify,
)
from subtitle_pipeline.models import JobConfig
from subtitle_pipeline.pipeline import PipelineCancelled, run_job

import subprocess


STATIC_ROOT = Path(__file__).resolve().parent / "webui"
PROJECT_ROOT = Path(__file__).resolve().parents[2]
UPLOAD_ROOT = PROJECT_ROOT / "web_uploads"
VOICE_SAMPLE_ROOT = PROJECT_ROOT / "voice_samples"
LOCAL_VOICE_ROOT = Path(os.environ.get("GPTSOVITS_VOICE_ROOT", r"F:\AI_Workspace\voices")).resolve()
LOCAL_VOICE_METADATA_PATH = PROJECT_ROOT / "local_voice_library.json"
LOCAL_VOICE_EXTENSIONS = {".wav", ".mp3", ".m4a", ".flac", ".aac", ".ogg"}
VOICE_SAMPLE_TEXT = (
    "This is a cached preview of the current voice. "
    "It should sound natural, clear, and ready for short-form video narration."
)
VOICE_SAMPLE_INSTRUCTIONS = (
    "Speak in natural English with a clean, expressive, easy-to-compare demo tone. "
    "Keep the delivery concise and polished."
)
VOICE_SAMPLE_MODEL = "gpt-4o-mini-tts"
VOICE_SAMPLE_FORMAT = "mp3"
VOICE_OPTIONS = [
    ("cedar", "低沉电影感男声"),
    ("onyx", "厚重稳感男声"),
    ("marin", "清晰中性讲述"),
    ("alloy", "通用平衡声线"),
    ("echo", "冷静理性男声"),
    ("fable", "更有故事感的讲述"),
    ("nova", "明亮轻快女声"),
    ("shimmer", "治愈柔和女声"),
]


@dataclass
class AppState:
    lock: threading.Lock = field(default_factory=threading.Lock)
    logs: list[str] = field(default_factory=list)
    running: bool = False
    stop_requested: bool = False
    last_manifest: str = ""
    last_error: str = ""
    jobs: list[dict[str, object]] = field(default_factory=list)

    def log(self, message: str) -> None:
        with self.lock:
            self.logs.append(message)
            self.logs = self.logs[-400:]

    def set_jobs(self, jobs: list[JobConfig]) -> None:
        with self.lock:
            self.jobs = [build_job_status(job) for job in jobs]

    def update_job(
        self,
        job_id: str,
        *,
        status: str | None = None,
        current_stage: str | None = None,
        message: str | None = None,
        stage_key: str | None = None,
        stage_status: str | None = None,
        detail: str | None = None,
        artifacts: dict[str, object] | None = None,
    ) -> None:
        with self.lock:
            job = next((item for item in self.jobs if item["id"] == job_id), None)
            if job is None:
                return

            if status is not None:
                job["status"] = status
            if current_stage is not None:
                job["current_stage"] = current_stage
            if message is not None:
                job["message"] = message
            if artifacts:
                job_artifacts = dict(job.get("artifacts", {}))
                for key, value in artifacts.items():
                    if value:
                        job_artifacts[key] = str(value)
                job["artifacts"] = job_artifacts

            if stage_key is not None:
                stages = list(job.get("stages", []))
                for stage in stages:
                    if stage.get("key") == stage_key:
                        if stage_status is not None:
                            stage["status"] = stage_status
                        if detail is not None:
                            stage["detail"] = detail
                        break
                job["stages"] = stages

    def snapshot(self) -> dict[str, object]:
        with self.lock:
            return {
                "running": self.running,
                "stop_requested": self.stop_requested,
                "last_manifest": self.last_manifest,
                "last_error": self.last_error,
                "logs": list(self.logs),
                "jobs": [dict(item) for item in self.jobs],
            }


def create_handler(state: AppState):
    class RequestHandler(BaseHTTPRequestHandler):
        server_version = "SubtitlePipelineHTTP/0.1"

        def do_GET(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            if parsed.path == "/":
                self._serve_static("index.html", "text/html; charset=utf-8")
                return
            if parsed.path == "/styles.css":
                self._serve_static("styles.css", "text/css; charset=utf-8")
                return
            if parsed.path == "/app.js":
                self._serve_static("app.js", "application/javascript; charset=utf-8")
                return
            if parsed.path == "/api/status":
                self._write_json(HTTPStatus.OK, build_status_payload(state))
                return
            if parsed.path == "/api/voice_samples":
                try:
                    self._write_json(HTTPStatus.OK, {"ok": True, "samples": list_voice_samples()})
                except Exception as exc:  # noqa: BLE001
                    self._write_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return
            if parsed.path == "/api/local_voices":
                try:
                    self._write_json(HTTPStatus.OK, {"ok": True, "voices": list_local_voice_library()})
                except Exception as exc:  # noqa: BLE001
                    self._write_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return
            if parsed.path == "/api/media":
                raw_path = parse_qs(parsed.query).get("path", [""])[0]
                try:
                    self._serve_media_file(coerce_path(raw_path).resolve())
                except Exception as exc:  # noqa: BLE001
                    self._write_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return
            self._write_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})

        def do_POST(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            if parsed.path == "/api/upload_video":
                filename = self.headers.get("X-Filename", "upload.mp4")
                try:
                    saved_path, size_bytes = save_uploaded_video(self, filename)
                except Exception as exc:  # noqa: BLE001
                    self._write_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return
                state.log(f"[DONE] Uploaded single-review video: {saved_path}")
                self._write_json(
                    HTTPStatus.OK,
                    {
                        "ok": True,
                        "video_path": str(saved_path),
                        "size_bytes": size_bytes,
                    },
                )
                return

            if parsed.path == "/api/save_api_key":
                payload = self._read_json()
                api_key = str(payload.get("api_key", "")).strip()
                if not api_key:
                    self._write_json(HTTPStatus.BAD_REQUEST, {"error": "API key is required."})
                    return
                save_local_env({"OPENAI_API_KEY": api_key})
                os.environ["OPENAI_API_KEY"] = api_key
                state.log(f"[DONE] OpenAI API key saved to {PROJECT_ROOT / '.env.local'}")
                self._write_json(HTTPStatus.OK, {"ok": True})
                return

            if parsed.path == "/api/generate_voice_samples":
                payload = self._read_json()
                try:
                    generated = generate_voice_samples(payload, state)
                except Exception as exc:  # noqa: BLE001
                    self._write_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return
                self._write_json(
                    HTTPStatus.OK,
                    {
                        "ok": True,
                        "generated": generated,
                        "samples": list_voice_samples(),
                    },
                )
                return

            if parsed.path == "/api/save_local_voice_profile":
                payload = self._read_json()
                try:
                    saved = save_local_voice_profile(payload)
                except Exception as exc:  # noqa: BLE001
                    self._write_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return
                state.log(f"[DONE] Saved local voice profile: {saved['name']} -> {saved['path']}")
                self._write_json(
                    HTTPStatus.OK,
                    {
                        "ok": True,
                        "profile": saved,
                        "voices": list_local_voice_library(),
                    },
                )
                return

            if parsed.path == "/api/generate_manifest":
                payload = self._read_json()
                try:
                    manifest_path, video_count, selected_count, skipped_count = generate_manifest_from_payload(payload)
                except Exception as exc:  # noqa: BLE001
                    self._write_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return
                state.log(f"[DONE] Manifest generated: {manifest_path}")
                state.log(f"       Video count: {video_count}")
                state.log(f"       Will process: {selected_count}")
                state.log(f"       Will copy as unprocessed: {skipped_count}")
                self._write_json(
                    HTTPStatus.OK,
                    {
                        "ok": True,
                        "manifest_path": str(manifest_path),
                        "video_count": video_count,
                        "selected_count": selected_count,
                        "skipped_count": skipped_count,
                    },
                )
                return

            if parsed.path == "/api/transcribe_reference":
                payload = self._read_json()
                try:
                    result = transcribe_voice_reference(payload)
                except Exception as exc:  # noqa: BLE001
                    self._write_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return
                self._write_json(HTTPStatus.OK, {"ok": True, **result})
                return

            if parsed.path == "/api/batch_transcribe_voices":
                payload = self._read_json()
                try:
                    results = batch_transcribe_voice_references(payload)
                except Exception as exc:  # noqa: BLE001
                    self._write_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return
                self._write_json(
                    HTTPStatus.OK,
                    {"ok": True, "results": results, "voices": list_local_voice_library()},
                )
                return

            if parsed.path == "/api/list_videos":
                payload = self._read_json()
                try:
                    videos = list_videos_from_payload(payload)
                except Exception as exc:  # noqa: BLE001
                    self._write_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return
                self._write_json(HTTPStatus.OK, {"ok": True, "videos": videos})
                return

            if parsed.path == "/api/generate_single_manifest":
                payload = self._read_json()
                try:
                    manifest_path = generate_single_manifest_from_payload(payload)
                except Exception as exc:  # noqa: BLE001
                    self._write_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return
                state.log(f"[DONE] Single-video manifest generated: {manifest_path}")
                self._write_json(
                    HTTPStatus.OK,
                    {"ok": True, "manifest_path": str(manifest_path), "video_count": 1},
                )
                return

            if parsed.path == "/api/inspect_video":
                payload = self._read_json()
                try:
                    inspection = inspect_video_from_payload(payload)
                except Exception as exc:  # noqa: BLE001
                    self._write_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return
                self._write_json(HTTPStatus.OK, {"ok": True, "inspection": inspection})
                return

            if parsed.path == "/api/run_manifest":
                payload = self._read_json()
                manifest_path = coerce_path(payload.get("manifest_path", "")).resolve()
                if not manifest_path.exists():
                    self._write_json(HTTPStatus.BAD_REQUEST, {"error": f"Manifest not found: {manifest_path}"})
                    return
                try:
                    jobs = load_jobs(manifest_path)
                    validate_job_inputs(jobs)
                except Exception as exc:  # noqa: BLE001
                    self._write_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return
                with state.lock:
                    if state.running:
                        self._write_json(HTTPStatus.CONFLICT, {"error": "A batch job is already running."})
                        return
                    state.running = True
                    state.stop_requested = False
                    state.last_manifest = str(manifest_path)
                    state.last_error = ""

                worker = threading.Thread(
                    target=run_manifest_worker,
                    args=(state, manifest_path, jobs),
                    daemon=True,
                )
                worker.start()
                state.log(f"[INFO] Started batch run: {manifest_path}")
                self._write_json(HTTPStatus.OK, {"ok": True})
                return

            if parsed.path == "/api/stop_run":
                with state.lock:
                    if not state.running:
                        self._write_json(HTTPStatus.CONFLICT, {"error": "No batch job is currently running."})
                        return
                    state.stop_requested = True
                state.log("[WARN] Stop requested. The current step will finish, then the batch will halt.")
                self._write_json(HTTPStatus.OK, {"ok": True})
                return

            if parsed.path == "/api/rerun_failed":
                with state.lock:
                    if state.running:
                        self._write_json(HTTPStatus.CONFLICT, {"error": "A batch job is already running."})
                        return
                    manifest_text = state.last_manifest
                    failed_ids = [str(item["id"]) for item in state.jobs if item.get("status") == "error"]

                if not manifest_text:
                    self._write_json(HTTPStatus.BAD_REQUEST, {"error": "No previous manifest is available."})
                    return
                if not failed_ids:
                    self._write_json(HTTPStatus.BAD_REQUEST, {"error": "There are no failed jobs to rerun."})
                    return

                manifest_path = Path(manifest_text)
                if not manifest_path.exists():
                    self._write_json(HTTPStatus.BAD_REQUEST, {"error": f"Manifest not found: {manifest_path}"})
                    return

                try:
                    all_jobs = load_jobs(manifest_path)
                    jobs = [job for job in all_jobs if job.id in failed_ids]
                    validate_job_inputs(jobs)
                except Exception as exc:  # noqa: BLE001
                    self._write_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return

                with state.lock:
                    state.running = True
                    state.stop_requested = False
                    state.last_error = ""
                mark_jobs_for_rerun(state, failed_ids)

                worker = threading.Thread(
                    target=run_manifest_worker,
                    args=(state, manifest_path, jobs),
                    kwargs={"reset_jobs": False},
                    daemon=True,
                )
                worker.start()
                state.log(f"[INFO] Rerunning failed jobs: {', '.join(failed_ids)}")
                self._write_json(HTTPStatus.OK, {"ok": True, "job_count": len(jobs)})
                return

            self._write_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})

        def log_message(self, format: str, *args) -> None:  # noqa: A003
            return

        def _serve_static(self, filename: str, content_type: str) -> None:
            path = STATIC_ROOT / filename
            if not path.exists():
                self._write_json(HTTPStatus.NOT_FOUND, {"error": "Asset not found"})
                return
            content = path.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", content_type)
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)

        def _serve_media_file(self, media_path: Path) -> None:
            ensure_media_path_readable(media_path)
            total_size = media_path.stat().st_size
            content_type = mimetypes.guess_type(str(media_path))[0] or "application/octet-stream"
            range_header = self.headers.get("Range", "")

            start = 0
            end = total_size - 1
            status = HTTPStatus.OK
            if range_header.startswith("bytes="):
                byte_range = range_header.replace("bytes=", "", 1)
                start_text, _, end_text = byte_range.partition("-")
                if start_text:
                    start = max(0, int(start_text))
                if end_text:
                    end = min(total_size - 1, int(end_text))
                if start > end or start >= total_size:
                    self.send_error(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                    return
                status = HTTPStatus.PARTIAL_CONTENT

            length = end - start + 1
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(length))
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
            if status == HTTPStatus.PARTIAL_CONTENT:
                self.send_header("Content-Range", f"bytes {start}-{end}/{total_size}")
            self.end_headers()

            with media_path.open("rb") as handle:
                handle.seek(start)
                remaining = length
                while remaining > 0:
                    chunk = handle.read(min(64 * 1024, remaining))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    remaining -= len(chunk)

        def _read_json(self) -> dict[str, object]:
            raw_length = self.headers.get("Content-Length", "0")
            length = int(raw_length)
            data = self.rfile.read(length).decode("utf-8") if length else "{}"
            return json.loads(data or "{}")

        def _write_json(self, status: HTTPStatus, payload: dict[str, object]) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    return RequestHandler


def build_status_payload(state: AppState) -> dict[str, object]:
    local_env = load_local_env()
    snapshot = state.snapshot()
    active_api_key = os.environ.get("OPENAI_API_KEY", "").strip()
    local_api_key = local_env.get("OPENAI_API_KEY", "").strip()
    return {
        "running": snapshot["running"],
        "stop_requested": snapshot["stop_requested"],
        "last_manifest": snapshot["last_manifest"],
        "last_error": snapshot["last_error"],
        "logs": snapshot["logs"],
        "jobs": snapshot["jobs"],
        "environment": {
            "ffmpeg": shutil.which("ffmpeg"),
            "ffprobe": shutil.which("ffprobe"),
            "whisperx": shutil.which("whisperx"),
            "api_key_configured": bool(active_api_key),
            "api_key_source": ".env.local" if local_api_key and active_api_key == local_api_key else "process_env",
            "api_key_suffix": mask_api_key_suffix(active_api_key),
        },
    }


def save_uploaded_video(handler: BaseHTTPRequestHandler, original_name: str) -> tuple[Path, int]:
    raw_length = handler.headers.get("Content-Length", "0")
    total_length = int(raw_length)
    if total_length <= 0:
        raise ValueError("Uploaded video body is empty.")

    decoded_name = unquote(original_name or "upload.mp4")
    extension = Path(decoded_name).suffix.lower()
    if extension not in VIDEO_EXTENSIONS:
        raise ValueError(f"Unsupported video format: {extension or '(no extension)'}")

    safe_stem = sanitize_filename(Path(decoded_name).stem or "video")
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    UPLOAD_ROOT.mkdir(parents=True, exist_ok=True)
    destination = UPLOAD_ROOT / f"{timestamp}_{safe_stem}{extension}"

    remaining = total_length
    with destination.open("wb") as handle:
        while remaining > 0:
            chunk = handler.rfile.read(min(1024 * 1024, remaining))
            if not chunk:
                break
            handle.write(chunk)
            remaining -= len(chunk)

    if remaining != 0:
        try:
            destination.unlink(missing_ok=True)
        except OSError:
            pass
        raise ValueError("Video upload was interrupted before completion.")

    return destination, total_length


def inspect_video_from_payload(payload: dict[str, object]) -> dict[str, object]:
    video_path = coerce_path(payload.get("video_path", "")).resolve()
    return inspect_video_path(video_path)


def inspect_video_path(video_path: Path) -> dict[str, object]:
    ensure_media_path_readable(video_path)
    probe_data = probe_media_path("ffprobe", video_path)
    subtitles = detect_subtitle_streams(probe_data)
    format_info = probe_data.get("format", {}) or {}
    duration_value = format_info.get("duration")
    duration_seconds = round(float(duration_value), 2) if duration_value is not None else round(probe_duration("ffprobe", video_path), 2)

    return {
        "video_path": str(video_path),
        "file_name": video_path.name,
        "duration_seconds": duration_seconds,
        "size_bytes": int(format_info.get("size") or video_path.stat().st_size),
        "has_audio": has_audio_stream(probe_data),
        "subtitle_stream_count": len(subtitles),
        "subtitle_streams": [stream.to_dict() for stream in subtitles],
    }


def list_videos_from_payload(payload: dict[str, object]) -> list[dict[str, object]]:
    input_dir = coerce_path(payload.get("input_dir", "")).resolve()
    recursive_scan = bool(payload.get("recursive_scan", False))
    if not input_dir.exists() or not input_dir.is_dir():
        raise FileNotFoundError(input_dir)

    videos = discover_videos(input_dir, recursive=recursive_scan)
    if not videos:
        raise ValueError(f"No supported videos found in: {input_dir}")

    used_ids: set[str] = set()
    items: list[dict[str, object]] = []
    for video_path in videos:
        relative_path = str(video_path.relative_to(input_dir)) if video_path.is_relative_to(input_dir) else video_path.name
        base_id = slugify(relative_path.replace("\\", "_").replace("/", "_"))
        candidate_id = base_id
        counter = 2
        while candidate_id in used_ids:
            candidate_id = f"{base_id}_{counter}"
            counter += 1
        used_ids.add(candidate_id)
        items.append(
            {
                **inspect_video_path(video_path),
                "id": candidate_id,
                "relative_path": relative_path,
                "selected": True,
                "preview_url": f"/api/media?path={quote(str(video_path))}",
            }
        )
    return items


def list_local_voice_library() -> list[dict[str, object]]:
    metadata_by_path = load_local_voice_metadata()
    results: list[dict[str, object]] = []
    if not LOCAL_VOICE_ROOT.exists():
        return results

    for audio_path in sorted(LOCAL_VOICE_ROOT.iterdir(), key=lambda item: item.name.lower()):
        if not audio_path.is_file() or audio_path.suffix.lower() not in LOCAL_VOICE_EXTENSIONS:
            continue
        key = canonical_voice_key(audio_path)
        metadata = dict(metadata_by_path.get(key, {}))
        sidecar = read_voice_sidecar_metadata(audio_path)
        if sidecar:
            merged = dict(sidecar)
            merged.update({k: v for k, v in metadata.items() if v not in (None, "", [])})
            metadata = merged
        results.append(
            {
                "id": key,
                "name": str(metadata.get("name") or audio_path.stem),
                "path": str(audio_path.resolve()),
                "prompt_text": str(metadata.get("prompt_text", "") or ""),
                "prompt_lang": str(metadata.get("prompt_lang", "zh") or "zh"),
                "size_bytes": int(audio_path.stat().st_size),
                "preview_url": f"/api/media?path={quote(str(audio_path.resolve()))}",
                "has_prompt_text": bool(str(metadata.get("prompt_text", "") or "").strip()),
            }
        )
    return results


def save_local_voice_profile(payload: dict[str, object]) -> dict[str, object]:
    voice_path = coerce_path(payload.get("path", "")).resolve()
    if not voice_path.exists() or not voice_path.is_file():
        raise FileNotFoundError(voice_path)
    if voice_path.suffix.lower() not in LOCAL_VOICE_EXTENSIONS:
        raise ValueError(f"Unsupported voice reference format: {voice_path.suffix or '(no extension)'}")

    prompt_text = str(payload.get("prompt_text", "") or "").strip()
    prompt_lang = str(payload.get("prompt_lang", "zh") or "zh").strip() or "zh"
    display_name = str(payload.get("name", "") or voice_path.stem).strip() or voice_path.stem

    metadata_by_path = load_local_voice_metadata()
    metadata_by_path[canonical_voice_key(voice_path)] = {
        "name": display_name,
        "prompt_text": prompt_text,
        "prompt_lang": prompt_lang,
        "path": str(voice_path),
    }
    LOCAL_VOICE_METADATA_PATH.write_text(
        json.dumps(metadata_by_path, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    return {
        "id": canonical_voice_key(voice_path),
        "name": display_name,
        "path": str(voice_path),
        "prompt_text": prompt_text,
        "prompt_lang": prompt_lang,
        "preview_url": f"/api/media?path={quote(str(voice_path))}",
        "has_prompt_text": bool(prompt_text),
    }


# ---------------------------------------------------------------------------
#  Auto-transcribe voice reference audio via WhisperX
# ---------------------------------------------------------------------------

WHISPERX_BIN = "whisperx"
TRANSCRIBE_CACHE_DIR = PROJECT_ROOT / ".tmp" / "voice_transcriptions"


def _run_whisperx_on_audio(audio_path: Path, language_hint: str = "") -> tuple[str, str]:
    """Run WhisperX on *audio_path* and return ``(transcribed_text, detected_language)``."""
    TRANSCRIBE_CACHE_DIR.mkdir(parents=True, exist_ok=True)

    # Convert to WAV first for reliability.
    wav_dir = PROJECT_ROOT / ".tmp" / "voice_transcriptions_wav"
    wav_dir.mkdir(parents=True, exist_ok=True)
    wav_path = wav_dir / f"{audio_path.stem}.wav"
    ffmpeg_cmd = [
        "ffmpeg", "-y", "-i", str(audio_path),
        "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le",
        str(wav_path),
    ]
    subprocess.run(ffmpeg_cmd, capture_output=True, check=True)

    whisperx_cmd = [
        WHISPERX_BIN,
        str(wav_path),
        "--model", "large-v3",
        "--device", "cuda",
        "--compute_type", "float16",
        "--output_dir", str(TRANSCRIBE_CACHE_DIR),
        "--output_format", "json",
    ]
    if language_hint:
        whisperx_cmd.extend(["--language", language_hint])

    result = subprocess.run(whisperx_cmd, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip() or "WhisperX failed"
        raise RuntimeError(f"WhisperX transcription failed: {detail}")

    json_path = TRANSCRIBE_CACHE_DIR / f"{wav_path.stem}.json"
    if not json_path.exists():
        raise RuntimeError(f"WhisperX did not produce output: {json_path}")

    payload = json.loads(json_path.read_text(encoding="utf-8"))
    detected_lang = str(payload.get("language", language_hint or "en")).strip().lower()

    segments = payload.get("segments", [])
    texts = [str(seg.get("text", "")).strip() for seg in segments if str(seg.get("text", "")).strip()]
    full_text = " ".join(texts)

    # Normalize language code.
    lang_map = {"chinese": "zh", "english": "en", "japanese": "ja", "korean": "ko"}
    detected_lang = lang_map.get(detected_lang, detected_lang)

    return full_text, detected_lang


def transcribe_voice_reference(payload: dict[str, object]) -> dict[str, object]:
    """Transcribe a single voice reference audio and optionally auto-save."""
    audio_path = coerce_path(payload.get("path", "")).resolve()
    if not audio_path.exists() or not audio_path.is_file():
        raise FileNotFoundError(f"Voice reference audio not found: {audio_path}")

    language_hint = str(payload.get("language_hint", "") or "").strip()
    auto_save = bool(payload.get("auto_save", True))

    full_text, detected_lang = _run_whisperx_on_audio(audio_path, language_hint)

    if not full_text.strip():
        raise RuntimeError(
            f"WhisperX could not detect any speech in: {audio_path.name}. "
            "The reference audio may be too short, too noisy, or contain no clear speech."
        )

    result: dict[str, object] = {
        "path": str(audio_path),
        "prompt_text": full_text,
        "prompt_lang": detected_lang,
    }

    if auto_save:
        metadata_by_path = load_local_voice_metadata()
        key = canonical_voice_key(audio_path)
        existing = dict(metadata_by_path.get(key, {}))
        existing["prompt_text"] = full_text
        existing["prompt_lang"] = detected_lang
        if not existing.get("name"):
            existing["name"] = audio_path.stem
        if not existing.get("path"):
            existing["path"] = str(audio_path)
        metadata_by_path[key] = existing
        LOCAL_VOICE_METADATA_PATH.write_text(
            json.dumps(metadata_by_path, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        result["saved"] = True
        result["voice"] = {
            "id": key,
            "name": existing.get("name", audio_path.stem),
            "path": str(audio_path),
            "prompt_text": full_text,
            "prompt_lang": detected_lang,
            "preview_url": f"/api/media?path={quote(str(audio_path))}",
            "has_prompt_text": True,
        }

    return result


def batch_transcribe_voice_references(payload: dict[str, object]) -> list[dict[str, object]]:
    """Transcribe all voices in the library that are missing or have mismatched prompt_text."""
    overwrite_all = bool(payload.get("overwrite_all", False))
    language_hint = str(payload.get("language_hint", "") or "").strip()

    voices = list_local_voice_library()
    results: list[dict[str, object]] = []

    for voice in voices:
        voice_path = Path(str(voice.get("path", "")))
        if not voice_path.exists():
            results.append({"path": str(voice_path), "status": "skipped", "reason": "file_not_found"})
            continue

        has_text = bool(str(voice.get("prompt_text", "")).strip())
        if has_text and not overwrite_all:
            results.append({"path": str(voice_path), "status": "skipped", "reason": "already_has_text"})
            continue

        try:
            full_text, detected_lang = _run_whisperx_on_audio(voice_path, language_hint)
            if not full_text.strip():
                results.append({"path": str(voice_path), "status": "failed", "reason": "no_speech_detected"})
                continue

            # Save to metadata.
            metadata_by_path = load_local_voice_metadata()
            key = canonical_voice_key(voice_path)
            existing = dict(metadata_by_path.get(key, {}))
            existing["prompt_text"] = full_text
            existing["prompt_lang"] = detected_lang
            if not existing.get("name"):
                existing["name"] = voice_path.stem
            if not existing.get("path"):
                existing["path"] = str(voice_path)
            metadata_by_path[key] = existing
            LOCAL_VOICE_METADATA_PATH.write_text(
                json.dumps(metadata_by_path, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            results.append({
                "path": str(voice_path),
                "status": "ok",
                "prompt_text": full_text,
                "prompt_lang": detected_lang,
            })
        except Exception as exc:  # noqa: BLE001
            results.append({"path": str(voice_path), "status": "failed", "reason": str(exc)})

    return results


def load_local_voice_metadata() -> dict[str, dict[str, object]]:
    if not LOCAL_VOICE_METADATA_PATH.exists():
        return {}
    try:
        payload = json.loads(LOCAL_VOICE_METADATA_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    if not isinstance(payload, dict):
        return {}
    return {
        str(key): dict(value)
        for key, value in payload.items()
        if isinstance(key, str) and isinstance(value, dict)
    }


def read_voice_sidecar_metadata(audio_path: Path) -> dict[str, object]:
    txt_path = audio_path.with_suffix(".txt")
    json_path = audio_path.with_suffix(".json")
    payload: dict[str, object] = {}
    if txt_path.exists():
        try:
            payload["prompt_text"] = txt_path.read_text(encoding="utf-8").strip()
        except OSError:
            pass
    if json_path.exists():
        try:
            json_payload = json.loads(json_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            json_payload = None
        if isinstance(json_payload, dict):
            for key in ("name", "prompt_text", "prompt_lang"):
                value = json_payload.get(key)
                if isinstance(value, str) and value.strip():
                    payload[key] = value.strip()
    return payload


def canonical_voice_key(audio_path: Path) -> str:
    return str(audio_path.resolve()).lower()


def list_voice_samples() -> list[dict[str, object]]:
    VOICE_SAMPLE_ROOT.mkdir(parents=True, exist_ok=True)
    results: list[dict[str, object]] = []
    for voice, label in VOICE_OPTIONS:
        sample_path = voice_sample_path(voice)
        results.append(
            {
                "voice": voice,
                "label": label,
                "available": sample_path.exists(),
                "path": str(sample_path) if sample_path.exists() else "",
                "preview_url": f"/api/media?path={quote(str(sample_path))}" if sample_path.exists() else "",
            }
        )
    return results


def generate_voice_samples(payload: dict[str, object], state: AppState) -> list[str]:
    load_local_env()
    api_key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise ValueError("OPENAI_API_KEY is missing. Save the API key before generating voice previews.")

    requested_voices = payload.get("voices", []) or []
    regenerate = bool(payload.get("regenerate", False))
    if requested_voices:
        voices = [str(item).strip() for item in requested_voices if str(item).strip()]
    else:
        voices = [voice for voice, _label in VOICE_OPTIONS]

    valid_voices = {voice for voice, _label in VOICE_OPTIONS}
    invalid = [voice for voice in voices if voice not in valid_voices]
    if invalid:
        raise ValueError("Unsupported voices: " + ", ".join(invalid))

    generated: list[str] = []
    VOICE_SAMPLE_ROOT.mkdir(parents=True, exist_ok=True)
    for voice in voices:
        sample_path = voice_sample_path(voice)
        if sample_path.exists() and not regenerate:
            continue
        audio_bytes = request_openai_speech_bytes(
            api_key=api_key,
            base_url="https://api.openai.com/v1",
            model=VOICE_SAMPLE_MODEL,
            voice=voice,
            text=VOICE_SAMPLE_TEXT,
            instructions=VOICE_SAMPLE_INSTRUCTIONS,
            response_format=VOICE_SAMPLE_FORMAT,
        )
        sample_path.write_bytes(audio_bytes)
        generated.append(voice)
        state.log(f"[DONE] Cached voice preview: {voice} -> {sample_path}")

    return generated


def voice_sample_path(voice: str) -> Path:
    safe_voice = re.sub(r"[^a-z0-9_-]+", "_", voice.strip().lower())
    return VOICE_SAMPLE_ROOT / f"{safe_voice}.{VOICE_SAMPLE_FORMAT}"


def normalize_music_skip_overrides(
    overrides: dict[str, object],
    input_dir: Path | None,
) -> dict[str, object]:
    normalized = dict(overrides)
    if not bool(normalized.get("auto_skip_music_only", False)):
        return normalized

    relative_to_text = str(normalized.get("music_skip_relative_to", "")).strip()
    if not relative_to_text and input_dir is not None:
        normalized["music_skip_relative_to"] = str(input_dir)

    subfolder_name = str(normalized.get("music_skip_subfolder_name", "无需处理")).strip()
    normalized["music_skip_subfolder_name"] = subfolder_name or "无需处理"
    return normalized


def normalize_subtitle_mode_override(overrides: dict[str, object], video_path: Path) -> tuple[dict[str, object], str | None]:
    normalized = dict(overrides)
    subtitle_mode = str(normalized.get("subtitle_mode", "auto")).strip().lower()
    if subtitle_mode != "extract":
        return normalized, None

    inspection = inspect_video_path(video_path)
    if int(inspection.get("subtitle_stream_count", 0)) > 0:
        return normalized, None

    normalized["subtitle_mode"] = "auto"
    warning = (
        f"{video_path.name}: no embedded text subtitle stream was found, "
        "so subtitle_mode was changed from 'extract' to 'auto'."
    )
    return normalized, warning


def build_output_layout_overrides(
    output_root: str,
    input_dir: Path | None,
    video_path: Path,
) -> dict[str, object]:
    output_root_path = Path(output_root)
    relative_parent = Path()
    if input_dir is not None and video_path.is_relative_to(input_dir):
        relative_parent = video_path.relative_to(input_dir).parent

    work_root = output_root_path / "_jobs" / relative_parent
    final_output_dir = output_root_path / relative_parent
    return {
        "output_root": work_root.as_posix(),
        "final_output_dir": final_output_dir.as_posix(),
    }


def build_manual_skip_overrides(
    copy_root: str,
    input_dir: Path | None,
    skipped_subfolder_name: str,
) -> dict[str, object]:
    relative_to = input_dir if input_dir is not None else None
    return {
        "manual_skip_copy_root": copy_root,
        "manual_skip_relative_to": str(relative_to) if relative_to is not None else "",
        "manual_skip_subfolder_name": skipped_subfolder_name,
        "manual_skip_copy_only": True,
    }


def copy_unprocessed_videos(
    video_jobs: list[dict[str, object]],
    *,
    input_dir: Path | None,
    output_root: str,
    skipped_subfolder_name: str,
    overwrite: bool,
) -> list[Path]:
    copied_paths: list[Path] = []
    destination_root = Path(output_root)
    if skipped_subfolder_name.strip():
        destination_root = destination_root / skipped_subfolder_name.strip()

    for item in video_jobs:
        video_path = coerce_path(item.get("input_path", "")).resolve()
        if not video_path.exists() or not video_path.is_file():
            raise FileNotFoundError(video_path)

        relative_root = input_dir or video_path.parent
        try:
            relative_path = video_path.relative_to(relative_root)
        except ValueError:
            relative_path = Path(video_path.name)

        destination = destination_root / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        if destination.exists() and not overwrite:
            copied_paths.append(destination)
            continue
        shutil.copy2(video_path, destination)
        copied_paths.append(destination)
    return copied_paths


def generate_manifest_from_payload(payload: dict[str, object]) -> tuple[Path, int, int, int]:
    manifest_path = coerce_path(payload.get("manifest_path", "")).resolve()
    output_root = str(payload.get("output_root", "output")).strip() or "output"
    processed_subfolder_name = str(payload.get("processed_subfolder_name", "已处理视频")).strip() or "已处理视频"
    skipped_subfolder_name = str(payload.get("skipped_subfolder_name", "未处理视频")).strip() or "未处理视频"
    skipped_copy_root = str(payload.get("skipped_copy_root", "")).strip() or output_root
    input_dir_text = str(payload.get("input_dir", "")).strip()
    input_dir = coerce_path(input_dir_text).resolve() if input_dir_text else None
    recursive_scan = bool(payload.get("recursive_scan", False))
    overrides = normalize_music_skip_overrides(dict(payload.get("overrides", {}) or {}), input_dir)
    video_jobs = list(payload.get("video_jobs", []) or [])
    processed_output_root = str((Path(output_root) / processed_subfolder_name).resolve())
    selected_count = 0
    skipped_count = 0

    if video_jobs:
        selected_video_jobs = [item for item in video_jobs if bool(item.get("selected", True))]
        unselected_video_jobs = [item for item in video_jobs if not bool(item.get("selected", True))]
        if not selected_video_jobs:
            raise ValueError("No videos were selected for this batch.")

        videos: list[Path] = []
        forced_ids: list[str | None] = []
        job_overrides: list[dict[str, object]] = []
        for item in selected_video_jobs:
            video_path = coerce_path(item.get("input_path", "")).resolve()
            if not video_path.exists() or not video_path.is_file():
                raise FileNotFoundError(video_path)
            videos.append(video_path)
            forced_ids.append(str(item.get("id", "")).strip() or slugify(video_path.stem))
            item_overrides = dict(item.get("overrides", {}) or {})
            item_overrides.update(build_output_layout_overrides(processed_output_root, input_dir, video_path))
            if bool(item_overrides.get("auto_skip_music_only", False)):
                if not str(item_overrides.get("music_skip_copy_root", "")).strip():
                    item_overrides["music_skip_copy_root"] = skipped_copy_root
                if not str(item_overrides.get("music_skip_subfolder_name", "")).strip():
                    item_overrides["music_skip_subfolder_name"] = skipped_subfolder_name
            item_overrides = normalize_music_skip_overrides(item_overrides, input_dir)
            normalized_overrides, _warning = normalize_subtitle_mode_override(
                item_overrides,
                video_path,
            )
            job_overrides.append(normalized_overrides)

        copy_unprocessed_videos(
            unselected_video_jobs,
            input_dir=input_dir,
            output_root=skipped_copy_root,
            skipped_subfolder_name=skipped_subfolder_name,
            overwrite=bool(overrides.get("overwrite", False)),
        )

        manifest_text = build_batch_manifest(
            input_dir=videos[0].parent,
            output_root=output_root,
            videos=videos,
            overrides=overrides,
            job_overrides=job_overrides,
            forced_job_ids=forced_ids,
            whisperx_overrides=None,
            openai_overrides=None,
        )
        video_count = len(videos)
        selected_count = len(selected_video_jobs)
        skipped_count = len(unselected_video_jobs)
    else:
        if input_dir is None:
            raise FileNotFoundError("Input directory is required.")
        if not input_dir.exists() or not input_dir.is_dir():
            raise FileNotFoundError(input_dir)

        videos = discover_videos(input_dir, recursive=recursive_scan)
        if not videos:
            raise ValueError(f"No supported videos found in: {input_dir}")

        job_overrides = [
            build_output_layout_overrides(processed_output_root, input_dir, video_path)
            for video_path in videos
        ]

        manifest_text = build_batch_manifest(
            input_dir=input_dir,
            output_root=output_root,
            videos=videos,
            overrides=overrides,
            job_overrides=job_overrides,
        )
        video_count = len(videos)
        selected_count = len(videos)
        skipped_count = 0

    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(manifest_text, encoding="utf-8")
    return manifest_path, video_count, selected_count, skipped_count


def generate_single_manifest_from_payload(payload: dict[str, object]) -> Path:
    video_path = coerce_path(payload.get("video_path", "")).resolve()
    manifest_path = coerce_path(payload.get("manifest_path", "")).resolve()
    output_root = str(payload.get("output_root", "output")).strip() or "output"

    if not video_path.exists() or not video_path.is_file():
        raise FileNotFoundError(video_path)

    overrides = dict(payload.get("overrides", {}) or {})
    overrides.update(build_output_layout_overrides(output_root, video_path.parent, video_path))
    overrides = normalize_music_skip_overrides(overrides, video_path.parent)
    overrides, _warning = normalize_subtitle_mode_override(overrides, video_path)
    preferred_job_id = str(payload.get("job_id", "")).strip() or slugify(video_path.stem)
    manifest_text = build_single_manifest(
        video_path=video_path,
        output_root=output_root,
        overrides=overrides,
        job_id=preferred_job_id,
    )
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(manifest_text, encoding="utf-8")
    return manifest_path


def run_manifest_worker(
    state: AppState,
    manifest_path: Path,
    jobs: list[JobConfig] | None = None,
    *,
    reset_jobs: bool = True,
) -> None:
    try:
        load_local_env()
        if jobs is None:
            jobs = load_jobs(manifest_path)
        if reset_jobs:
            state.set_jobs(jobs)
        success_count = 0
        failure_count = 0
        for job in jobs:
            if should_stop(state):
                state.log("[WARN] Batch stopped before starting the next job.")
                mark_remaining_jobs_stopped(state, jobs, current_job_id=job.id, include_current=True)
                break
            state.log(f"[START] {job.id}")
            state.update_job(job.id, status="running", current_stage="source", message="Starting pipeline.")
            try:
                paths = run_job(
                    job,
                    progress=make_progress_callback(state, job),
                    cancel_check=make_cancel_check(state),
                )
                success_count += 1
                state.update_job(job.id, status="done", current_stage="complete", message="Run complete.")
                state.log(f"[DONE]  {job.id}")
                if paths.source_srt.exists():
                    state.log(f"       Source SRT: {paths.source_srt}")
                if paths.target_srt.exists():
                    state.log(f"       Target SRT: {paths.target_srt}")
                metadata_path = paths.metadata_json
                if metadata_path.exists():
                    try:
                        metadata_payload = json.loads(metadata_path.read_text(encoding="utf-8"))
                    except (OSError, json.JSONDecodeError):
                        metadata_payload = {}
                    skip_copy = metadata_payload.get("skip_copy_destination")
                    if skip_copy:
                        state.log(f"       Skipped Copy: {skip_copy}")
                if paths.dubbed_video.exists():
                    state.log(f"       Dubbed MP4: {paths.dubbed_video}")
                if paths.hard_subtitle_video.exists():
                    state.log(f"       Hard-sub MP4: {paths.hard_subtitle_video}")
                if paths.soft_subtitle_video.exists():
                    state.log(f"       Soft-sub MP4: {paths.soft_subtitle_video}")
            except PipelineCancelled:
                state.update_job(job.id, status="stopped", message="Stopped by user.")
                state.log(f"[WARN] {job.id}: stopped by user")
                mark_remaining_jobs_stopped(state, jobs, current_job_id=job.id)
                break
            except Exception as exc:  # noqa: BLE001
                failure_count += 1
                state.update_job(job.id, status="error", message=str(exc))
                state.log(f"[ERROR] {job.id}: {exc}")
        state.log(f"[INFO] Batch complete. Success: {success_count}, Failed: {failure_count}")
    except Exception as exc:  # noqa: BLE001
        state.log(f"[ERROR] Batch startup failed: {exc}")
        state.log(traceback.format_exc().strip())
        with state.lock:
            state.last_error = str(exc)
    finally:
        with state.lock:
            state.running = False
            state.stop_requested = False


def validate_job_inputs(jobs: list[JobConfig]) -> None:
    failures: list[str] = []
    for job in jobs:
        try:
            ensure_media_path_readable(job.input_path)
        except ExternalToolError as exc:
            failures.append(f"{job.id}: {exc}")
        if len(failures) >= 3:
            break

    if failures:
        preview = "\n".join(failures)
        raise ValueError(
            "Manifest contains unreadable input videos. Fix the source paths before running:\n" + preview
        )


def serve(host: str = "127.0.0.1", port: int = 8765) -> None:
    load_local_env()
    state = AppState()
    state.log("Browser UI ready. Choose a video folder, save the API key, generate a manifest, then start the batch run.")
    server = ThreadingHTTPServer((host, port), create_handler(state))
    print(f"Subtitle Pipeline UI running at http://{host}:{port}")
    try:
        server.serve_forever()
    finally:
        server.server_close()


def main(argv: list[str] | None = None) -> int:
    host = "127.0.0.1"
    port = 8765
    if argv:
        if len(argv) >= 1:
            host = argv[0]
        if len(argv) >= 2:
            port = int(argv[1])
    serve(host=host, port=port)
    return 0


def build_job_status(job: JobConfig) -> dict[str, object]:
    stage_specs = [
        {
            "key": "source",
            "label": "1. 提取中文字幕",
            "status": "pending",
            "detail": "提取或转写原始中文字幕并保存 source.srt / source.json。",
        },
        {
            "key": "translation",
            "label": "2. 翻译英文字幕",
            "status": "pending",
            "detail": "把中文字幕翻成英文并保存 en.srt / en.json。",
        },
        {
            "key": "dubbing",
            "label": "3. 生成英文配音",
            "status": "pending" if job.render_dubbed_video else "disabled",
            "detail": "生成英文 TTS 音频并合成 dubbed.mp4。",
        },
        {
            "key": "hardsub",
            "label": "4. 输出硬字幕视频",
            "status": "pending" if job.render_hard_subtitle_video else "disabled",
            "detail": "黑条或模糊处理后，输出带英文字幕的 hardsub.mp4。",
        },
        {
            "key": "softsub",
            "label": "5. 输出软字幕视频",
            "status": "pending" if job.render_soft_subtitle_video else "disabled",
            "detail": "封装英文软字幕，输出 softsub.mp4。",
        },
    ]

    stop_stage = normalize_stop_stage(job.stop_after_stage)
    stage_order = ["source", "translation", "dubbing", "hardsub", "softsub"]
    if stop_stage in stage_order:
        stop_index = stage_order.index(stop_stage)
        for index, stage in enumerate(stage_specs):
            if index > stop_index:
                stage["status"] = "disabled"
                stage["detail"] = "当前流程设置为在更早步骤停止。"

    return {
        "id": job.id,
        "status": "queued",
        "current_stage": "",
        "message": "",
        "stop_after_stage": stop_stage,
        "artifacts": {},
        "stages": stage_specs,
    }


def make_cancel_check(state: AppState):
    def cancel_check() -> None:
        if should_stop(state):
            raise PipelineCancelled("Stopped by user.")

    return cancel_check


def should_stop(state: AppState) -> bool:
    with state.lock:
        return state.stop_requested


def mark_jobs_for_rerun(state: AppState, failed_ids: list[str]) -> None:
    with state.lock:
        for job in state.jobs:
            if str(job.get("id")) in failed_ids:
                job["status"] = "queued"
                job["current_stage"] = ""
                job["message"] = "Queued for rerun."
                job["artifacts"] = {}
                for stage in job.get("stages", []):
                    if stage.get("status") not in {"disabled"}:
                        stage["status"] = "pending"


def mark_remaining_jobs_stopped(
    state: AppState,
    jobs: list[JobConfig],
    current_job_id: str,
    *,
    include_current: bool = False,
) -> None:
    mark = include_current
    with state.lock:
        for item in state.jobs:
            job_id = str(item.get("id"))
            if job_id == current_job_id:
                if include_current and item.get("status") in {"queued", "running"}:
                    item["status"] = "stopped"
                    item["message"] = "Skipped because the batch was stopped."
                mark = True
                continue
            if mark and item.get("status") in {"queued", "running"}:
                item["status"] = "stopped"
                item["message"] = "Skipped because the batch was stopped."


def sanitize_filename(value: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9._-]+", "_", value).strip("._-")
    return cleaned or "video"


def mask_api_key_suffix(value: str) -> str:
    value = (value or "").strip()
    if len(value) < 4:
        return ""
    return value[-4:]


def normalize_stop_stage(raw_value: str) -> str:
    normalized = (raw_value or "complete").strip().lower()
    aliases = {
        "source_subtitles": "source",
        "extract": "source",
        "dub": "dubbing",
        "full": "complete",
        "all": "complete",
    }
    return aliases.get(normalized, normalized)


def make_progress_callback(state: AppState, job: JobConfig):
    def callback(stage: str, status: str, message: str, artifacts: dict[str, object] | None = None) -> None:
        stage_labels = {
            "source": "中文字幕提取",
            "translation": "英文字幕翻译",
            "dubbing": "英文配音",
            "hardsub": "硬字幕输出",
            "softsub": "软字幕输出",
            "metadata": "元数据写入",
        }
        label = stage_labels.get(stage, stage)
        state.update_job(
            job.id,
            current_stage=stage,
            message=message,
            stage_key=stage,
            stage_status=status,
            detail=message,
            artifacts=artifacts,
        )
        state.log(f"[{status.upper():7}] {job.id} | {label} | {message}")
        if artifacts:
            for key, value in artifacts.items():
                if value:
                    state.log(f"          {key}: {value}")

    return callback


if __name__ == "__main__":
    import sys

    raise SystemExit(main(sys.argv[1:]))
