# API参考

<cite>
**本文引用的文件**
- [README.md](file://README.md)
- [__main__.py](file://src/subtitle_pipeline/__main__.py)
- [cli.py](file://src/subtitle_pipeline/cli.py)
- [webapp.py](file://src/subtitle_pipeline/webapp.py)
- [config.py](file://src/subtitle_pipeline/config.py)
- [models.py](file://src/subtitle_pipeline/models.py)
- [manifest_tools.py](file://src/subtitle_pipeline/manifest_tools.py)
- [pipeline.py](file://src/subtitle_pipeline/pipeline.py)
- [jobs.example.toml](file://jobs.example.toml)
- [index.html](file://src/subtitle_pipeline/webui/index.html)
- [app.js](file://src/subtitle_pipeline/webui/app.js)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖分析](#依赖分析)
7. [性能考虑](#性能考虑)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
本文件为“视频字幕处理管道”的完整API参考文档，涵盖以下内容：
- CLI命令及其子命令、参数与使用示例
- Web API端点规范、请求/响应格式与认证机制
- 配置参数参考（默认值、取值范围、影响说明）
- 数据模型与序列化格式、验证规则
- 实际API调用示例与错误处理模式
- SDK使用指南与客户端集成方法
- API版本兼容性与迁移指南

## 项目结构
项目采用模块化设计，核心模块如下：
- CLI入口与命令解析：负责命令行交互与作业执行
- Web服务：提供本地Web UI与REST API
- 配置与清单：TOML清单解析与作业配置合并
- 管道与渲染：字幕提取/转写/翻译/配音/字幕渲染流水线
- 数据模型：作业配置、字幕段落、路径集合等
- Web UI：浏览器前端页面与JavaScript SDK

```mermaid
graph TB
subgraph "命令行"
CLI["cli.py<br/>命令解析与执行"]
MAIN["__main__.py<br/>入口"]
end
subgraph "Web服务"
WEB["webapp.py<br/>HTTP服务与端点"]
UI["webui/index.html<br/>静态页面"]
JS["webui/app.js<br/>前端SDK"]
end
subgraph "核心逻辑"
CFG["config.py<br/>配置解析"]
MAN["manifest_tools.py<br/>清单构建"]
PIPE["pipeline.py<br/>处理流水线"]
MODELS["models.py<br/>数据模型"]
end
MAIN --> CLI
CLI --> CFG
CLI --> MAN
CLI --> PIPE
WEB --> CFG
WEB --> MAN
WEB --> PIPE
WEB --> MODELS
JS --> WEB
UI --> JS
```

图示来源
- [__main__.py:1-6](file://src/subtitle_pipeline/__main__.py#L1-L6)
- [cli.py:17-41](file://src/subtitle_pipeline/cli.py#L17-L41)
- [webapp.py:1059-1081](file://src/subtitle_pipeline/webapp.py#L1059-L1081)
- [config.py:10-21](file://src/subtitle_pipeline/config.py#L10-L21)
- [manifest_tools.py:122-160](file://src/subtitle_pipeline/manifest_tools.py#L122-L160)
- [pipeline.py:55-120](file://src/subtitle_pipeline/pipeline.py#L55-L120)
- [models.py:46-146](file://src/subtitle_pipeline/models.py#L46-L146)
- [index.html:1-80](file://src/subtitle_pipeline/webui/index.html#L1-L80)
- [app.js:2695-2709](file://src/subtitle_pipeline/webui/app.js#L2695-L2709)

章节来源
- [README.md:1-241](file://README.md#L1-L241)
- [__main__.py:1-6](file://src/subtitle_pipeline/__main__.py#L1-L6)
- [cli.py:17-41](file://src/subtitle_pipeline/cli.py#L17-L41)
- [webapp.py:1059-1081](file://src/subtitle_pipeline/webapp.py#L1059-L1081)
- [config.py:10-21](file://src/subtitle_pipeline/config.py#L10-L21)
- [manifest_tools.py:122-160](file://src/subtitle_pipeline/manifest_tools.py#L122-L160)
- [pipeline.py:55-120](file://src/subtitle_pipeline/pipeline.py#L55-L120)
- [models.py:46-146](file://src/subtitle_pipeline/models.py#L46-L146)
- [index.html:1-80](file://src/subtitle_pipeline/webui/index.html#L1-L80)
- [app.js:2695-2709](file://src/subtitle_pipeline/webui/app.js#L2695-L2709)

## 核心组件
- CLI命令
  - run：从TOML清单运行作业
  - inspect：检查视频中的字幕流
  - scan：扫描目录生成批量清单
- Web API端点
  - GET /api/status：获取运行状态与环境信息
  - POST /api/save_api_key：保存OpenAI API Key
  - POST /api/upload_video：上传单视频文件
  - POST /api/generate_manifest：生成批量清单
  - POST /api/generate_single_manifest：生成单视频清单
  - POST /api/list_videos：列出视频并检查媒体信息
  - POST /api/inspect_video：检查视频媒体信息
  - POST /api/run_manifest：启动批处理
  - POST /api/stop_run：停止批处理
  - POST /api/rerun_failed：仅重跑失败任务
  - GET /api/voice_samples：获取音色试听列表
  - POST /api/generate_voice_samples：生成音色试听
  - GET /api/local_voices：获取本地音色库
  - POST /api/save_local_voice_profile：保存本地音色资料
  - GET /api/media：按路径提供媒体文件（支持Range）
- 配置与清单
  - TOML清单defaults与jobs字段
  - JobConfig数据类与默认参数
  - 清单构建函数与路径解析
- 数据模型
  - Segment、SubtitleStream、JobConfig、JobPaths、TranscriptionResult
- 流水线
  - run_job：按阶段推进，支持进度回调与取消
  - 音频分离、内容检测、转写、翻译、配音、字幕渲染

章节来源
- [cli.py:17-41](file://src/subtitle_pipeline/cli.py#L17-L41)
- [webapp.py:144-390](file://src/subtitle_pipeline/webapp.py#L144-L390)
- [config.py:10-21](file://src/subtitle_pipeline/config.py#L10-L21)
- [manifest_tools.py:122-160](file://src/subtitle_pipeline/manifest_tools.py#L122-L160)
- [models.py:46-146](file://src/subtitle_pipeline/models.py#L46-L146)
- [pipeline.py:55-120](file://src/subtitle_pipeline/pipeline.py#L55-L120)

## 架构总览
系统分为三层：
- 前端层：浏览器UI与JavaScript SDK
- 服务层：本地HTTP服务，提供REST API与静态资源
- 处理层：基于FFmpeg与第三方模型的字幕/翻译/配音流水线

```mermaid
sequenceDiagram
participant Browser as "浏览器"
participant UI as "Web UI 页面"
participant SDK as "前端SDK(app.js)"
participant API as "Web API(webapp.py)"
participant Pipe as "处理流水线(pipeline.py)"
Browser->>UI : 打开页面
UI->>SDK : 初始化并绑定事件
SDK->>API : GET /api/status
API-->>SDK : 返回状态与环境
SDK->>API : POST /api/save_api_key
API-->>SDK : {"ok" : true}
SDK->>API : POST /api/generate_manifest
API-->>SDK : {"ok" : true, "manifest_path" : "..."}
SDK->>API : POST /api/run_manifest
API->>Pipe : 启动批处理
Pipe-->>API : 进度回调/完成
API-->>SDK : {"ok" : true}
SDK->>API : GET /api/status
API-->>SDK : 最新状态与日志
```

图示来源
- [index.html:1-80](file://src/subtitle_pipeline/webui/index.html#L1-L80)
- [app.js:2695-2709](file://src/subtitle_pipeline/webui/app.js#L2695-L2709)
- [webapp.py:144-390](file://src/subtitle_pipeline/webapp.py#L144-L390)
- [pipeline.py:55-120](file://src/subtitle_pipeline/pipeline.py#L55-L120)

## 详细组件分析

### CLI命令参考
- 子命令：run
  - 参数
    - manifest：TOML清单路径（必需）
    - --job：按作业ID运行单个任务（可选）
  - 行为
    - 加载清单，过滤单个作业（如指定），逐个执行并打印结果路径
  - 示例
    - 运行示例清单：python -m subtitle_pipeline run jobs.example.toml
    - 仅运行特定ID：python -m subtitle_pipeline run jobs.example.toml --job demo_video
- 子命令：inspect
  - 参数
    - video：输入视频路径（必需）
    - --ffprobe-bin：ffprobe二进制（默认ffprobe）
  - 行为
    - 探测媒体信息，输出字幕流JSON
- 子命令：scan
  - 参数
    - input_dir：包含视频的目录（必需）
    - manifest：生成的TOML清单路径（必需）
    - --output-root：清单中嵌入的输出根目录（默认output）
  - 行为
    - 扫描目录，生成批量清单并写入文件

章节来源
- [cli.py:17-41](file://src/subtitle_pipeline/cli.py#L17-L41)
- [cli.py:62-75](file://src/subtitle_pipeline/cli.py#L62-L75)
- [cli.py:78-90](file://src/subtitle_pipeline/cli.py#L78-L90)
- [cli.py:93-109](file://src/subtitle_pipeline/cli.py#L93-L109)
- [README.md:89-108](file://README.md#L89-L108)

### Web API端点规范

- GET /api/status
  - 功能：返回运行状态、环境变量、日志与作业板
  - 响应字段
    - running：布尔，是否正在运行
    - stop_requested：布尔，是否请求停止
    - last_manifest：字符串，上次清单路径
    - last_error：字符串，最近错误
    - logs：数组，日志列表
    - jobs：数组，作业状态与阶段
    - environment：对象，工具可用性与API Key状态
  - 示例
    - curl http://127.0.0.1:8765/api/status

- POST /api/save_api_key
  - 请求体：{"api_key": "sk-..."}
  - 响应：{"ok": true} 或 {"error": "..."}
  - 行为：保存到项目.env.local并注入进程环境

- POST /api/upload_video
  - 请求头：X-Filename: 文件名
  - 请求体：二进制（视频）
  - 响应：{"ok": true, "video_path": "...", "size_bytes": 数字}

- POST /api/generate_manifest
  - 请求体（批量）：包含input_dir、recursive_scan、manifest_path、output_root、processed_subfolder_name、skipped_subfolder_name、skipped_copy_root、overrides、video_jobs
  - 响应：{"ok": true, "manifest_path": "...", "video_count": 整数, "selected_count": 整数, "skipped_count": 整数}
  - 行为：生成批量清单并写入文件

- POST /api/generate_single_manifest
  - 请求体：包含video_path、manifest_path、output_root、job_id、overrides
  - 响应：{"ok": true, "manifest_path": "...", "video_count": 1}

- POST /api/list_videos
  - 请求体：{"input_dir": "...", "recursive_scan": 布尔}
  - 响应：{"ok": true, "videos": [...]}

- POST /api/inspect_video
  - 请求体：{"video_path": "..."}
  - 响应：{"ok": true, "inspection": {...}}

- POST /api/run_manifest
  - 请求体：{"manifest_path": "..."}
  - 响应：{"ok": true} 或 {"error": "..."}
  - 行为：校验清单与输入，启动批处理线程

- POST /api/stop_run
  - 请求体：{}
  - 响应：{"ok": true} 或 {"error": "..."}
  - 行为：设置停止标志，当前步骤完成后停止

- POST /api/rerun_failed
  - 请求体：{}
  - 响应：{"ok": true, "job_count": 整数}
  - 行为：仅重跑上次失败的作业

- GET /api/voice_samples
  - 响应：{"ok": true, "samples": [...]}

- POST /api/generate_voice_samples
  - 请求体：{"voices": ["voice1","voice2"], "regenerate": 布尔}
  - 响应：{"ok": true, "generated": [...], "samples": [...]}

- GET /api/local_voices
  - 响应：{"ok": true, "voices": [...]}

- POST /api/save_local_voice_profile
  - 请求体：{"path": "...", "prompt_text": "...", "prompt_lang": "...", "name": "..."}
  - 响应：{"ok": true, "profile": {...}, "voices": [...]}

- GET /api/media
  - 查询参数：path（文件路径，支持file://UNC）
  - 响应：二进制媒体流（支持Range）

章节来源
- [webapp.py:144-390](file://src/subtitle_pipeline/webapp.py#L144-L390)
- [webapp.py:407-447](file://src/subtitle_pipeline/webapp.py#L407-L447)
- [webapp.py:851-944](file://src/subtitle_pipeline/webapp.py#L851-L944)
- [webapp.py:947-968](file://src/subtitle_pipeline/webapp.py#L947-L968)
- [webapp.py:1042-1057](file://src/subtitle_pipeline/webapp.py#L1042-L1057)

### 配置参数参考

- 清单defaults与jobs
  - defaults：全局默认参数，覆盖到每个作业
  - jobs：作业列表，每个作业可覆盖defaults
  - 示例清单字段参见jobs.example.toml

- JobConfig默认参数（节选）
  - 输入输出
    - input_path：输入视频路径
    - output_root：输出根目录
    - final_output_dir：最终输出目录（可选）
  - 字幕与转写
    - subtitle_mode：auto/extract/transcribe
    - transcriber：whisperx_cli/openai_transcribe_diarize
    - whisperx_*：whisperx相关参数
  - 翻译
    - translator：openai_chat
    - translate_mode：whole_file/chunked
    - translate_batch_size：整数
    - translate_fallback_to_chunked：布尔
    - translate_resume_chunked：布尔
  - 音频
    - audio_sample_rate：整数
    - audio_channels：整数
    - audio_mix_mode：tts_only/duck_original/keep_original/mute_original
    - original_audio_volume：浮点
    - audio_output_sample_rate：整数
  - 字幕渲染
    - render_hard_subtitle_video：布尔
    - render_soft_subtitle_video：布尔
    - overlay_subtitles：布尔
    - mask_mode：black_bar/blur_band/none
    - mask_bottom_ratio：浮点
    - mask_opacity：浮点
    - subtitle_font_name/size/margin_v/alignment：字体与布局
    - video_codec/crf/preset/output_container/soft_subtitle_container：编码参数
  - TTS与配音
    - tts_provider：openai_speech/gptsovits_local_api
    - tts_model/tts_voice/tts_voice_profile：TTS模型与音色
    - tts_instructions/tts_response_format/tts_gain：TTS参数
    - tts_timing_mode：fit/insert
    - tts_max_speed/merge_gap/max_chunk_duration/max_chunk_chars：TTS时序控制
  - GPT-SoVITS（本地）
    - gptsovits_api_url/ref_audio_path/prompt_text/prompt_lang/text_lang/top_k/top_p/temperature/text_split_method/batch_size/speed_factor/fragment_interval/media_type：本地TTS参数
  - QA双声线
    - qa_dual_voice_mode：auto/off
    - qa_question_tts_voice/_profile / qa_answer_tts_voice/_profile：提问/回答音色
    - qa_question_ref_audio_path/_prompt_text / qa_answer_ref_audio_path/_prompt_text：参考音
    - qa_overlap_strategy：trim/shift/none
  - 音频分离
    - enable_audio_separation：布尔
    - keep_separated_bgm_for_mix：布尔
    - use_separated_vocal_as_reference：布尔
    - separated_bgm_volume：浮点
    - uvr_workspace_root/primary_model/cleanup_model/skip_cleanup/output_format：分离参数
  - 自动跳过纯音乐
    - auto_skip_music_only：布尔
    - music_probe_seconds/music_probe_offset_ratio：检测参数
    - music_skip_copy_root/music_skip_relative_to/music_skip_subfolder_name：复制策略

- 路径解析
  - 支持绝对路径、相对路径、file://UNC
  - 统一转换为Path对象

章节来源
- [jobs.example.toml:1-70](file://jobs.example.toml#L1-L70)
- [config.py:23-141](file://src/subtitle_pipeline/config.py#L23-L141)
- [manifest_tools.py:9-94](file://src/subtitle_pipeline/manifest_tools.py#L9-L94)
- [config.py:169-182](file://src/subtitle_pipeline/config.py#L169-L182)

### 数据模型与序列化

- Segment
  - 字段：index、start、end、text、speaker、source
  - 序列化：to_dict()

- SubtitleStream
  - 字段：index、codec_name、codec_type、language、title、text_based
  - 序列化：to_dict()

- JobConfig
  - 字段：id、input_path、output_root、final_output_dir、各渲染/音频/TTS/QA/分离参数
  - 属性：job_dir、work_dir

- JobPaths
  - 字段：作业目录、工作目录、TTS目录、音频/字幕/元数据/配音/字幕视频、分离相关路径

- TranscriptionResult
  - 字段：segments（Segment列表）、raw_path、provider

- 序列化格式
  - 清单：TOML
  - 响应：JSON
  - 字幕：SRT/ASS/TTML等文本字幕编码

章节来源
- [models.py:19-43](file://src/subtitle_pipeline/models.py#L19-L43)
- [models.py:46-146](file://src/subtitle_pipeline/models.py#L46-L146)
- [models.py:156-182](file://src/subtitle_pipeline/models.py#L156-L182)

### 处理流水线与阶段

```mermaid
flowchart TD
Start(["开始"]) --> Probe["探测媒体与字幕流"]
Probe --> MusicCheck{"是否纯音乐/歌曲？"}
MusicCheck --> |是| SkipCopy["复制到无需处理目录"]
SkipCopy --> MetaWrite["写入元数据跳过原因"]
MusicCheck --> |否| SourceLoad{"复用缓存字幕？"}
SourceLoad --> |是| UseCache["使用缓存source.srt/json"]
SourceLoad --> |否| Mode{"字幕模式"}
Mode --> |extract| Extract["提取内嵌字幕流"]
Mode --> |transcribe| Transcribe["语音转写"]
Mode --> |auto| TryExtract["尝试提取，否则转写"]
Extract --> Refine["精炼字幕段"]
Transcribe --> Refine
UseCache --> Refine
Refine --> Translate["翻译为英文"]
Translate --> Dubbing{"是否生成英文配音？"}
Dubbing --> |是| MakeDub["生成英文配音"]
Dubbing --> |否| SkipDub["跳过配音"]
MakeDub --> HardSub{"是否硬字幕？"}
SkipDub --> HardSub
HardSub --> |是| RenderHard["渲染硬字幕视频"]
HardSub --> |否| SkipHard["跳过硬字幕"]
RenderHard --> SoftSub{"是否软字幕？"}
SkipHard --> SoftSub
SoftSub --> |是| RenderSoft["渲染软字幕视频"]
SoftSub --> |否| SkipSoft["跳过软字幕"]
RenderSoft --> MetaWrite
SkipSoft --> MetaWrite
MetaWrite --> End(["结束"])
```

图示来源
- [pipeline.py:55-120](file://src/subtitle_pipeline/pipeline.py#L55-L120)
- [pipeline.py:971-1040](file://src/subtitle_pipeline/pipeline.py#L971-L1040)

章节来源
- [pipeline.py:55-120](file://src/subtitle_pipeline/pipeline.py#L55-L120)
- [pipeline.py:971-1040](file://src/subtitle_pipeline/pipeline.py#L971-L1040)

### SDK使用指南与客户端集成

- 前端SDK（app.js）
  - 基础请求封装：request(url, options) → Promise
  - 状态刷新：refreshStatus() → 更新状态芯片、日志、作业板
  - 任务生成与运行：generateCurrentManifest()、runCurrentManifest()、stopRun()、rerunFailedJobs()
  - 音色管理：generateVoiceSamples()、loadVoiceSamples()、saveLocalVoiceProfile()
  - 视频扫描与检查：scanBatchVideos()、list_videos、inspect_video

- 集成要点
  - 使用fetch进行HTTP请求，统一处理非OK响应抛出错误
  - 通过GET /api/status轮询状态，更新UI
  - 上传视频使用multipart或二进制POST，设置X-Filename头
  - 清单生成后POST /api/run_manifest启动批处理

章节来源
- [app.js:2695-2709](file://src/subtitle_pipeline/webui/app.js#L2695-L2709)
- [app.js:384-393](file://src/subtitle_pipeline/webui/app.js#L384-L393)
- [app.js:443-452](file://src/subtitle_pipeline/webui/app.js#L443-L452)
- [app.js:526-542](file://src/subtitle_pipeline/webui/app.js#L526-L542)
- [app.js:544-555](file://src/subtitle_pipeline/webui/app.js#L544-L555)
- [app.js:557-568](file://src/subtitle_pipeline/webui/app.js#L557-L568)
- [app.js:570-580](file://src/subtitle_pipeline/webui/app.js#L570-L580)
- [app.js:582-596](file://src/subtitle_pipeline/webui/app.js#L582-L596)
- [app.js:598-618](file://src/subtitle_pipeline/webui/app.js#L598-L618)
- [app.js:620-628](file://src/subtitle_pipeline/webui/app.js#L620-L628)

### 错误处理模式
- HTTP层
  - 非2xx响应：前端SDK抛出包含error字段的错误
  - 400错误：常见于参数缺失、路径不存在、格式不支持
  - 409冲突：批处理已在运行或无运行可停止
- 业务层
  - PipelineError：流水线无法完成
  - PipelineCancelled：用户停止批处理
  - TranscriberError/TranslationError：转写/翻译异常
  - ExternalToolError：外部工具不可用或路径不可读
- 日志
  - 服务端状态对象维护日志列表，前端轮询展示

章节来源
- [webapp.py:144-390](file://src/subtitle_pipeline/webapp.py#L144-L390)
- [webapp.py:1042-1057](file://src/subtitle_pipeline/webapp.py#L1042-L1057)
- [pipeline.py:43-53](file://src/subtitle_pipeline/pipeline.py#L43-L53)

## 依赖分析

```mermaid
graph LR
CLI["cli.py"] --> CFG["config.py"]
CLI --> MAN["manifest_tools.py"]
CLI --> PIPE["pipeline.py"]
WEB["webapp.py"] --> CFG
WEB --> MAN
WEB --> PIPE
WEB --> MODELS["models.py"]
JS["webui/app.js"] --> WEB
CFG --> MODELS
MAN --> MODELS
PIPE --> MODELS
```

图示来源
- [cli.py:8-14](file://src/subtitle_pipeline/cli.py#L8-L14)
- [webapp.py:17-36](file://src/subtitle_pipeline/webapp.py#L17-L36)
- [config.py:7](file://src/subtitle_pipeline/config.py#L7)
- [manifest_tools.py:7](file://src/subtitle_pipeline/manifest_tools.py#L7)
- [models.py:3](file://src/subtitle_pipeline/models.py#L3)
- [pipeline.py:29](file://src/subtitle_pipeline/pipeline.py#L29)

章节来源
- [cli.py:8-14](file://src/subtitle_pipeline/cli.py#L8-L14)
- [webapp.py:17-36](file://src/subtitle_pipeline/webapp.py#L17-L36)
- [config.py:7](file://src/subtitle_pipeline/config.py#L7)
- [manifest_tools.py:7](file://src/subtitle_pipeline/manifest_tools.py#L7)
- [models.py:3](file://src/subtitle_pipeline/models.py#L3)
- [pipeline.py:29](file://src/subtitle_pipeline/pipeline.py#L29)

## 性能考虑
- 批处理并发
  - 采用线程池与状态锁，避免竞态
  - 支持停止请求，当前阶段完成后优雅退出
- I/O与网络
  - 媒体文件提供支持Range请求，提升大文件播放体验
  - 本地音色试听缓存，减少重复API调用
- 清单与路径
  - 统一路径解析，支持UNC与LAN共享
  - 批量清单生成时按需复制未选中视频，减少IO

## 故障排查指南
- 常见错误
  - Manifest not found：检查manifest_path是否存在
  - No videos found：确认输入目录包含受支持扩展名的视频
  - API key required：先POST /api/save_api_key保存密钥
  - Tool not found：确保ffmpeg/ffprobe/whisperx在PATH中
- 定位方法
  - 查看GET /api/status返回的logs与last_error
  - 检查作业板中各阶段状态与消息
  - 使用POST /api/inspect_video确认媒体信息
- 重试与恢复
  - 使用POST /api/rerun_failed仅重跑失败作业
  - 在清单中设置overwrite=false以复用已完成的中间产物

章节来源
- [webapp.py:303-332](file://src/subtitle_pipeline/webapp.py#L303-L332)
- [webapp.py:344-387](file://src/subtitle_pipeline/webapp.py#L344-L387)
- [webapp.py:1042-1057](file://src/subtitle_pipeline/webapp.py#L1042-L1057)
- [README.md:168-175](file://README.md#L168-L175)

## 结论
本API参考文档提供了从CLI到Web API、从配置到数据模型的全栈说明，配合前端SDK可快速实现本地字幕处理与批量作业编排。建议在生产环境中：
- 将后端、FFmpeg与任务队列部署至服务器或云环境以支持多用户访问
- 使用HTTPS与鉴权机制保护API
- 对大文件与高并发场景优化I/O与缓存策略

## 附录

### API版本兼容性与迁移指南
- 版本标识
  - 服务版本号：SubtitlePipelineHTTP/0.1
- 兼容性
  - 清单字段defaults与jobs保持稳定
  - 新增参数建议提供合理默认值，避免破坏既有清单
- 迁移建议
  - 新增布尔/枚举字段时，提供向后兼容的默认值
  - 对于可能改变行为的参数变更，提供警告或自动规范化逻辑（如normalize_subtitle_mode_override）

章节来源
- [webapp.py:142](file://src/subtitle_pipeline/webapp.py#L142)
- [webapp.py:767-782](file://src/subtitle_pipeline/webapp.py#L767-L782)