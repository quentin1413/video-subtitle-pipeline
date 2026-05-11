# Video Subtitle Pipeline — 完整中文文档

## 目录

- [一、项目简介](#一项目简介)
- [二、系统能力总览](#二系统能力总览)
- [三、架构设计](#三架构设计)
  - [3.1 整体架构图](#31-整体架构图)
  - [3.2 模块职责](#32-模块职责)
  - [3.3 数据流全链路](#33-数据流全链路)
- [四、环境搭建](#四环境搭建)
  - [4.1 前置要求](#41-前置要求)
  - [4.2 检查本地依赖](#42-检查本地依赖)
  - [4.3 创建 Conda 环境](#43-创建-conda-环境)
  - [4.4 激活环境](#44-激活环境)
  - [4.5 配置 API Key](#45-配置-api-key)
- [五、使用方式](#五使用方式)
  - [5.1 方式一：浏览器 Web UI（推荐）](#51-方式一浏览器-web-ui推荐)
  - [5.2 方式二：命令行 CLI](#52-方式二命令行-cli)
  - [5.3 方式三：Tkinter 桌面 GUI](#53-方式三tkinter-桌面-gui)
- [六、Pipeline 流水线详解](#六pipeline-流水线详解)
  - [6.1 Stage 1：源字幕提取（source）](#61-stage-1源字幕提取source)
  - [6.2 Stage 2：字幕翻译（translation）](#62-stage-2字幕翻译translation)
  - [6.3 Stage 3：英文配音（dubbing）](#63-stage-3英文配音dubbing)
  - [6.4 Stage 4：硬字幕视频输出（hardsub）](#64-stage-4硬字幕视频输出hardsub)
  - [6.5 Stage 5：软字幕视频输出（softsub）](#65-stage-5软字幕视频输出softsub)
  - [6.6 音乐视频自动跳过](#66-音乐视频自动跳过)
  - [6.7 音频分离（UVR5）](#67-音频分离uvr5)
  - [6.8 增量复用机制](#68-增量复用机制)
- [七、配置参数完全参考](#七配置参数完全参考)
  - [7.1 TOML 清单文件结构](#71-toml-清单文件结构)
  - [7.2 参数总表](#72-参数总表)
  - [7.3 语音风格（voice_profile）说明](#73-语音风格voice_profile说明)
  - [7.4 OpenAI 声音选项](#74-openai-声音选项)
- [八、输出文件说明](#八输出文件说明)
- [九、Web UI API 参考](#九web-ui-api-参考)
- [十、常见问题与排错](#十常见问题与排错)
- [十一、目录结构速查](#十一目录结构速查)

---

## 一、项目简介

**Video Subtitle Pipeline** 是一个面向 Windows 的**本地优先**视频字幕与配音批处理工具，主要针对从抖音等平台下载的短视频。

它的核心用途是：把中文短视频里的中文字幕提取出来，翻译成英文，然后用 AI 语音合成生成英文配音，最后输出带英文字幕和英文配音的视频成品。

**一句话总结**：丢进去一堆中文短视频 → 拿到一堆带英文配音 + 英文字幕的视频。

---

## 二、系统能力总览

| 编号 | 能力 | 说明 |
|------|------|------|
| 1 | 内嵌字幕提取 | 自动检测视频是否自带文本字幕轨道（SRT/ASS 等），有的话直接提取 |
| 2 | 语音转写回退 | 视频没有内嵌字幕时，自动用 OpenAI 语音转写或本地 WhisperX 从音频中转写字幕 |
| 3 | 字幕翻译 | 把中文字幕翻译成英文（或其他目标语言） |
| 4 | 英文配音 | 用 OpenAI TTS 或本地 GPT-SoVITS 生成英文配音 |
| 5 | 硬字幕视频 | 在画面底部遮盖原中文字幕区域，叠加英文硬字幕，输出 MP4 |
| 6 | 软字幕视频 | 把英文字幕作为可切换的字幕轨道封装进 MP4/MKV |
| 7 | 批量处理 | 扫描一个文件夹里的所有视频，生成 TOML 清单，一键批处理 |
| 8 | 音乐视频自动跳过 | 自动识别纯音乐/唱歌类视频，跳过翻译和配音 |
| 9 | 音频分离 | 可选调用本地 UVR5 模型分离人声和背景音乐 |
| 10 | 问答双声道 | 自动检测问答式对话模式，为提问者和回答者分配不同声音 |

---

## 三、架构设计

### 3.1 整体架构图

```
用户入口
  ├── 浏览器 Web UI (http://127.0.0.1:8765)
  ├── 命令行 CLI (python -m subtitle_pipeline)
  └── Tkinter 桌面 GUI
        │
        ▼
   ┌──────────────────────────────────┐
   │         Pipeline 调度引擎          │
   │         (pipeline.py)            │
   │                                  │
   │  source → translation → dubbing  │
   │       → hardsub → softsub       │
   └──────┬──────┬──────┬──────┬─────┘
          │      │      │      │
   ┌──────▼──┐ ┌─▼────┐ ┌▼─────┐ ┌▼──────┐
   │ 字幕提取 │ │ 翻译  │ │ 配音  │ │ 视频渲染│
   │         │ │      │ │      │ │        │
   │·内嵌提取│ │·OpenAI│ │·OpenAI│ │·FFmpeg │
   │·WhisperX│ │  Chat │ │  TTS │ │·遮盖   │
   │·OpenAI  │ │      │ │·GPT  │ │·叠加字幕│
   │  转写   │ │      │ │ SoVITS│ │·混流   │
   └─────────┘ └──────┘ └──────┘ └────────┘
        │          │        │          │
        ▼          ▼        ▼          ▼
   ┌──────────────────────────────────────┐
   │         FFmpeg (外部工具)             │
   │   音频提取 · 视频混流 · 滤镜渲染       │
   └──────────────────────────────────────┘
        │          │        │
        ▼          ▼        ▼
   ┌────────┐ ┌────────┐ ┌──────────────┐
   │ OpenAI │ │WhisperX│ │ GPT-SoVITS   │
   │  API   │ │(本地)   │ │ (本地API)     │
   └────────┘ └────────┘ └──────────────┘
```

### 3.2 模块职责

| 模块文件 | 职责 |
|----------|------|
| `pipeline.py` | **核心调度器**。按照 source → translation → dubbing → hardsub → softsub 的顺序依次执行，处理增量复用、阶段停止、进度上报、取消检查等逻辑 |
| `config.py` | **配置加载**。从 TOML 清单文件读取 `[defaults]` 和 `[[jobs]]`，深度合并后构建 `JobConfig` 数据对象 |
| `models.py` | **数据模型**。定义 `Segment`（字幕段）、`SubtitleStream`（字幕流信息）、`JobConfig`（任务配置）、`JobPaths`（路径集合）、`TranscriptionResult`（转写结果） |
| `subtitles.py` | **字幕处理**。SRT 解析/写入、JSON 解析/写入、长句拆分、阅读节奏优化、时间轴分配 |
| `transcribers.py` | **语音转写**。支持 `whisperx_cli`（本地 WhisperX 命令行）和 `openai_transcribe_diarize`（OpenAI 带说话人识别的转写 API） |
| `translators.py` | **字幕翻译**。调用 OpenAI Chat API，支持 `whole_file`（整文件一次翻译）和 `chunked`（分块翻译 + 断点续传）两种模式 |
| `dubbing.py` | **配音生成**。支持 OpenAI TTS 和 GPT-SoVITS 两种 TTS 引擎；处理段合并、速度调整、双声道问答检测、音频混流 |
| `renderer.py` | **视频渲染**。用 FFmpeg 滤镜实现黑条遮盖/模糊遮盖，并叠加 ASS 风格的英文字幕 |
| `ffmpeg_tools.py` | **FFmpeg 封装**。媒体探测、音频提取、字幕流提取、音视频混流、软字幕封装等 FFmpeg 操作的 Python 封装 |
| `audio_separation.py` | **音频分离**。调用本地 UVR5 PowerShell 脚本进行人声/背景音乐分离 |
| `content_detection.py` | **内容检测**。自动识别纯音乐视频，跳过不需要翻译的视频 |
| `manifest_tools.py` | **清单生成**。扫描目录发现视频文件，生成 TOML 格式的批处理清单 |
| `webapp.py` | **Web 服务**。基于 `http.server` 的多线程 HTTP 服务器，提供 Web UI 静态资源和 REST API |
| `gui.py` | **Tkinter 桌面 GUI**。备用的桌面界面，功能比 Web UI 少 |
| `local_env.py` | **本地环境变量**。读写项目目录下的 `.env.local` 文件，管理 API Key 等敏感配置 |

### 3.3 数据流全链路

以一个中文抖音视频为例，完整的数据流如下：

```
输入: 抖音2026427-337716.mp4
          │
          ▼
  ┌─ Stage 1: source ──────────────────────────────────┐
  │ 1. ffprobe 探测视频流信息                              │
  │ 2. 检查有无内嵌文本字幕流                               │
  │    ├─ 有 → ffmpeg 提取为 SRT → 解析为 Segment 列表     │
  │    └─ 无 → ffmpeg 提取音频 → OpenAI/WhisperX 转写      │
  │ 3. 保存: source.srt + source.json                    │
  └─────────────────────────────────────────────────────┘
          │
          ▼
  ┌─ Stage 2: translation ─────────────────────────────┐
  │ 1. 调用 OpenAI Chat API 翻译每条字幕                   │
  │ 2. 保存: en.srt + en.json                           │
  └─────────────────────────────────────────────────────┘
          │
          ▼
  ┌─ Stage 3: dubbing ─────────────────────────────────┐
  │ 1. 检测是否为问答式对话 → 分配不同声音                   │
  │ 2. 合并相邻短字幕段为一个配音段                           │
  │ 3. 调用 OpenAI TTS / GPT-SoVITS 生成每段语音          │
  │ 4. 计算播放速度（fit 模式下可加速以对齐时间轴）            │
  │ 5. FFmpeg 混流: 配音 + 原视频 → dubbed.wav + dubbed.mp4│
  └─────────────────────────────────────────────────────┘
          │
          ▼
  ┌─ Stage 4: hardsub ─────────────────────────────────┐
  │ 1. 画面底部遮盖原中文字幕（黑条或模糊）                   │
  │ 2. 叠加英文字幕（ASS 样式）                             │
  │ 3. FFmpeg 渲染 → hardsub.mp4                        │
  └─────────────────────────────────────────────────────┘
          │
          ▼
  ┌─ Stage 5: softsub ─────────────────────────────────┐
  │ 1. 把 en.srt 作为软字幕轨道封装进视频容器                │
  │ 2. FFmpeg 混流 → softsub.mp4                        │
  └─────────────────────────────────────────────────────┘
          │
          ▼
  输出文件:
    ├── 2026427_337716.source.srt    ← 中文字幕
    ├── 2026427_337716.source.json   ← 中文字幕(含说话人信息)
    ├── 2026427_337716.en.srt        ← 英文字幕
    ├── 2026427_337716.en.json       ← 英文字幕(含说话人信息)
    ├── 2026427_337716.dubbed.wav    ← 英文配音音轨
    ├── 2026427_337716.dubbed.mp4    ← 英文配音视频
    ├── 2026427_337716.hardsub.mp4   ← 硬字幕视频（原中文字幕被遮盖）
    ├── 2026427_337716.softsub.mp4   ← 软字幕视频（字幕可切换开关）
    ├── metadata.json                ← 处理元数据
    └── _work/                       ← 工作临时文件（TTS 片段等）
```

---

## 四、环境搭建

### 4.1 前置要求

| 依赖 | 说明 | 必需？ |
|------|------|--------|
| **Windows** | 本项目面向 Windows，脚本均为 PowerShell | 必需 |
| **Python 3.11+** | 通过项目内 Conda 环境提供 | 必需 |
| **FFmpeg** | 视频处理核心工具，需在 PATH 中可用 | 必需 |
| **FFprobe** | FFmpeg 附带的媒体探测工具 | 必需 |
| **OpenAI API Key** | 用于语音转写、字幕翻译、TTS 配音 | 使用 OpenAI 时必需 |
| **WhisperX** | 本地语音转写（替代 OpenAI），需要 CUDA GPU | 可选 |
| **GPT-SoVITS** | 本地 TTS 引擎（替代 OpenAI TTS），需启动本地 API 服务 | 可选 |
| **Conda/MiniConda** | 项目环境管理，安装脚本会自动检测 | 推荐但不强制 |

### 4.2 检查本地依赖

在 PowerShell 中运行：

```powershell
F:\Codex_Project\Video_Subtitle_Pipeline\scripts\check_env.ps1
```

这个脚本会检查：
- `ffmpeg` 是否在 PATH 中
- `ffprobe` 是否在 PATH 中
- `whisperx` 是否在 PATH 中（可选）
- `OPENAI_API_KEY` 是否已配置

### 4.3 创建 Conda 环境

项目会在项目目录内部创建一个独立的 Conda 环境，所有东西都放在项目文件夹下，不会污染 C 盘：

```powershell
F:\Codex_Project\Video_Subtitle_Pipeline\scripts\setup_conda_env.ps1
```

这个脚本会：
1. 自动检测系统中的 Conda（支持 `E:\MiniConda` 等常见路径）
2. 在 `F:\Codex_Project\Video_Subtitle_Pipeline\.conda-env\` 创建 Python 3.11 环境
3. 安装 pip、setuptools、wheel
4. 以开发模式安装本项目（`pip install -e .`）

### 4.4 激活环境

在当前 PowerShell 会话中激活：

```powershell
. F:\Codex_Project\Video_Subtitle_Pipeline\scripts\enter_env.ps1
```

或者不激活环境直接运行命令：

```powershell
F:\Codex_Project\Video_Subtitle_Pipeline\scripts\run_in_env.ps1 python -m subtitle_pipeline --help
```

### 4.5 配置 API Key

**方式一：通过 Web UI**

打开浏览器控制台后，在界面上填写 API Key 并点击"保存到项目"。

**方式二：手动编辑**

创建或编辑 `F:\Codex_Project\Video_Subtitle_Pipeline\.env.local`，内容如下：

```
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxx
```

**方式三：环境变量**

在 PowerShell 中设置：

```powershell
$env:OPENAI_API_KEY = "sk-proj-xxxxxxxxxxxx"
```

> 推荐使用方式一或方式二，这样 API Key 保存在项目本地，CLI 命令也会自动加载。

---

## 五、使用方式

### 5.1 方式一：浏览器 Web UI（推荐）

**启动方式一：双击启动**

双击 `F:\Codex_Project\Video_Subtitle_Pipeline\launch_gui.cmd`

**启动方式二：命令行启动**

```powershell
F:\Codex_Project\Video_Subtitle_Pipeline\scripts\launch_gui.ps1
```

启动后，浏览器会自动打开 `http://127.0.0.1:8765`。

**Web UI 操作流程：**

1. **保存 API Key**：在页面上填入 OpenAI API Key，点击保存
2. **选择视频目录**：输入包含待处理视频的文件夹路径（支持本地路径、映射盘、UNC 路径、file:// URI）
3. **扫描视频**：点击扫描，查看发现的视频列表
4. **配置策略**：
   - 选择在哪个阶段停止（只提取/只翻译/配音/全流程）
   - 选择翻译模式（整文件/分块）
   - 选择遮盖方式（黑条/模糊/不遮盖）
   - 选择 TTS 声音和时间对齐方式
   - 选择音频混音模式
5. **生成 Manifest**：点击"生成 Manifest"，系统会生成 TOML 格式的批处理清单
6. **开始批处理**：点击"开始批处理"，观察实时日志和每个视频的步骤进度
7. **查看结果**：在输出目录中查看生成的文件

### 5.2 方式三：命令行 CLI

CLI 提供三个子命令：

**`run` — 运行批处理清单**

```powershell
# 先激活环境
. F:\Codex_Project\Video_Subtitle_Pipeline\scripts\enter_env.ps1

# 运行全部任务
python -m subtitle_pipeline run F:\Codex_Project\Video_Subtitle_Pipeline\jobs.example.toml

# 只运行指定 ID 的任务
python -m subtitle_pipeline run F:\Codex_Project\Video_Subtitle_Pipeline\jobs.example.toml --job demo_video
```

**`scan` — 扫描目录生成清单**

```powershell
python -m subtitle_pipeline scan F:\videos\douyin F:\videos\douyin\batch_jobs.toml
```

**`inspect` — 检查视频字幕流**

```powershell
python -m subtitle_pipeline inspect F:\videos\douyin\sample.mp4
```

输出示例：

```json
{
  "video": "F:\\videos\\douyin\\sample.mp4",
  "subtitle_streams": [
    {
      "index": 2,
      "codec_name": "mov_text",
      "codec_type": "subtitle",
      "language": "zh",
      "title": "Chinese",
      "text_based": true
    }
  ]
}
```

### 5.3 方式三：Tkinter 桌面 GUI

```powershell
F:\Codex_Project\Video_Subtitle_Pipeline\scripts\run_in_env.ps1 python -m subtitle_pipeline.gui
```

这是备用的桌面 GUI，功能比 Web UI 少，适合不需要浏览器的场景。

---

## 六、Pipeline 流水线详解

### 6.1 Stage 1：源字幕提取（source）

这个阶段的目标是：从视频中获取中文字幕，不管字幕是内嵌的还是需要从语音转写的。

**提取策略（`subtitle_mode`）：**

| 模式 | 行为 |
|------|------|
| `auto` | 先检查内嵌字幕，有就用；没有就回退到语音转写（**推荐**） |
| `extract` | 只提取内嵌字幕，如果没有就报错 |
| `transcribe` | 强制走语音转写，忽略内嵌字幕 |

**内嵌字幕提取流程：**

1. `ffprobe` 探测视频所有流
2. 筛选文本类字幕流（codec 为 `srt`、`ass`、`mov_text` 等）
3. 优先匹配源语言（如 `zh`）的字幕流
4. `ffmpeg` 把字幕流转为 SRT 格式
5. 解析 SRT 为 `Segment` 列表

**语音转写流程：**

| 转写引擎 | 说明 | 需要 |
|----------|------|------|
| `openai_transcribe_diarize` | 调用 OpenAI `/v1/audio/transcriptions` API，使用 `gpt-4o-transcribe-diarize` 模型，返回带说话人标签的转写结果 | OpenAI API Key |
| `whisperx_cli` | 调用本地 WhisperX 命令行工具，需要 CUDA GPU | WhisperX + CUDA |

**字幕精炼（`refine_segments_for_subtitles`）：**

不管字幕来自内嵌提取还是语音转写，都会经过精炼处理：

1. 文本规范化：合并空白字符、去除全角空格
2. 长句拆分：根据标点符号（句号、问号、逗号等）将过长的字幕段拆成多段
3. 阅读节奏优化：根据语言类型（中文紧凑 vs 英文宽松）调整每段字符数上限
4. 时间轴分配：按文本权重（中文算双倍宽度）给拆分后的段落分配时间
5. 短段合并：将时长过短（< 0.8 秒）的段落与相邻段落合并

### 6.2 Stage 2：字幕翻译（translation）

**翻译引擎：** 目前仅支持 `openai_chat`（OpenAI Chat Completions API）。

**翻译模式（`translate_mode`）：**

| 模式 | 说明 | 适用场景 |
|------|------|----------|
| `whole_file` | 把整个字幕文件一次性发送给 API 翻译 | 短视频（**推荐默认**） |
| `chunked` | 按 `translate_batch_size` 分批发送 | 长视频或 API 限制 |

**翻译 Prompt 设计：**

系统提示词要求翻译模型：
- 把字幕翻译成自然流畅的目标语言
- 每行翻译要在原始时间窗口内能说得完
- 优先简短自然的口语表达，而非字面直译
- 如果原文信息密度高，要大胆压缩同时保留核心含义
- 不添加、不合并、不拆分、不解释

**自动回退机制：**

当 `translate_fallback_to_chunked = true`（默认）时：
1. 先尝试 `whole_file` 一次性翻译
2. 如果翻译失败（如内容太长），自动切换为 `chunked` 分块翻译
3. 认证错误等硬性错误不会触发回退

**断点续传（`translate_resume_chunked`）：**

分块翻译时，每个已完成的块会保存为检查点文件（`_work/translation_chunks/`），重跑时跳过已完成的块，只翻译未完成的部分。

### 6.3 Stage 3：英文配音（dubbing）

**TTS 引擎：**

| 引擎 | 说明 | 需要的配置 |
|------|------|------------|
| `openai_speech` | 调用 OpenAI `/v1/audio/speech` API，使用 `gpt-4o-mini-tts` 模型 | OpenAI API Key |
| `gptsovits_local_api` | 调用本地 GPT-SoVITS API 服务（`http://127.0.0.1:9880/tts`） | GPT-SoVITS 服务 + 参考音频 |

**配音段合并：**

相邻的短字幕段会自动合并为一个配音段，合并条件：
- 间距 ≤ `tts_merge_gap`（默认 0.18 秒）
- 合并后时长 ≤ `tts_max_chunk_duration`（默认 8 秒）
- 合并后字符数 ≤ `tts_max_chunk_chars`（默认 180）
- 同一说话人、同一声音角色
- 合并后的文本在时间窗口内可以说完

**速度调整（`tts_timing_mode`）：**

| 模式 | 说明 |
|------|------|
| `fit` | 如果 TTS 生成的语音比时间窗口长，自动加速播放以对齐时间轴（最大加速到 `tts_max_speed`，默认 1.35x） |
| `insert` | 保持 TTS 生成的自然语速，在时间轴上直接插入，允许间隙或轻微重叠 |

**音频混流（`audio_mix_mode`）：**

| 模式 | 说明 |
|------|------|
| `duck_original` | 保留原视频音轨但降低音量（`original_audio_volume`，默认 0.12），在底下垫底，配音在上层 |
| `tts_only` | 只输出英文配音，完全移除原音 |
| `tts_with_separated_bgm` | 使用分离出的背景音乐（UVR5 分离的 BGM）作为底层，配音在上层 |

**问答双声道（`qa_dual_voice_mode`）：**

当设为 `auto`（默认）时，系统会自动检测问答式对话模式：
1. 分析每个说话人的段落数量、总时长、总文本量
2. 找到占主导地位的说话人 → 标记为"回答者"
3. 找到段短、有问号特征的说话人 → 标记为"提问者"
4. 为提问者和回答者分配不同的 TTS 声音和风格

提问者默认声音：`shimmer` + `soothing_female`
回答者默认声音：`cedar` + `cinematic_baritone`

**GPT-SoVITS 参考音频处理：**

GPT-SoVITS 需要参考音频来克隆声音。系统会自动处理：
1. 如果参考音频太长（> 10 秒），自动截取前 8 秒
2. 如果参考音频太短（< 3 秒），自动用静音填充到 3.2 秒
3. 参考音频会被转换为 16kHz 单声道 WAV 格式

### 6.4 Stage 4：硬字幕视频输出（hardsub）

硬字幕是把英文字幕"烧录"到视频画面上的过程，输出后字幕不可关闭。

**遮盖模式（`mask_mode`）：**

| 模式 | 说明 |
|------|------|
| `black_bar` | 在画面底部画一条不透明的黑色矩形，遮住原中文字幕 |
| `blur_band` | 对画面底部区域做高斯模糊，让原字幕变得不可读 |
| `none` | 不做任何遮盖（如果原视频没有中文字幕，可以选择这个） |

遮盖区域高度由 `mask_bottom_ratio` 控制，默认 0.18（画面底部 18%）。

**英文字幕叠加：**

通过 FFmpeg 的 `subtitles` 滤镜将 SRT 字幕以 ASS 样式叠加到画面上。样式参数：
- 字体：`subtitle_font_name`（默认 Arial）
- 字号：`subtitle_font_size`（默认 14，实际最大值被限制为 14）
- 白色主色 + 深灰描边 + 黑色背景
- 底部对齐，左右各留 28px 边距

**视频编码：**

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `video_codec` | `libx264` | H.264 编码 |
| `video_crf` | `18` | 质量参数（越小质量越高，18 是高质量） |
| `video_preset` | `medium` | 编码速度/压缩率平衡 |
| `output_container` | `mp4` | 输出容器格式 |

### 6.5 Stage 5：软字幕视频输出（softsub）

软字幕是把英文字幕作为独立轨道封装进视频容器，播放器可以切换开关。

| 参数 | 说明 |
|------|------|
| `soft_subtitle_container` | 输出容器格式：`mp4` 使用 `mov_text` 编码，`mkv` 使用 `srt` 编码 |

软字幕视频默认保留原音轨。

### 6.6 音乐视频自动跳过

开启 `auto_skip_music_only = true` 后，pipeline 会在提取源字幕之前自动检测：

1. 如果视频有内嵌文本字幕 → 不跳过
2. 如果视频没有音频流 → 直接跳过
3. 提取一段音频样本（默认 20 秒，从视频约 18% 偏移位置开始）
4. 用转写引擎转写样本
5. 如果转写结果为空 → 跳过（无语音）
6. 如果有转写文本 → 调用 OpenAI Chat API 分类：
   - `narration_or_dialogue` → 不跳过
   - `song_or_music_only` → 跳过
   - `uncertain` → 不跳过（保守处理）

被跳过的视频会被复制到 `music_skip_copy_root` 下的指定子文件夹（默认 `无需处理`）。

### 6.7 音频分离（UVR5）

开启条件：`enable_audio_separation = true` 且 `render_dubbed_video = true`，同时至少开启以下之一：
- `keep_separated_bgm_for_mix = true`（用分离的 BGM 作为混音底层）
- `use_separated_vocal_as_reference = true`（用分离的人声作为 GPT-SoVITS 的参考音频）

工作流程：
1. 调用 `F:\AI_Workspace\extract_reference_voice.ps1` 脚本
2. 使用 UVR5 模型（默认 `HP5_only_main_vocal`）分离人声和 BGM
3. 可选二次清理（默认 `VR-DeEchoAggressive` 去回声）
4. 输出分离后的人声和 BGM 文件，以及运行摘要 JSON

### 6.8 增量复用机制

当 `overwrite = false`（默认）时，pipeline 会智能复用已有产物：

1. **源字幕**：如果 `source.json` 或 `source.srt` 已存在，直接加载，跳过提取/转写
2. **翻译**：如果 `target.json` 或 `target.srt` 已存在，直接加载，跳过翻译 API 调用
3. **TTS 片段**：每个 TTS 请求会保存 `.request.json` 缓存文件，如果请求参数没变就跳过重新生成
4. **配音视频**：对比 `metadata.json` 中的配音配置，如果配置相同且文件都存在，就跳过重新生成
5. **硬字幕/软字幕视频**：如果输出文件比输入文件新，就跳过重新渲染

---

## 七、配置参数完全参考

### 7.1 TOML 清单文件结构

```toml
[defaults]
# 全局默认参数，所有 job 共享
output_root = "output"
subtitle_mode = "auto"
tts_voice = "cedar"
# ... 其他参数

[defaults.whisperx]
# WhisperX 相关参数
bin = "whisperx"
model = "large-v3"

[defaults.openai]
# OpenAI API 相关参数
api_key_env = "OPENAI_API_KEY"
model = "gpt-4o-mini"

[[jobs]]
# 第一个任务
id = "video_001"
input_path = "F:/videos/video1.mp4"

[[jobs]]
# 第二个任务（可覆盖 defaults 中的参数）
id = "video_002"
input_path = "F:/videos/video2.mp4"
mask_mode = "blur_band"
tts_voice = "shimmer"
```

参数合并规则：
- `[defaults]` 定义全局默认值
- `[[jobs]]` 中定义的参数会覆盖 `defaults`
- 嵌套表（如 `[defaults.whisperx]`）会进行深度合并

### 7.2 参数总表

#### 基础配置

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `id` | string | — | 任务唯一标识（必填） |
| `input_path` | string | — | 输入视频路径（必填） |
| `output_root` | string | `"output"` | 输出根目录 |
| `final_output_dir` | string | `None` | 最终输出目录（如不指定则输出到 `output_root/id/`） |
| `ffmpeg_bin` | string | `"ffmpeg"` | ffmpeg 可执行文件路径 |
| `ffprobe_bin` | string | `"ffprobe"` | ffprobe 可执行文件路径 |
| `overwrite` | bool | `false` | 是否覆盖已有产物 |

#### 字幕配置

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `subtitle_mode` | string | `"auto"` | 字幕提取模式：`auto` / `extract` / `transcribe` |
| `source_language` | string | `"zh"` | 源语言代码 |
| `target_language` | string | `"en"` | 目标语言代码 |
| `skip_translation` | bool | `false` | 是否跳过翻译（源语言=目标语言时有效） |
| `audio_sample_rate` | int | `16000` | 提取音频的采样率 |
| `audio_channels` | int | `1` | 提取音频的声道数 |

#### 转写配置

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `transcriber` | string | `"whisperx_cli"` | 转写引擎：`whisperx_cli` / `openai_transcribe_diarize` |
| `whisperx.bin` | string | `"whisperx"` | WhisperX 可执行文件路径 |
| `whisperx.model` | string | `"large-v3"` | WhisperX 模型名称 |
| `whisperx.device` | string | `"cuda"` | WhisperX 运行设备：`cuda` / `cpu` |
| `whisperx.compute_type` | string | `"float16"` | WhisperX 计算精度 |
| `whisperx.extra_args` | list | `[]` | WhisperX 额外命令行参数 |

#### 翻译配置

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `translator` | string | `"openai_chat"` | 翻译引擎（目前仅支持 `openai_chat`） |
| `translate_mode` | string | `"whole_file"` | 翻译模式：`whole_file` / `chunked` |
| `translate_batch_size` | int | `40` | 分块翻译时每块的段落数 |
| `translate_fallback_to_chunked` | bool | `true` | 整文件翻译失败时是否自动回退到分块 |
| `translate_resume_chunked` | bool | `true` | 分块翻译是否启用断点续传 |

#### 流程控制

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `stop_after_stage` | string | `"complete"` | 在哪个阶段后停止：`source` / `translation` / `dubbing` / `complete` |
| `render_dubbed_video` | bool | `false` | 是否生成英文配音视频 |
| `render_hard_subtitle_video` | bool | `false` | 是否生成硬字幕视频 |
| `render_soft_subtitle_video` | bool | `false` | 是否生成软字幕视频 |

#### 遮盖与字幕样式

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `mask_mode` | string | `"none"` | 遮盖模式：`none` / `black_bar` / `blur_band` |
| `mask_bottom_ratio` | float | `0.18` | 遮盖区域占画面高度的比例 |
| `mask_opacity` | float | `1.0` | 黑条透明度（1.0 = 完全不透明） |
| `overlay_subtitles` | bool | `true` | 是否在硬字幕视频上叠加英文字幕 |
| `subtitle_font_name` | string | `"Arial"` | 字幕字体 |
| `subtitle_font_size` | int | `14` | 字幕字号（实际最大值限制为 14） |
| `subtitle_margin_v` | int | `40` | 字幕垂直边距（像素，最小 40） |
| `subtitle_alignment` | int | `2` | 字幕对齐方式（2 = 底部居中） |

#### 视频编码

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `video_codec` | string | `"libx264"` | 视频编码器 |
| `video_crf` | int | `18` | 视频质量参数 |
| `video_preset` | string | `"medium"` | 编码速度预设 |
| `output_container` | string | `"mp4"` | 输出容器格式 |
| `soft_subtitle_container` | string | `"mp4"` | 软字幕容器格式（`mp4` 或 `mkv`） |

#### 音频配置

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `audio_mix_mode` | string | `"keep_original"` | 音频混音模式 |
| `original_audio_volume` | float | `0.12` | 原始音频音量（0.0 = 静音） |
| `dubbed_audio_codec` | string | `"aac"` | 配音音频编码 |
| `audio_output_sample_rate` | int | `48000` | 输出音频采样率 |

#### TTS 配置（OpenAI）

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `tts_provider` | string | `"openai_speech"` | TTS 引擎：`openai_speech` / `gptsovits_local_api` |
| `tts_model` | string | `"gpt-4o-mini-tts"` | OpenAI TTS 模型 |
| `tts_voice` | string | `"cedar"` | TTS 声音名称 |
| `tts_voice_profile` | string | `"cinematic_baritone"` | 声音风格描述 |
| `tts_instructions` | string | `""` | 额外的 TTS 指令 |
| `tts_response_format` | string | `"wav"` | TTS 输出格式 |
| `tts_gain` | float | `2.5` | 配音音量增益 |
| `tts_timing_mode` | string | `"fit"` | 时间对齐模式：`fit` / `insert` |
| `tts_max_speed` | float | `1.35` | fit 模式下最大加速倍率 |
| `tts_merge_gap` | float | `0.18` | 相邻字幕段合并的最大间距（秒） |
| `tts_max_chunk_duration` | float | `8.0` | 合并后配音段的最大时长（秒） |
| `tts_max_chunk_chars` | int | `180` | 合并后配音段的最大字符数 |

#### TTS 配置（GPT-SoVITS）

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `gptsovits_api_url` | string | `"http://127.0.0.1:9880/tts"` | GPT-SoVITS API 地址 |
| `gptsovits_ref_audio_path` | string | `""` | 参考音频路径 |
| `gptsovits_prompt_text` | string | `""` | 参考音频对应的文本 |
| `gptsovits_prompt_lang` | string | `"zh"` | 参考音频语言 |
| `gptsovits_text_lang` | string | `""` | 合成文本语言（空则跟随 `target_language`） |
| `gptsovits_top_k` | int | `15` | 采样 top_k |
| `gptsovits_top_p` | float | `1.0` | 采样 top_p |
| `gptsovits_temperature` | float | `1.0` | 采样温度 |
| `gptsovits_text_split_method` | string | `"cut5"` | 文本切分方法 |
| `gptsovits_batch_size` | int | `1` | 批量大小 |
| `gptsovits_speed_factor` | float | `1.0` | 语速因子 |
| `gptsovits_fragment_interval` | float | `0.3` | 片段间隔 |
| `gptsovits_media_type` | string | `"wav"` | 输出媒体类型 |

#### 问答双声道

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `qa_dual_voice_mode` | string | `"auto"` | 问答双声道模式：`auto` / `off` |
| `qa_question_tts_voice` | string | `"shimmer"` | 提问者 TTS 声音 |
| `qa_question_tts_voice_profile` | string | `"soothing_female"` | 提问者声音风格 |
| `qa_answer_tts_voice` | string | `"cedar"` | 回答者 TTS 声音 |
| `qa_answer_tts_voice_profile` | string | `"cinematic_baritone"` | 回答者声音风格 |
| `qa_question_ref_audio_path` | string | `""` | 提问者参考音频（GPT-SoVITS） |
| `qa_question_prompt_text` | string | `""` | 提问者参考文本 |
| `qa_answer_ref_audio_path` | string | `""` | 回答者参考音频（GPT-SoVITS） |
| `qa_answer_prompt_text` | string | `""` | 回答者参考文本 |
| `qa_overlap_strategy` | string | `"trim"` | 重叠处理策略：`trim` / `shift` / `none` |

#### 音频分离

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `enable_audio_separation` | bool | `false` | 是否启用音频分离 |
| `keep_separated_bgm_for_mix` | bool | `false` | 是否用分离的 BGM 作为混音底层 |
| `use_separated_vocal_as_reference` | bool | `false` | 是否用分离的人声作为 GPT-SoVITS 参考音频 |
| `separated_bgm_volume` | float | `0.3` | 分离的 BGM 音量 |
| `uvr_workspace_root` | string | `"F:\\AI_Workspace"` | UVR5 工作空间路径 |
| `uvr_primary_model` | string | `"HP5_only_main_vocal"` | UVR5 主分离模型 |
| `uvr_cleanup_model` | string | `"VR-DeEchoAggressive"` | UVR5 清理模型（去回声） |
| `uvr_skip_cleanup` | bool | `false` | 是否跳过清理步骤 |
| `uvr_output_format` | string | `"wav"` | 分离输出格式 |

#### 音乐视频检测

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `auto_skip_music_only` | bool | `false` | 是否自动跳过纯音乐视频 |
| `music_probe_seconds` | int | `20` | 音频探测采样时长（秒） |
| `music_probe_offset_ratio` | float | `0.18` | 探测起始位置偏移比例 |
| `music_skip_copy_root` | string | `""` | 被跳过视频的复制目标目录 |
| `music_skip_relative_to` | string | `""` | 计算相对路径的基准目录 |
| `music_skip_subfolder_name` | string | `"无需处理"` | 被跳过视频存放的子文件夹名 |

#### OpenAI API 配置

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `openai.api_key_env` | string | `"OPENAI_API_KEY"` | API Key 环境变量名 |
| `openai.base_url` | string | `"https://api.openai.com/v1"` | API 基础 URL |
| `openai.model` | string | `"gpt-4o-mini"` | 翻译/分类使用的 Chat 模型 |
| `openai.transcription_model` | string | `"gpt-4o-transcribe-diarize"` | 转写使用的模型 |

### 7.3 语音风格（voice_profile）说明

`voice_profile` 会被转化为 TTS 的 `instructions` 参数，影响语音合成效果：

| 风格名称 | 效果描述 |
|----------|----------|
| `cinematic_baritone` | 低沉电影感男声，稳重大气，紧凑节奏，适合解说类短视频 |
| `warm_narrator` | 温暖亲切的旁白声，适合产品介绍和情感类内容 |
| `neutral_explainer` | 清晰中性讲解声，适合教程和知识类内容 |
| `soothing_female` | 柔和治愈女声，适合情感和生活方式类内容 |

### 7.4 OpenAI 声音选项

| 声音 | 风格描述 |
|------|----------|
| `cedar` | 低沉电影感男声（推荐高质量） |
| `onyx` | 厚重稳感男声 |
| `marin` | 清晰中性讲述（推荐高质量） |
| `alloy` | 通用平衡声线 |
| `echo` | 冷静理性男声 |
| `fable` | 更有故事感的讲述 |
| `nova` | 明亮轻快女声 |
| `shimmer` | 治愈柔和女声 |

---

## 八、输出文件说明

每个 job 完成后，在输出目录 `output_root/job_id/` 下会生成以下文件：

```
output_root/
  └── job_id/
      ├── job_id.source.srt        ← 中文源字幕（SRT 格式）
      ├── job_id.source.json       ← 中文源字幕（JSON 格式，含说话人信息）
      ├── job_id.en.srt            ← 英文翻译字幕（SRT 格式）
      ├── job_id.en.json           ← 英文翻译字幕（JSON 格式）
      ├── job_id.dubbed.wav        ← 英文配音音轨
      ├── job_id.dubbed.mp4        ← 英文配音视频（配音替换原音）
      ├── job_id.hardsub.mp4       ← 硬字幕视频（英文字幕烧录在画面上）
      ├── job_id.softsub.mp4       ← 软字幕视频（英文字幕作为可切换轨道）
      ├── metadata.json            ← 处理元数据（详细记录每个步骤的配置和产物路径）
      └── _work/                   ← 工作临时文件
          ├── job_id.audio.wav     ← 提取的原始音频
          ├── tts/                 ← 每段 TTS 生成的音频文件
          │   ├── 0001.wav
          │   ├── 0001.wav.request.json
          │   ├── 0002.wav
          │   └── ...
          ├── translation_chunks/  ← 分块翻译的检查点文件
          ├── music_probe/         ← 音乐检测的转写临时文件
          ├── uvr5/                ← 音频分离产物
          │   └── video_name/
          │       ├── 10_primary_vocal.wav
          │       ├── 10_primary_other.wav
          │       ├── reference_candidate.wav
          │       └── run_summary.json
          ├── gptsovits_refs/      ← GPT-SoVITS 参考音频缓存
          └── auto_role_refs/      ← 按角色裁剪的参考音频
```

**metadata.json 示例结构：**

```json
{
  "job_id": "video_001",
  "input_path": "F:/videos/video1.mp4",
  "source_language": "zh",
  "target_language": "en",
  "source_method": "openai_transcribe_diarize",
  "stop_after_stage": "complete",
  "translate_mode": "whole_file",
  "effective_audio_mix_mode": "duck_original",
  "artifacts": {
    "source_srt": "output/video_001/video_001.source.srt",
    "target_srt": "output/video_001/video_001.en.srt",
    "dubbed_audio": "output/video_001/video_001.dubbed.wav",
    "dubbed_video": "output/video_001/video_001.dubbed.mp4",
    "hard_subtitle_video": "output/video_001/video_001.hardsub.mp4",
    "soft_subtitle_video": "output/video_001/video_001.softsub.mp4"
  },
  "dubbing_chunks": [...]
}
```

---

## 九、Web UI API 参考

Web UI 基于 `http.server.ThreadingHTTPServer`，监听 `http://127.0.0.1:8765`。

### GET 接口

| 路径 | 说明 |
|------|------|
| `GET /` | 返回 Web UI 主页（index.html） |
| `GET /styles.css` | 返回样式表 |
| `GET /app.js` | 返回前端脚本 |
| `GET /api/status` | 返回当前运行状态（是否在跑、任务列表、环境信息、日志） |
| `GET /api/voice_samples` | 列出 OpenAI 预置声音的预览文件信息 |
| `GET /api/local_voices` | 列出本地 GPT-SoVITS 参考音频库 |
| `GET /api/media?path=xxx` | 流式返回指定媒体文件（支持 Range 请求，可用于视频预览） |

### POST 接口

| 路径 | 请求体 | 说明 |
|------|--------|------|
| `POST /api/save_api_key` | `{"api_key": "sk-..."}` | 保存 OpenAI API Key 到 `.env.local` |
| `POST /api/upload_video` | 原始二进制（`X-Filename` 头指定文件名） | 上传单个视频到 `web_uploads/` |
| `POST /api/list_videos` | `{"input_dir": "F:/videos", "recursive_scan": false}` | 扫描目录并列出视频详情 |
| `POST /api/inspect_video` | `{"video_path": "F:/videos/a.mp4"}` | 检查单个视频的流信息 |
| `POST /api/generate_manifest` | `{"input_dir": "...", "video_jobs": [...], "overrides": {...}}` | 生成批处理 TOML 清单 |
| `POST /api/generate_single_manifest` | `{"video_path": "...", "overrides": {...}}` | 为单个视频生成清单 |
| `POST /api/run_manifest` | `{"manifest_path": "..."}` | 开始运行批处理（异步，后台线程执行） |
| `POST /api/stop_run` | 无 | 请求停止当前正在运行的批处理 |
| `POST /api/rerun_failed` | 无 | 重新运行上次批处理中失败的任务 |
| `POST /api/generate_voice_samples` | `{"voices": ["cedar", "shimmer"], "regenerate": false}` | 生成 OpenAI 声音预览文件 |
| `POST /api/save_local_voice_profile` | `{"path": "...", "name": "...", "prompt_text": "...", "prompt_lang": "zh"}` | 保存本地参考音频的元数据 |

---

## 十、常见问题与排错

### Q1: 运行时提示 "Input video does not exist"

**原因**：TOML 清单中的 `input_path` 指向了不存在的视频文件。

**解决**：检查视频路径是否正确，确保路径中的斜杠方向（推荐用正斜杠 `/`）。

### Q2: 翻译时报 "Translation API error"

**可能原因**：
- API Key 无效或过期 → 检查 `.env.local` 中的 Key
- 网络不通 → 检查是否能访问 `api.openai.com`
- 请求内容太长 → 自动回退到分块模式，或手动设 `translate_mode = "chunked"`

### Q3: 配音语音和字幕时间对不上

**原因**：TTS 生成的语音长度超出原始时间窗口。

**解决方案**：
- 使用 `tts_timing_mode = "fit"`（默认），自动加速播放以对齐
- 适当提高 `tts_max_speed`（如 `1.5`），允许更大加速
- 翻译时使用更简短的英文表达

### Q4: 原视频中文字幕没被完全遮住

**原因**：当前遮盖逻辑假设字幕固定在画面底部。

**解决方案**：
- 调整 `mask_bottom_ratio` 增大遮盖区域
- 尝试 `mask_mode = "blur_band"` 模糊遮盖

### Q5: 音频文件太大，OpenAI 转写失败

**原因**：OpenAI 语音转写 API 单个文件限制 25MB。

**解决方案**：
- 当前版本对长视频需要手动分割
- 后续版本计划自动分段上传

### Q6: GPT-SoVITS 参考音频报错

**常见问题**：
- 没有填写 `gptsovits_ref_audio_path` → 必须提供参考音频
- 参考音频太短 → 系统会自动填充，但效果可能不佳
- GPT-SoVITS API 没有启动 → 确认 `http://127.0.0.1:9880/tts` 可访问

### Q7: conda 环境创建失败

**解决方案**：
- 确认系统已安装 Conda/MiniConda
- 脚本会自动检测 `E:\MiniConda` 等常见路径
- 如果 Conda 不在 PATH 中，手动把 `conda.exe` 所在目录加入 PATH

### Q8: launch_gui.cmd 闪退

**解决方案**：
- 新版已修复，窗口会保持打开以显示错误信息
- 在 PowerShell 中直接运行 `launch_gui.ps1` 可以看到详细报错

### Q9: 重复运行同一任务时没有重新翻译

**原因**：`overwrite = false` 时，pipeline 会复用已有的翻译产物。

**解决方案**：
- 设 `overwrite = true` 强制重新处理
- 或手动删除对应的 `.en.srt` / `.en.json` 文件

---

## 十一、目录结构速查

```
Video_Subtitle_Pipeline/
├── .env.local                  ← API Key 等本地敏感配置
├── .conda-env/                 ← 项目 Conda 环境（Python 3.11）
├── .conda-pkgs/                ← Conda 包缓存
├── .cache/                     ← 其他缓存
├── .tmp/                       ← 临时文件
├── environment.yml             ← Conda 环境定义
├── pyproject.toml              ← Python 包配置
├── jobs.example.toml           ← 示例批处理清单
├── launch_gui.cmd              ← 双击启动 Web UI
├── local_voice_library.json    ← 本地参考音频库元数据
│
├── scripts/                    ← PowerShell 辅助脚本
│   ├── check_env.ps1           ← 检查环境依赖
│   ├── setup_conda_env.ps1     ← 创建 Conda 环境
│   ├── enter_env.ps1           ← 激活环境
│   ├── run_in_env.ps1          ← 在环境中运行命令
│   ├── launch_gui.ps1          ← 启动 Web UI
│   └── project_env.ps1         ← 环境路径工具函数
│
├── src/subtitle_pipeline/      ← 核心 Python 包
│   ├── __init__.py             ← 包初始化
│   ├── __main__.py             ← python -m 入口
│   ├── cli.py                  ← 命令行接口
│   ├── config.py               ← 配置加载与合并
│   ├── models.py               ← 数据模型定义
│   ├── pipeline.py             ← Pipeline 调度引擎
│   ├── subtitles.py            ← 字幕解析与处理
│   ├── transcribers.py         ← 语音转写
│   ├── translators.py          ← 字幕翻译
│   ├── dubbing.py              ← 配音生成
│   ├── renderer.py             ← 视频渲染
│   ├── ffmpeg_tools.py         ← FFmpeg 封装
│   ├── audio_separation.py     ← 音频分离
│   ├── content_detection.py    ← 内容检测
│   ├── manifest_tools.py       ← 清单生成
│   ├── local_env.py            ← 本地环境变量
│   ├── gui.py                  ← Tkinter 桌面 GUI
│   ├── webapp.py               ← Web 服务与 API
│   └── webui/                  ← Web 前端静态文件
│       ├── index.html
│       ├── app.js
│       └── styles.css
│
├── video_input/                ← 输入视频目录
├── video_output/               ← 输出产物目录
├── voice_samples/              ← OpenAI 声音预览缓存
├── web_uploads/                ← Web UI 上传的视频
└── single_jobs/                ← 单任务 TOML 配置
```
