from __future__ import annotations

import queue
import threading
import traceback
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path

from subtitle_pipeline.config import load_jobs
from subtitle_pipeline.local_env import load_local_env, save_local_env
from subtitle_pipeline.manifest_tools import build_batch_manifest, discover_videos
from subtitle_pipeline.pipeline import run_job


APP_TITLE = "Video Subtitle Pipeline"


class PipelineGUI:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("1020x760")

        self.log_queue: queue.Queue[str] = queue.Queue()
        self.worker_thread: threading.Thread | None = None

        self.input_dir_var = tk.StringVar(value=r"F:\videos\douyin")
        self.manifest_path_var = tk.StringVar(value=r"F:\Codex_Project\Video_Subtitle_Pipeline\batch_jobs.toml")
        self.output_root_var = tk.StringVar(value="output")
        self.source_lang_var = tk.StringVar(value="zh")
        self.target_lang_var = tk.StringVar(value="en")
        self.mask_mode_var = tk.StringVar(value="black_bar")
        self.tts_voice_var = tk.StringVar(value="cedar")
        self.tts_profile_var = tk.StringVar(value="cinematic_baritone")
        self.tts_timing_var = tk.StringVar(value="fit")
        self.audio_mix_var = tk.StringVar(value="duck_original")
        self.original_audio_volume_var = tk.StringVar(value="0.12")
        self.mask_bottom_ratio_var = tk.StringVar(value="0.18")
        self.translate_batch_size_var = tk.StringVar(value="40")
        self.api_key_var = tk.StringVar(value="")
        self.render_dubbed_var = tk.BooleanVar(value=True)
        self.render_hard_var = tk.BooleanVar(value=True)
        self.render_soft_var = tk.BooleanVar(value=True)
        self.overlay_subtitles_var = tk.BooleanVar(value=True)
        self.overwrite_var = tk.BooleanVar(value=False)

        self.local_env = load_local_env()
        self.api_key_var.set(self.local_env.get("OPENAI_API_KEY", os.environ.get("OPENAI_API_KEY", "")))

        self._build_layout()
        self.root.after(150, self._drain_log_queue)

    def _build_layout(self) -> None:
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)

        form = ttk.Frame(self.root, padding=12)
        form.grid(row=0, column=0, sticky="nsew")
        form.columnconfigure(1, weight=1)
        form.columnconfigure(3, weight=1)

        row = 0
        self._add_entry_row(form, row, "视频目录", self.input_dir_var, self._browse_input_dir)
        row += 1
        self._add_entry_row(form, row, "Manifest 文件", self.manifest_path_var, self._browse_manifest_path)
        row += 1
        self._add_entry_row(form, row, "输出根目录", self.output_root_var, None)
        row += 1

        self._add_combo_row(
            form,
            row,
            "源语言",
            self.source_lang_var,
            ["zh", "en"],
            "目标语言",
            self.target_lang_var,
            ["en", "zh"],
        )
        row += 1
        self._add_combo_row(
            form,
            row,
            "遮盖模式",
            self.mask_mode_var,
            ["black_bar", "blur_band", "none"],
            "TTS 音色",
            self.tts_voice_var,
            ["cedar", "marin", "alloy", "echo", "fable", "onyx", "nova", "shimmer"],
        )
        row += 1
        self._add_combo_row(
            form,
            row,
            "声音风格",
            self.tts_profile_var,
            ["cinematic_baritone", "warm_narrator", "neutral_explainer"],
            "时间对齐",
            self.tts_timing_var,
            ["fit", "insert"],
        )
        row += 1
        self._add_combo_row(
            form,
            row,
            "音频混音",
            self.audio_mix_var,
            ["duck_original", "tts_only"],
            "批次翻译大小",
            self.translate_batch_size_var,
            ["20", "40", "60", "80"],
        )
        row += 1
        self._add_entry_pair_row(
            form,
            row,
            "底部遮盖比例",
            self.mask_bottom_ratio_var,
            "原音量",
            self.original_audio_volume_var,
        )
        row += 1
        self._add_secret_row(form, row)
        row += 1

        toggles = ttk.Frame(form)
        toggles.grid(row=row, column=0, columnspan=4, sticky="w", pady=(8, 0))
        for text, variable in [
            ("英文配音", self.render_dubbed_var),
            ("硬字幕 MP4", self.render_hard_var),
            ("软字幕 MP4", self.render_soft_var),
            ("叠加英文字幕", self.overlay_subtitles_var),
            ("覆盖已有产物", self.overwrite_var),
        ]:
            ttk.Checkbutton(toggles, text=text, variable=variable).pack(side=tk.LEFT, padx=(0, 16))

        row += 1
        buttons = ttk.Frame(form)
        buttons.grid(row=row, column=0, columnspan=4, sticky="w", pady=(12, 0))
        ttk.Button(buttons, text="生成批处理 Manifest", command=self.generate_manifest).pack(side=tk.LEFT)
        ttk.Button(buttons, text="运行 Manifest", command=self.run_manifest).pack(side=tk.LEFT, padx=(10, 0))
        ttk.Button(buttons, text="打开项目目录", command=self.open_project_dir).pack(side=tk.LEFT, padx=(10, 0))

        log_frame = ttk.LabelFrame(self.root, text="运行日志", padding=12)
        log_frame.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)

        self.log_text = tk.Text(log_frame, wrap="word", font=("Consolas", 10))
        self.log_text.grid(row=0, column=0, sticky="nsew")
        log_scroll = ttk.Scrollbar(log_frame, orient="vertical", command=self.log_text.yview)
        log_scroll.grid(row=0, column=1, sticky="ns")
        self.log_text.configure(yscrollcommand=log_scroll.set)

        self._log("当前报错原因不是 conda 环境坏了，而是 jobs.example.toml 里的输入视频路径不存在。")
        self._log("建议先在这里选视频目录，生成 manifest，再运行批处理。")
        if self.api_key_var.get().strip():
            self._log("已检测到项目级 OpenAI API key 配置。")
        else:
            self._log("还没有配置 OpenAI API key，可在上方输入并保存到 F:\\Codex_Project\\Video Subtitle Pipeline\\.env.local。")

    def _add_entry_row(
        self,
        parent: ttk.Frame,
        row: int,
        label: str,
        variable: tk.StringVar,
        browse_command: object | None,
    ) -> None:
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Entry(parent, textvariable=variable).grid(row=row, column=1, columnspan=2, sticky="ew", pady=4)
        if browse_command is not None:
            ttk.Button(parent, text="浏览", command=browse_command).grid(row=row, column=3, sticky="ew", pady=4)

    def _add_entry_pair_row(
        self,
        parent: ttk.Frame,
        row: int,
        label_left: str,
        variable_left: tk.StringVar,
        label_right: str,
        variable_right: tk.StringVar,
    ) -> None:
        ttk.Label(parent, text=label_left).grid(row=row, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Entry(parent, textvariable=variable_left).grid(row=row, column=1, sticky="ew", pady=4)
        ttk.Label(parent, text=label_right).grid(row=row, column=2, sticky="w", padx=(16, 8), pady=4)
        ttk.Entry(parent, textvariable=variable_right).grid(row=row, column=3, sticky="ew", pady=4)

    def _add_combo_row(
        self,
        parent: ttk.Frame,
        row: int,
        left_label: str,
        left_var: tk.StringVar,
        left_values: list[str],
        right_label: str,
        right_var: tk.StringVar,
        right_values: list[str],
    ) -> None:
        ttk.Label(parent, text=left_label).grid(row=row, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Combobox(parent, textvariable=left_var, values=left_values, state="readonly").grid(
            row=row,
            column=1,
            sticky="ew",
            pady=4,
        )
        ttk.Label(parent, text=right_label).grid(row=row, column=2, sticky="w", padx=(16, 8), pady=4)
        ttk.Combobox(parent, textvariable=right_var, values=right_values, state="readonly").grid(
            row=row,
            column=3,
            sticky="ew",
            pady=4,
        )

    def _add_secret_row(self, parent: ttk.Frame, row: int) -> None:
        ttk.Label(parent, text="OpenAI API Key").grid(row=row, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Entry(parent, textvariable=self.api_key_var, show="*").grid(
            row=row,
            column=1,
            columnspan=2,
            sticky="ew",
            pady=4,
        )
        ttk.Button(parent, text="保存到项目", command=self.save_api_key).grid(row=row, column=3, sticky="ew", pady=4)

    def _browse_input_dir(self) -> None:
        selected = filedialog.askdirectory(title="选择视频目录", initialdir=self.input_dir_var.get() or "F:\\")
        if not selected:
            return
        self.input_dir_var.set(selected)
        default_manifest = Path(selected) / "batch_jobs.toml"
        self.manifest_path_var.set(str(default_manifest))

    def _browse_manifest_path(self) -> None:
        selected = filedialog.asksaveasfilename(
            title="选择 Manifest 文件",
            defaultextension=".toml",
            filetypes=[("TOML files", "*.toml"), ("All files", "*.*")],
            initialfile=Path(self.manifest_path_var.get() or "batch_jobs.toml").name,
        )
        if selected:
            self.manifest_path_var.set(selected)

    def generate_manifest(self) -> None:
        try:
            self._apply_api_key_to_env()
            input_dir = Path(self.input_dir_var.get()).resolve()
            manifest_path = Path(self.manifest_path_var.get()).resolve()
            if not input_dir.exists():
                raise FileNotFoundError(input_dir)

            videos = discover_videos(input_dir)
            if not videos:
                raise ValueError(f"目录里没有找到支持的视频文件: {input_dir}")

            manifest_text = build_batch_manifest(
                input_dir=input_dir,
                output_root=self.output_root_var.get().strip() or "output",
                videos=videos,
                overrides=self._manifest_overrides(),
            )
            manifest_path.parent.mkdir(parents=True, exist_ok=True)
            manifest_path.write_text(manifest_text, encoding="utf-8")
            self._log(f"[DONE] 已生成 Manifest: {manifest_path}")
            self._log(f"       视频数量: {len(videos)}")
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("生成失败", str(exc))
            self._log(f"[ERROR] 生成 Manifest 失败: {exc}")

    def run_manifest(self) -> None:
        self._apply_api_key_to_env()
        manifest_path = Path(self.manifest_path_var.get()).resolve()
        if not manifest_path.exists():
            messagebox.showerror("文件不存在", f"Manifest 不存在:\n{manifest_path}")
            return
        if self.worker_thread and self.worker_thread.is_alive():
            messagebox.showinfo("任务仍在运行", "请先等待当前批处理结束。")
            return

        try:
            jobs = load_jobs(manifest_path)
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Manifest 错误", str(exc))
            return

        if self._jobs_require_openai(jobs) and not os.environ.get("OPENAI_API_KEY", "").strip():
            messagebox.showerror("缺少 API Key", "当前任务需要 OpenAI API key，请先填写并保存。")
            return

        self.worker_thread = threading.Thread(
            target=self._run_manifest_worker,
            args=(jobs,),
            daemon=True,
        )
        self.worker_thread.start()
        self._log(f"[INFO] 开始运行: {manifest_path}")

    def open_project_dir(self) -> None:
        project_root = Path(__file__).resolve().parents[2]
        try:
            os.startfile(project_root)  # type: ignore[attr-defined]
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("打开失败", str(exc))

    def save_api_key(self) -> None:
        api_key = self.api_key_var.get().strip()
        if not api_key:
            messagebox.showerror("缺少内容", "请输入 OpenAI API key。")
            return

        env_file = save_local_env({"OPENAI_API_KEY": api_key})
        os.environ["OPENAI_API_KEY"] = api_key
        self._log(f"[DONE] API key 已保存到 {env_file}")
        messagebox.showinfo("保存成功", f"API key 已保存到:\n{env_file}")

    def _run_manifest_worker(self, jobs: list[object]) -> None:
        try:
            for job in jobs:
                self._log(f"[START] {job.id}")
                paths = run_job(job)
                self._log(f"[DONE]  {job.id}")
                self._log(f"       字幕: {paths.target_srt}")
                if paths.dubbed_video.exists():
                    self._log(f"       配音视频: {paths.dubbed_video}")
                if paths.hard_subtitle_video.exists():
                    self._log(f"       硬字幕视频: {paths.hard_subtitle_video}")
                if paths.soft_subtitle_video.exists():
                    self._log(f"       软字幕视频: {paths.soft_subtitle_video}")
            self._log("[INFO] 批处理完成")
        except Exception as exc:  # noqa: BLE001
            self._log(f"[ERROR] {exc}")
            self._log(traceback.format_exc().strip())

    def _manifest_overrides(self) -> dict[str, object]:
        return {
            "source_language": self.source_lang_var.get().strip() or "zh",
            "target_language": self.target_lang_var.get().strip() or "en",
            "mask_mode": self.mask_mode_var.get().strip() or "black_bar",
            "mask_bottom_ratio": float(self.mask_bottom_ratio_var.get()),
            "render_dubbed_video": self.render_dubbed_var.get(),
            "render_hard_subtitle_video": self.render_hard_var.get(),
            "render_soft_subtitle_video": self.render_soft_var.get(),
            "overlay_subtitles": self.overlay_subtitles_var.get(),
            "overwrite": self.overwrite_var.get(),
            "tts_voice": self.tts_voice_var.get().strip() or "cedar",
            "tts_voice_profile": self.tts_profile_var.get().strip() or "cinematic_baritone",
            "tts_timing_mode": self.tts_timing_var.get().strip() or "fit",
            "audio_mix_mode": self.audio_mix_var.get().strip() or "duck_original",
            "original_audio_volume": float(self.original_audio_volume_var.get()),
            "translate_batch_size": int(self.translate_batch_size_var.get()),
        }

    def _apply_api_key_to_env(self) -> None:
        api_key = self.api_key_var.get().strip()
        if api_key:
            os.environ["OPENAI_API_KEY"] = api_key

    def _jobs_require_openai(self, jobs: list[object]) -> bool:
        for job in jobs:
            if getattr(job, "transcriber", "") == "openai_transcribe_diarize":
                return True
            if getattr(job, "translator", "") == "openai_chat" and not getattr(job, "skip_translation", False):
                return True
            if getattr(job, "render_dubbed_video", False) and getattr(job, "tts_provider", "") == "openai_speech":
                return True
        return False

    def _log(self, message: str) -> None:
        self.log_queue.put(message)

    def _drain_log_queue(self) -> None:
        while True:
            try:
                message = self.log_queue.get_nowait()
            except queue.Empty:
                break
            self.log_text.insert(tk.END, message + "\n")
            self.log_text.see(tk.END)
        self.root.after(150, self._drain_log_queue)


def main() -> int:
    root = tk.Tk()
    app = PipelineGUI(root)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())



