# 数据模型API

<cite>
**本文档引用的文件**
- [models.py](file://src/subtitle_pipeline/models.py)
- [config.py](file://src/subtitle_pipeline/config.py)
- [subtitles.py](file://src/subtitle_pipeline/subtitles.py)
- [dubbing.py](file://src/subtitle_pipeline/dubbing.py)
- [jobs.example.toml](file://jobs.example.toml)
- [DOCUMENTATION.md](file://DOCUMENTATION.md)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心数据模型](#核心数据模型)
4. [架构概览](#架构概览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能考虑](#性能考虑)
8. [故障排除指南](#故障排除指南)
9. [结论](#结论)

## 简介

本文件为视频字幕管道项目的数据模型API参考文档。项目采用Python数据类作为核心数据结构，通过类型注解确保类型安全，并提供序列化和反序列化能力。本文档详细说明了所有数据类的字段定义、数据类型、验证规则和序列化格式，重点涵盖Segment、JobConfig、JobPaths等核心数据模型。

## 项目结构

该项目采用模块化设计，数据模型主要集中在models.py文件中，配置解析在config.py中实现，字幕处理逻辑在subtitles.py中，配音和TTS相关逻辑在dubbing.py中。

```mermaid
graph TB
subgraph "数据模型层"
M1[models.py<br/>数据类定义]
M2[subtitles.py<br/>字幕处理]
M3[dubbing.py<br/>配音处理]
end
subgraph "配置层"
C1[config.py<br/>配置解析]
C2[jobs.example.toml<br/>示例配置]
end
subgraph "应用层"
A1[pipeline.py<br/>主流程控制]
A2[webapp.py<br/>Web应用]
A3[gui.py<br/>图形界面]
end
C1 --> M1
C2 --> C1
M1 --> M2
M1 --> M3
M1 --> A1
```

**图表来源**
- [models.py:1-182](file://src/subtitle_pipeline/models.py#L1-L182)
- [config.py:1-183](file://src/subtitle_pipeline/config.py#L1-L183)

**章节来源**
- [models.py:1-182](file://src/subtitle_pipeline/models.py#L1-L182)
- [config.py:1-183](file://src/subtitle_pipeline/config.py#L1-L183)

## 核心数据模型

### Segment数据模型

Segment是字幕片段的核心数据结构，用于表示单个字幕条目。

**字段定义：**

| 字段名 | 类型 | 默认值 | 必填 | 描述 |
|--------|------|--------|------|------|
| index | int | - | 是 | 字幕序号，从1开始递增 |
| start | float | - | 是 | 开始时间（秒），必须≥0 |
| end | float | - | 是 | 结束时间（秒），必须≥start |
| text | str | - | 是 | 字幕文本内容 |
| speaker | str | None | 否 | 发言人标识符 |
| source | str | "unknown" | 否 | 数据来源标识 |

**验证规则：**
- 时间戳必须为非负数
- 结束时间必须大于等于开始时间
- 文本内容不能为空
- 字幕序号必须为正整数

**序列化格式：**
```json
{
  "index": 1,
  "start": 12.345,
  "end": 15.678,
  "text": "这是一个测试字幕",
  "speaker": "speaker_A",
  "source": "whisperx"
}
```

**章节来源**
- [models.py:19-30](file://src/subtitle_pipeline/models.py#L19-L30)
- [subtitles.py:33-70](file://src/subtitle_pipeline/subtitles.py#L33-L70)

### JobConfig数据模型

JobConfig是作业配置的核心数据结构，包含完整的处理参数。

**基础配置字段：**

| 字段名 | 类型 | 默认值 | 必填 | 描述 |
|--------|------|--------|------|------|
| id | str | - | 是 | 作业唯一标识符 |
| input_path | Path | - | 是 | 输入视频路径 |
| output_root | Path | - | 是 | 输出根目录路径 |

**媒体处理配置：**

| 字段名 | 类型 | 默认值 | 描述 |
|--------|------|--------|------|
| ffmpeg_bin | str | "ffmpeg" | FFmpeg可执行文件路径 |
| ffprobe_bin | str | "ffprobe" | FFprobe可执行文件路径 |
| subtitle_mode | str | "auto" | 字幕模式：auto/extract/embedded |
| transcriber | str | "whisperx_cli" | 转录器选择 |
| translator | str | "openai_chat" | 翻译器选择 |

**语言配置：**

| 字段名 | 类型 | 默认值 | 描述 |
|--------|------|--------|------|
| source_language | str | "zh" | 源语言代码 |
| target_language | str | "en" | 目标语言代码 |
| overwrite | bool | False | 是否覆盖现有文件 |
| skip_translation | bool | False | 跳过翻译步骤 |

**处理阶段控制：**

| 字段名 | 类型 | 默认值 | 描述 |
|--------|------|--------|------|
| stop_after_stage | str | "complete" | 停止处理的阶段 |
| translate_mode | str | "whole_file" | 翻译模式：whole_file/chunked |
| translate_fallback_to_chunked | bool | True | 翻译失败时回退到分块模式 |
| translate_resume_chunked | bool | True | 分块翻译时支持断点续传 |

**音频配置：**

| 字段名 | 类型 | 默认值 | 描述 |
|--------|------|--------|------|
| audio_sample_rate | int | 16000 | 音频采样率（Hz） |
| audio_channels | int | 1 | 音频通道数 |
| translate_batch_size | int | 40 | 翻译批处理大小 |

**WhisperX配置：**

| 字段名 | 类型 | 默认值 | 描述 |
|--------|------|--------|------|
| whisperx_bin | str | "whisperx" | WhisperX可执行文件路径 |
| whisper_model | str | "large-v3" | Whisper模型名称 |
| whisper_device | str | "cuda" | 设备类型 |
| whisper_compute_type | str | "float16" | 计算精度 |

**OpenAI配置：**

| 字段名 | 类型 | 默认值 | 描述 |
|--------|------|--------|------|
| openai_api_key_env | str | "OPENAI_API_KEY" | API密钥环境变量名 |
| openai_base_url | str | "https://api.openai.com/v1" | API基础URL |
| openai_model | str | "gpt-4o-mini" | GPT模型名称 |
| openai_transcription_model | str | "gpt-4o-transcribe-diarize" | 转录模型名称 |

**字幕渲染配置：**

| 字段名 | 类型 | 默认值 | 描述 |
|--------|------|--------|------|
| render_hard_subtitle_video | bool | False | 渲染硬字幕视频 |
| render_soft_subtitle_video | bool | False | 渲染软字幕视频 |
| render_dubbed_video | bool | False | 渲染配音视频 |
| overlay_subtitles | bool | True | 在硬字幕上叠加字幕 |

**遮罩与字幕样式：**

| 字段名 | 类型 | 默认值 | 描述 |
|--------|------|--------|------|
| mask_mode | str | "none" | 遮罩模式：none/black_bar/blur_band |
| mask_bottom_ratio | float | 0.18 | 遮罩底部比例 |
| mask_opacity | float | 1.0 | 遮罩透明度 |
| subtitle_font_name | str | "Arial" | 字体名称 |
| subtitle_font_size | int | 14 | 字体大小 |
| subtitle_margin_v | int | 40 | 垂直边距 |
| subtitle_alignment | int | 2 | 对齐方式 |

**视频编码配置：**

| 字段名 | 类型 | 默认值 | 描述 |
|--------|------|--------|------|
| video_codec | str | "libx264" | 视频编码器 |
| video_crf | int | 18 | 视频质量参数 |
| video_preset | str | "medium" | 编码速度预设 |
| output_container | str | "mp4" | 输出容器格式 |
| soft_subtitle_container | str | "mp4" | 软字幕容器格式 |

**音频混合配置：**

| 字段名 | 类型 | 默认值 | 描述 |
|--------|------|--------|------|
| audio_mix_mode | str | "keep_original" | 音频混合模式 |
| original_audio_volume | float | 0.12 | 原始音频音量 |
| dubbed_audio_codec | str | "aac" | 配音音频编码 |
| audio_output_sample_rate | int | 48000 | 输出音频采样率 |

**TTS配置：**

| 字段名 | 类型 | 默认值 | 描述 |
|--------|------|--------|------|
| tts_provider | str | "openai_speech" | TTS提供商 |
| tts_model | str | "gpt-4o-mini-tts" | TTS模型 |
| tts_voice | str | "cedar" | 语音标识 |
| tts_voice_profile | str | "cinematic_baritone" | 语音风格配置 |
| tts_instructions | str | "" | TTS指令 |
| tts_response_format | str | "wav" | 响应格式 |
| tts_gain | float | 2.5 | 音量增益 |
| tts_timing_mode | str | "fit" | 时间对齐模式 |
| tts_max_speed | float | 1.35 | 最大播放速度 |
| tts_merge_gap | float | 0.18 | 合并间隙 |
| tts_max_chunk_duration | float | 8.0 | 最大分块时长 |
| tts_max_chunk_chars | int | 180 | 最大分块字符数 |

**GPT-SoVITS配置：**

| 字段名 | 类型 | 默认值 | 描述 |
|--------|------|--------|------|
| gptsovits_api_url | str | "http://127.0.0.1:9880/tts" | API地址 |
| gptsovits_ref_audio_path | str | "" | 参考音频路径 |
| gptsovits_prompt_text | str | "" | 提示文本 |
| gptsovits_prompt_lang | str | "zh" | 提示语言 |
| gptsovits_text_lang | str | "" | 文本语言 |
| gptsovits_top_k | int | 15 | Top-K采样 |
| gptsovits_top_p | float | 1.0 | Top-P采样 |
| gptsovits_temperature | float | 1.0 | 采样温度 |
| gptsovits_text_split_method | str | "cut5" | 文本分割方法 |
| gptsovits_batch_size | int | 1 | 批处理大小 |
| gptsovits_speed_factor | float | 1.0 | 速度因子 |
| gptsovits_fragment_interval | float | 0.3 | 片段间隔 |
| gptsovits_media_type | str | "wav" | 媒体类型 |

**QA双声配置：**

| 字段名 | 类型 | 默认值 | 描述 |
|--------|------|--------|------|
| qa_dual_voice_mode | str | "auto" | QA双声模式 |
| qa_question_tts_voice | str | "shimmer" | 问题语音 |
| qa_question_tts_voice_profile | str | "soothing_female" | 问题语音风格 |
| qa_answer_tts_voice | str | "cedar" | 答案语音 |
| qa_answer_tts_voice_profile | str | "cinematic_baritone" | 答案语音风格 |
| qa_question_ref_audio_path | str | "" | 问题参考音频 |
| qa_question_prompt_text | str | "" | 问题提示文本 |
| qa_answer_ref_audio_path | str | "" | 答案参考音频 |
| qa_answer_prompt_text | str | "" | 答案提示文本 |
| qa_overlap_strategy | str | "trim" | 重叠策略 |

**音频分离配置：**

| 字段名 | 类型 | 默认值 | 描述 |
|--------|------|--------|------|
| enable_audio_separation | bool | False | 启用音频分离 |
| keep_separated_bgm_for_mix | bool | False | 保留分离的背景音乐 |
| use_separated_vocal_as_reference | bool | False | 使用分离的人声作为参考 |
| separated_bgm_volume | float | 0.3 | 分离背景音乐音量 |
| uvr_workspace_root | Path | None | UVR工作空间根目录 |
| uvr_primary_model | str | "HP5_only_main_vocal" | 主要分离模型 |
| uvr_cleanup_model | str | "VR-DeEchoAggressive" | 清理模型 |
| uvr_skip_cleanup | bool | False | 跳过清理步骤 |
| uvr_output_format | str | "wav" | 输出格式 |

**音乐跳过配置：**

| 字段名 | 类型 | 默认值 | 描述 |
|--------|------|--------|------|
| auto_skip_music_only | bool | False | 自动跳过纯音乐视频 |
| music_probe_seconds | int | 20 | 探测时长（秒） |
| music_probe_offset_ratio | float | 0.18 | 探测偏移比例 |
| music_skip_copy_root | Path | None | 跳过复制根目录 |
| music_skip_relative_to | Path | None | 相对路径 |
| music_skip_subfolder_name | str | "无需处理" | 跳过子文件夹名称 |

**序列化格式：**
```json
{
  "id": "demo_video",
  "input_path": "/absolute/path/to/video.mp4",
  "output_root": "/absolute/path/to/output",
  "source_language": "zh",
  "target_language": "en",
  "render_hard_subtitle_video": true,
  "tts_provider": "openai_speech",
  "whisperx": {
    "bin": "whisperx",
    "model": "large-v3",
    "device": "cuda",
    "compute_type": "float16"
  },
  "openai": {
    "api_key_env": "OPENAI_API_KEY",
    "base_url": "https://api.openai.com/v1",
    "model": "gpt-4o-mini",
    "transcription_model": "gpt-4o-transcribe-diarize"
  }
}
```

**章节来源**
- [models.py:45-154](file://src/subtitle_pipeline/models.py#L45-L154)
- [config.py:23-141](file://src/subtitle_pipeline/config.py#L23-L141)

### JobPaths数据模型

JobPaths定义了作业运行过程中产生的所有文件路径。

**字段定义：**

| 字段名 | 类型 | 描述 |
|--------|------|------|
| job_dir | Path | 作业根目录 |
| work_dir | Path | 工作目录 |
| tts_dir | Path | TTS输出目录 |
| extracted_audio | Path | 提取的音频文件 |
| source_srt | Path | 源字幕文件 |
| target_srt | Path | 目标字幕文件 |
| source_json | Path | 源字幕JSON文件 |
| target_json | Path | 目标字幕JSON文件 |
| metadata_json | Path | 元数据文件 |
| dubbed_audio | Path | 配音音频文件 |
| dubbed_video | Path | 配音视频文件 |
| hard_subtitle_video | Path | 硬字幕视频文件 |
| soft_subtitle_video | Path | 软字幕视频文件 |
| separation_root | Path | 音频分离根目录 |
| separated_reference_audio | Path | 分离参考音频 |
| separated_bgm_audio | Path | 分离背景音乐 |
| separation_summary_json | Path | 分离摘要文件 |

**章节来源**
- [models.py:156-175](file://src/subtitle_pipeline/models.py#L156-L175)

### SubtitleStream数据模型

SubtitleStream描述视频中的字幕流信息。

**字段定义：**

| 字段名 | 类型 | 描述 |
|--------|------|------|
| index | int | 字幕流索引 |
| codec_name | str | 编解码器名称 |
| codec_type | str | 编解码器类型 |
| language | str | 语言代码 |
| title | str | 标题 |
| text_based | bool | 是否基于文本 |

**章节来源**
- [models.py:32-42](file://src/subtitle_pipeline/models.py#L32-L42)

### TranscriptionResult数据模型

TranscriptionResult封装转录结果。

**字段定义：**

| 字段名 | 类型 | 描述 |
|--------|------|------|
| segments | List[Segment] | 字幕片段列表 |
| raw_path | Path | 原始输出路径 |
| provider | str | 提供商名称 |

**章节来源**
- [models.py:177-182](file://src/subtitle_pipeline/models.py#L177-L182)

## 架构概览

```mermaid
classDiagram
class Segment {
+int index
+float start
+float end
+str text
+str speaker
+str source
+to_dict() dict
}
class JobConfig {
+str id
+Path input_path
+Path output_root
+Path final_output_dir
+str ffmpeg_bin
+str ffprobe_bin
+str subtitle_mode
+str transcriber
+str translator
+str source_language
+str target_language
+bool overwrite
+bool skip_translation
+str stop_after_stage
+str translate_mode
+bool translate_fallback_to_chunked
+bool translate_resume_chunked
+int audio_sample_rate
+int audio_channels
+int translate_batch_size
+str whisperx_bin
+str whisper_model
+str whisper_device
+str whisper_compute_type
+str[] whisper_extra_args
+str openai_api_key_env
+str openai_base_url
+str openai_model
+str openai_transcription_model
+bool render_hard_subtitle_video
+bool render_soft_subtitle_video
+bool render_dubbed_video
+bool overlay_subtitles
+str mask_mode
+float mask_bottom_ratio
+float mask_opacity
+str subtitle_font_name
+int subtitle_font_size
+int subtitle_margin_v
+int subtitle_alignment
+str video_codec
+int video_crf
+str video_preset
+str output_container
+str soft_subtitle_container
+str audio_mix_mode
+float original_audio_volume
+str dubbed_audio_codec
+int audio_output_sample_rate
+str tts_provider
+str tts_model
+str tts_voice
+str tts_voice_profile
+str tts_instructions
+str tts_response_format
+float tts_gain
+str gptsovits_api_url
+str gptsovits_ref_audio_path
+str gptsovits_prompt_text
+str gptsovits_prompt_lang
+str gptsovits_text_lang
+int gptsovits_top_k
+float gptsovits_top_p
+float gptsovits_temperature
+str gptsovits_text_split_method
+int gptsovits_batch_size
+float gptsovits_speed_factor
+float gptsovits_fragment_interval
+str gptsovits_media_type
+str tts_timing_mode
+float tts_max_speed
+float tts_merge_gap
+float tts_max_chunk_duration
+int tts_max_chunk_chars
+str qa_dual_voice_mode
+str qa_question_tts_voice
+str qa_question_tts_voice_profile
+str qa_answer_tts_voice
+str qa_answer_tts_voice_profile
+str qa_question_ref_audio_path
+str qa_question_prompt_text
+str qa_answer_ref_audio_path
+str qa_answer_prompt_text
+str qa_overlap_strategy
+bool enable_audio_separation
+bool keep_separated_bgm_for_mix
+bool use_separated_vocal_as_reference
+float separated_bgm_volume
+Path uvr_workspace_root
+str uvr_primary_model
+str uvr_cleanup_model
+bool uvr_skip_cleanup
+str uvr_output_format
+bool auto_skip_music_only
+int music_probe_seconds
+float music_probe_offset_ratio
+Path music_skip_copy_root
+Path music_skip_relative_to
+str music_skip_subfolder_name
+job_dir Path
+work_dir Path
}
class JobPaths {
+Path job_dir
+Path work_dir
+Path tts_dir
+Path extracted_audio
+Path source_srt
+Path target_srt
+Path source_json
+Path target_json
+Path metadata_json
+Path dubbed_audio
+Path dubbed_video
+Path hard_subtitle_video
+Path soft_subtitle_video
+Path separation_root
+Path separated_reference_audio
+Path separated_bgm_audio
+Path separation_summary_json
}
class SubtitleStream {
+int index
+str codec_name
+str codec_type
+str language
+str title
+bool text_based
+to_dict() dict
}
class TranscriptionResult {
+Segment[] segments
+Path raw_path
+str provider
}
JobConfig --> JobPaths : "生成"
TranscriptionResult --> Segment : "包含"
SubtitleStream --> Segment : "用于解析"
```

**图表来源**
- [models.py:19-182](file://src/subtitle_pipeline/models.py#L19-L182)

## 详细组件分析

### Segment处理流程

```mermaid
flowchart TD
Start([开始处理]) --> ParseInput["解析输入字幕文件"]
ParseInput --> ValidateSegment["验证Segment字段"]
ValidateSegment --> ValidInput{"字段有效?"}
ValidInput --> |否| Error["抛出验证错误"]
ValidInput --> |是| ProcessText["处理文本内容"]
ProcessText --> NormalizeTime["标准化时间戳"]
NormalizeTime --> CreateSegment["创建Segment对象"]
CreateSegment --> AddToList["添加到列表"]
AddToList --> NextSegment{"还有下一个片段?"}
NextSegment --> |是| ParseInput
NextSegment --> |否| ReturnSegments["返回Segment列表"]
Error --> End([结束])
ReturnSegments --> End
```

**图表来源**
- [subtitles.py:33-70](file://src/subtitle_pipeline/subtitles.py#L33-L70)

### JobConfig构建流程

```mermaid
sequenceDiagram
participant Config as "配置文件"
participant Loader as "配置加载器"
participant Builder as "JobConfig构建器"
participant Output as "JobConfig实例"
Config->>Loader : 加载TOML配置
Loader->>Builder : 解析默认值
Loader->>Builder : 解析作业配置
Builder->>Builder : 合并默认值和作业配置
Builder->>Builder : 路径解析和验证
Builder->>Output : 创建JobConfig实例
Output-->>Loader : 返回配置对象
Loader-->>Config : 返回作业列表
```

**图表来源**
- [config.py:10-21](file://src/subtitle_pipeline/config.py#L10-L21)
- [config.py:23-141](file://src/subtitle_pipeline/config.py#L23-L141)

### 数据验证规则

项目实现了多层次的数据验证：

1. **类型验证**：通过Python类型注解确保字段类型正确
2. **范围验证**：对数值字段进行范围检查
3. **格式验证**：对字符串字段进行格式验证
4. **依赖验证**：验证字段间的依赖关系

**章节来源**
- [config.py:144-182](file://src/subtitle_pipeline/config.py#L144-L182)
- [dubbing.py:757-774](file://src/subtitle_pipeline/dubbing.py#L757-L774)

## 依赖关系分析

```mermaid
graph TB
subgraph "核心依赖"
M[models.py] --> C[config.py]
M --> S[subtitles.py]
M --> D[dubbing.py]
end
subgraph "配置文件"
J[jobs.example.toml] --> C
end
subgraph "文档"
DOC[DOCUMENTATION.md] --> M
DOC --> C
end
subgraph "应用集成"
P[pipeline.py] --> M
W[webapp.py] --> M
G[gui.py] --> M
end
C --> M
S --> M
D --> M
```

**图表来源**
- [models.py:1-182](file://src/subtitle_pipeline/models.py#L1-L182)
- [config.py:1-183](file://src/subtitle_pipeline/config.py#L1-L183)

**章节来源**
- [models.py:1-182](file://src/subtitle_pipeline/models.py#L1-L182)
- [config.py:1-183](file://src/subtitle_pipeline/config.py#L1-L183)

## 性能考虑

### 内存优化

1. **数据类优化**：使用`slots=True`减少内存占用
2. **延迟计算**：路径属性采用属性而非存储字段
3. **批量处理**：支持批处理大小配置以平衡性能和资源

### 处理效率

1. **缓存机制**：支持跳过已存在的中间文件
2. **增量处理**：支持断点续传功能
3. **并行处理**：配置批处理大小优化并发性能

## 故障排除指南

### 常见问题及解决方案

**配置文件解析错误：**
- 检查TOML语法格式
- 验证必需字段是否存在
- 确认路径格式正确

**字幕处理异常：**
- 验证字幕文件格式
- 检查时间戳有效性
- 确认文本内容不为空

**TTS服务连接失败：**
- 检查API密钥配置
- 验证网络连接
- 确认服务端口可达

**章节来源**
- [config.py:10-20](file://src/subtitle_pipeline/config.py#L10-L20)
- [subtitles.py:33-50](file://src/subtitle_pipeline/subtitles.py#L33-L50)

## 结论

本数据模型API文档详细介绍了视频字幕管道项目的核心数据结构，包括Segment、JobConfig、JobPaths等关键模型。通过类型注解、验证规则和序列化机制，确保了数据的一致性和可靠性。项目提供了完整的配置系统，支持灵活的参数调整和扩展。建议在使用时遵循验证规则，合理设置参数，以获得最佳的处理效果。