# Changelog

All notable changes to Video Subtitle Pipeline will be documented in this file.

## [Unreleased]

### Added

- **本地音色试听**：GPT-SoVITS 本地参考音配置区域（默认/提问/回答音色）每个下拉框旁新增 ▶ 试听按钮，选中本地音色后可直接播放参考音频预览
- **批量快捷设置音色试听**：批量面板"当前视频快捷设置"底部新增紧凑试听条，切换默认音色时一键试听（支持 OpenAI 缓存音频和 GPT-SoVITS 本地音频）
- **批量会话持久化**：批量视频列表及每条视频的独立设置自动保存到 `localStorage`，关闭/刷新页面后重新打开可自动恢复，包括视频列表、勾选状态、每条视频的 overrides、输入/输出路径等
- **GPT-SoVITS 诊断日志**：`build_gptsovits_request_payload` 新增详细 INFO 日志（text_lang、prompt_lang、ref_audio、speed_factor 等），`prompt_text` 为空时输出 WARNING 提示
- **参考音频自动转写**：GPT-SoVITS 参考文本输入框旁新增"自动转写"按钮，调用 WhisperX 自动识别参考音频中的实际语音内容，自动填入 `prompt_text` 和 `prompt_lang`，并保存到 `local_voice_library.json`
- **批量修正所有音色**：GPT-SoVITS 配置区底部新增"批量修正所有本地音色 prompt_text"按钮，一键用 WhisperX 转写所有音色库中的参考音频，支持"覆盖已有"选项
- **4 种新声音风格**：`VOICE_PROFILE_INSTRUCTIONS` 新增 `fast_energetic`（高能量快节奏）、`rapid_storyteller`（动态叙事）、`crisp_professional`（干脆专业）、`bright_female_fast`（明亮活泼快语速女声）
- **3 个新内容预设**：
  - `fast_male` — 快节奏男声旁白（echo + fast_energetic，问答分离声线）
  - `fast_female` — 快节奏女声旁白（nova + bright_female_fast，问答分离声线）
  - `dynamic_narrator` — 动态叙事旁白（fable + rapid_storyteller，问答分离声线）

### Changed

- **`tts_max_speed` 默认值提升**：`1.35` → `1.65`（`models.py` + `manifest_tools.py`），加快节奏短视频配音时序适配
- **内容预设默认值改为 `custom_manual`**：不再自动套"治愈女声"，改为手动自定义，用户可按视频类型自主选择
- 预设相关提示文案更新，强调快节奏场景适用"快节奏男声/女声"
- `ttsProfile`、`qaQuestionProfile`、`qaAnswerProfile` 下拉框新增 4 个快节奏风格选项

### Fixed

- **音画不同步**：`mix_dubbed_audio` 为每个配音 clip 添加 `atrim` 硬截断滤镜，确保即使加速不足，音频也不会溢出字幕时间窗口
- **多段声音重叠**：新增 `_resolve_global_clip_overlaps` 函数，作为 `tighten_same_voice_clip_timing` 的第二遍扫描，检测并修正所有跨角色（question/answer）重叠，优先加速、加速不够则后移片段

### Files Changed

| File | Change |
|------|--------|
| `src/subtitle_pipeline/webui/index.html` | 添加试听按钮 UI、批量试听条、新预设选项、新风格下拉框 |
| `src/subtitle_pipeline/webui/app.js` | 添加试听逻辑、新预设分支、试听状态同步、批量会话 localStorage 持久化（saveBatchSession / loadBatchSession / clearBatchSession） |
| `src/subtitle_pipeline/webui/styles.css` | 添加 `.select-with-preview`、`.inline-preview-btn`、`.local-voice-preview-bar` 样式 |
| `src/subtitle_pipeline/dubbing.py` | 新增 4 种风格指令、`atrim` 硬截断、`_resolve_global_clip_overlaps`、GPT-SoVITS 诊断日志 |
| `src/subtitle_pipeline/webapp.py` | 新增 `/api/transcribe_reference` 和 `/api/batch_transcribe_voices` 端点、`_run_whisperx_on_audio` 转写函数 |
| `src/subtitle_pipeline/models.py` | `tts_max_speed` 默认值 1.35 → 1.65 |
| `src/subtitle_pipeline/manifest_tools.py` | `tts_max_speed` 默认值 1.35 → 1.65 |

---

## [2025-04-29] — Initial Documentation

### Added

- `DOCUMENTATION.md` — 完整中文项目文档，涵盖架构、配置、使用流程等
