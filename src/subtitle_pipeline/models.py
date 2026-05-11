from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path


TEXT_SUBTITLE_CODECS = {
    "ass",
    "mov_text",
    "srt",
    "ssa",
    "subrip",
    "text",
    "ttml",
    "webvtt",
}


@dataclass(slots=True)
class Segment:
    index: int
    start: float
    end: float
    text: str
    speaker: str | None = None
    source: str = "unknown"

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(slots=True)
class SubtitleStream:
    index: int
    codec_name: str
    codec_type: str
    language: str | None
    title: str | None
    text_based: bool

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(slots=True)
class JobConfig:
    id: str
    input_path: Path
    output_root: Path
    final_output_dir: Path | None = None
    ffmpeg_bin: str = "ffmpeg"
    ffprobe_bin: str = "ffprobe"
    subtitle_mode: str = "auto"
    transcriber: str = "whisperx_cli"
    translator: str = "openai_chat"
    source_language: str = "zh"
    target_language: str = "en"
    overwrite: bool = False
    skip_translation: bool = False
    stop_after_stage: str = "complete"
    translate_mode: str = "whole_file"
    translate_fallback_to_chunked: bool = True
    translate_resume_chunked: bool = True
    audio_sample_rate: int = 16000
    audio_channels: int = 1
    translate_batch_size: int = 40
    whisperx_bin: str = "whisperx"
    whisper_model: str = "large-v3"
    whisper_device: str = "cuda"
    whisper_compute_type: str = "float16"
    whisper_extra_args: list[str] = field(default_factory=list)
    openai_api_key_env: str = "OPENAI_API_KEY"
    openai_base_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-4o-mini"
    openai_transcription_model: str = "gpt-4o-transcribe-diarize"
    render_hard_subtitle_video: bool = False
    render_soft_subtitle_video: bool = False
    render_dubbed_video: bool = False
    overlay_subtitles: bool = True
    mask_mode: str = "none"
    mask_bottom_ratio: float = 0.18
    mask_opacity: float = 1.0
    subtitle_font_name: str = "Arial"
    subtitle_font_size: int = 14
    subtitle_margin_v: int = 40
    subtitle_alignment: int = 2
    video_codec: str = "libx264"
    video_crf: int = 18
    video_preset: str = "medium"
    output_container: str = "mp4"
    soft_subtitle_container: str = "mp4"
    audio_mix_mode: str = "keep_original"
    original_audio_volume: float = 0.12
    dubbed_audio_codec: str = "aac"
    audio_output_sample_rate: int = 48000
    tts_provider: str = "openai_speech"
    tts_model: str = "gpt-4o-mini-tts"
    tts_voice: str = "cedar"
    tts_voice_profile: str = "cinematic_baritone"
    tts_instructions: str = ""
    tts_response_format: str = "wav"
    tts_gain: float = 2.5
    gptsovits_api_url: str = "http://127.0.0.1:9880/tts"
    gptsovits_ref_audio_path: str = ""
    gptsovits_prompt_text: str = ""
    gptsovits_prompt_lang: str = "zh"
    gptsovits_text_lang: str = ""
    gptsovits_top_k: int = 15
    gptsovits_top_p: float = 1.0
    gptsovits_temperature: float = 1.0
    gptsovits_text_split_method: str = "cut5"
    gptsovits_batch_size: int = 1
    gptsovits_speed_factor: float = 1.0
    gptsovits_fragment_interval: float = 0.3
    gptsovits_media_type: str = "wav"
    tts_timing_mode: str = "fit"
    tts_max_speed: float = 1.65
    tts_merge_gap: float = 0.18
    tts_max_chunk_duration: float = 8.0
    tts_max_chunk_chars: int = 180
    qa_dual_voice_mode: str = "auto"
    qa_question_tts_voice: str = "shimmer"
    qa_question_tts_voice_profile: str = "soothing_female"
    qa_answer_tts_voice: str = "cedar"
    qa_answer_tts_voice_profile: str = "cinematic_baritone"
    qa_question_ref_audio_path: str = ""
    qa_question_prompt_text: str = ""
    qa_answer_ref_audio_path: str = ""
    qa_answer_prompt_text: str = ""
    qa_overlap_strategy: str = "trim"
    enable_audio_separation: bool = False
    keep_separated_bgm_for_mix: bool = False
    use_separated_vocal_as_reference: bool = False
    separated_bgm_volume: float = 0.3
    uvr_workspace_root: Path | None = None
    uvr_primary_model: str = "HP5_only_main_vocal"
    uvr_cleanup_model: str = "VR-DeEchoAggressive"
    uvr_skip_cleanup: bool = False
    uvr_output_format: str = "wav"
    auto_skip_music_only: bool = False
    music_probe_seconds: int = 20
    music_probe_offset_ratio: float = 0.18
    music_skip_copy_root: Path | None = None
    music_skip_relative_to: Path | None = None
    music_skip_subfolder_name: str = "无需处理"

    @property
    def job_dir(self) -> Path:
        return self.output_root / self.id

    @property
    def work_dir(self) -> Path:
        return self.job_dir / "_work"


@dataclass(slots=True)
class JobPaths:
    job_dir: Path
    work_dir: Path
    tts_dir: Path
    extracted_audio: Path
    source_srt: Path
    target_srt: Path
    source_json: Path
    target_json: Path
    metadata_json: Path
    dubbed_audio: Path
    dubbed_video: Path
    hard_subtitle_video: Path
    soft_subtitle_video: Path
    separation_root: Path
    separated_reference_audio: Path
    separated_bgm_audio: Path
    separation_summary_json: Path


@dataclass(slots=True)
class TranscriptionResult:
    segments: list[Segment]
    raw_path: Path | None
    provider: str
