# OpenAI API 集成

<cite>
**本文引用的文件列表**
- [transcribers.py](file://src/subtitle_pipeline/transcribers.py)
- [translators.py](file://src/subtitle_pipeline/translators.py)
- [models.py](file://src/subtitle_pipeline/models.py)
- [config.py](file://src/subtitle_pipeline/config.py)
- [subtitles.py](file://src/subtitle_pipeline/subtitles.py)
- [pipeline.py](file://src/subtitle_pipeline/pipeline.py)
- [cli.py](file://src/subtitle_pipeline/cli.py)
- [local_env.py](file://src/subtitle_pipeline/local_env.py)
- [webapp.py](file://src/subtitle_pipeline/webapp.py)
- [gui.py](file://src/subtitle_pipeline/gui.py)
- [jobs.example.toml](file://jobs.example.toml)
- [README.md](file://README.md)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构与核心模块](#项目结构与核心模块)
3. [OpenAI API 集成概览](#openai-api-集成概览)
4. [语音转写（WhisperX 与 OpenAI）](#语音转写whisperx-与-openai)
5. [文本翻译（OpenAI Chat）](#文本翻译openai-chat)
6. [API 密钥与环境配置](#api-密钥与环境配置)
7. [请求构建与响应处理](#请求构建与响应处理)
8. [工作流与错误处理](#工作流与错误处理)
9. [性能与成本优化](#性能与成本优化)
10. [调试与故障排查](#调试与故障排查)
11. [结论](#结论)

## 简介
本文件面向“OpenAI API 集成”的实现与使用，聚焦以下能力：
- 语音转写：支持 WhisperX 本地转写与 OpenAI 语音转写（含说话人分离）两种路径
- 文本翻译：基于 OpenAI Chat 的提示工程与分块翻译策略
- 配置与密钥：通过环境变量与项目本地配置管理 OpenAI API Key
- 请求与响应：构建 multipart/form-data 与 JSON 请求体，解析与校验返回
- 错误处理：统一异常类型、自动降级与断点续传
- 性能与成本：分块策略、断点续传、缓存与超时控制
- 调试：CLI 与 Web/GUI 界面的日志与状态展示

## 项目结构与核心模块
- 核心模块
  - transcribers.py：转写器实现（WhisperX CLI 与 OpenAI 语音转写）
  - translators.py：翻译器实现（OpenAI Chat，含分块与断点续传）
  - models.py：数据模型（JobConfig、Segment、TranscriptionResult 等）
  - config.py：作业配置加载与合并（TOML → JobConfig）
  - subtitles.py：字幕解析/写入与片段规范化
  - pipeline.py：端到端流水线编排（转写/翻译/配音/字幕渲染）
  - cli.py：命令行入口（run/inspect/scan）
  - local_env.py：项目本地环境变量加载与保存
  - webapp.py：Web 控制台（API 接口、状态、日志）
  - gui.py：桌面 GUI（可视化配置与运行）
  - jobs.example.toml：示例作业清单
  - README.md：功能说明与使用指南

```mermaid
graph TB
subgraph "配置与模型"
CFG["config.py<br/>加载与合并配置"]
MOD["models.py<br/>数据模型"]
end
subgraph "转写与翻译"
TR["transcribers.py<br/>转写器"]
TL["translators.py<br/>翻译器"]
end
subgraph "流水线与工具"
PIPE["pipeline.py<br/>端到端流水线"]
SUB["subtitles.py<br/>字幕解析/写入"]
CLI["cli.py<br/>命令行入口"]
ENV["local_env.py<br/>本地环境"]
end
subgraph "界面"
WEB["webapp.py<br/>Web 控制台"]
GUI["gui.py<br/>桌面 GUI"]
end
CFG --> PIPE
MOD --> PIPE
PIPE --> TR
PIPE --> TL
PIPE --> SUB
CLI --> PIPE
ENV --> CLI
ENV --> WEB
ENV --> GUI
WEB --> PIPE
GUI --> PIPE
```

图表来源
- [config.py:10-20](file://src/subtitle_pipeline/config.py#L10-L20)
- [models.py:46-146](file://src/subtitle_pipeline/models.py#L46-L146)
- [pipeline.py:55-59](file://src/subtitle_pipeline/pipeline.py#L55-L59)
- [transcribers.py:20-25](file://src/subtitle_pipeline/transcribers.py#L20-L25)
- [translators.py:17-28](file://src/subtitle_pipeline/translators.py#L17-L28)
- [subtitles.py:33-70](file://src/subtitle_pipeline/subtitles.py#L33-L70)
- [cli.py:44-59](file://src/subtitle_pipeline/cli.py#L44-L59)
- [local_env.py:15-31](file://src/subtitle_pipeline/local_env.py#L15-L31)
- [webapp.py:140-178](file://src/subtitle_pipeline/webapp.py#L140-L178)
- [gui.py:20-53](file://src/subtitle_pipeline/gui.py#L20-L53)

章节来源
- [README.md:1-241](file://README.md#L1-L241)
- [jobs.example.toml:1-70](file://jobs.example.toml#L1-L70)

## OpenAI API 集成概览
- 支持的 OpenAI 功能
  - 语音转写：/v1/audio/transcriptions（含 diarized_json 响应）
  - 文本翻译：/v1/chat/completions（系统提示 + 用户消息，返回 JSON 数组）
- 关键配置项
  - openai_api_key_env：API Key 环境变量名
  - openai_base_url：OpenAI 兼容服务基础地址
  - openai_model：翻译模型名称
  - openai_transcription_model：转写模型名称
- 默认行为
  - 转写：openai_transcribe_diarize
  - 翻译：openai_chat
  - 翻译模式：whole_file 或 chunked
  - 分块大小：translate_batch_size

章节来源
- [config.py:59-65](file://src/subtitle_pipeline/config.py#L59-L65)
- [jobs.example.toml:61-65](file://jobs.example.toml#L61-L65)
- [transcribers.py:67-112](file://src/subtitle_pipeline/transcribers.py#L67-L112)
- [translators.py:31-55](file://src/subtitle_pipeline/translators.py#L31-L55)

## 语音转写（WhisperX 与 OpenAI）
- WhisperX 本地转写
  - 通过子进程调用 whisperx CLI，传入模型、语言、设备等参数
  - 输出 JSON 段落，解析为 Segment 列表
  - 异常：找不到可执行文件、子进程返回非零码、未生成预期输出文件
- OpenAI 语音转写（含说话人分离）
  - 构建 multipart/form-data 请求体，字段包含 model、response_format、chunking_strategy 等
  - 使用 Authorization: Bearer 与 Content-Type: multipart/form-data 发送
  - 解析 diarized_json，提取 segments 并映射为 Segment；若无段落，尝试提取纯文本作为单段
  - 异常：HTTP 错误、网络不可达、返回空段落

```mermaid
sequenceDiagram
participant P as "pipeline.py"
participant T as "transcribers.py"
participant OA as "OpenAI /audio/transcriptions"
participant FS as "文件系统"
P->>T : 调用 transcribe_audio(job, audio_path, output_dir)
alt 使用 whisperx_cli
T->>T : 子进程调用 whisperx CLI
T->>FS : 读取输出 JSON
T-->>P : 返回 TranscriptionResult(segments)
else 使用 openai_transcribe_diarize
T->>T : 构建 multipart/form-data
T->>OA : POST /audio/transcriptions
OA-->>T : 返回 diarized_json
T->>FS : 写入原始 JSON
T-->>P : 返回 TranscriptionResult(segments)
end
```

图表来源
- [pipeline.py:218-224](file://src/subtitle_pipeline/pipeline.py#L218-L224)
- [transcribers.py:20-25](file://src/subtitle_pipeline/transcribers.py#L20-L25)
- [transcribers.py:67-112](file://src/subtitle_pipeline/transcribers.py#L67-L112)
- [transcribers.py:115-179](file://src/subtitle_pipeline/transcribers.py#L115-L179)

章节来源
- [transcribers.py:20-25](file://src/subtitle_pipeline/transcribers.py#L20-L25)
- [transcribers.py:28-64](file://src/subtitle_pipeline/transcribers.py#L28-L64)
- [transcribers.py:67-112](file://src/subtitle_pipeline/transcribers.py#L67-L112)
- [transcribers.py:115-179](file://src/subtitle_pipeline/transcribers.py#L115-L179)
- [subtitles.py:53-70](file://src/subtitle_pipeline/subtitles.py#L53-L70)

## 文本翻译（OpenAI Chat）
- 翻译流程
  - 若跳过翻译或源语言等于目标语言，则克隆原文本
  - 否则调用 openai_chat_translate
  - translate_mode 支持 whole_file 与 chunked
- whole_file 模式
  - 将所有 Segment 组装为用户消息，发送 chat/completions
  - 返回 JSON 数组，逐条校验 index 与 text，按索引合并为翻译结果
- chunked 模式
  - 按 translate_batch_size 分块
  - 支持断点续传：每个分块写入 translation_chunks/checkpoint.json
  - 可自动降级：当 whole_file 失败且允许降级时，切换为 chunked
- 自动拆分
  - 若单块翻译失败，递归二分拆分，直至成功或无法再拆
- 提示工程
  - 系统提示强调“口语化、紧凑、避免填充词”等约束
  - 用户消息包含每条 Segment 的 index/start/end/duration_seconds/text

```mermaid
flowchart TD
Start(["开始翻译"]) --> Mode{"translate_mode"}
Mode --> |whole_file| Whole["组装全文件消息<br/>发送 chat/completions"]
Mode --> |chunked| Chunk["按 batch_size 分块"]
Whole --> Parse["解析 JSON 数组<br/>校验 index/text"]
Parse --> Merge["按 index 合并为 Segment"]
Chunk --> Loop{"遍历分块"}
Loop --> |成功| Next["写入 checkpoint<br/>合并结果"]
Loop --> |失败且可拆| Split["二分拆分"]
Split --> Loop
Next --> Loop
Loop --> |完成| Merge
Merge --> End(["返回翻译结果"])
```

图表来源
- [translators.py:17-28](file://src/subtitle_pipeline/translators.py#L17-L28)
- [translators.py:31-55](file://src/subtitle_pipeline/translators.py#L31-L55)
- [translators.py:58-100](file://src/subtitle_pipeline/translators.py#L58-L100)
- [translators.py:103-136](file://src/subtitle_pipeline/translators.py#L103-L136)
- [translators.py:139-210](file://src/subtitle_pipeline/translators.py#L139-L210)
- [translators.py:236-261](file://src/subtitle_pipeline/translators.py#L236-L261)

章节来源
- [translators.py:17-28](file://src/subtitle_pipeline/translators.py#L17-L28)
- [translators.py:31-55](file://src/subtitle_pipeline/translators.py#L31-L55)
- [translators.py:58-100](file://src/subtitle_pipeline/translators.py#L58-L100)
- [translators.py:103-136](file://src/subtitle_pipeline/translators.py#L103-L136)
- [translators.py:139-210](file://src/subtitle_pipeline/translators.py#L139-L210)
- [translators.py:236-261](file://src/subtitle_pipeline/translators.py#L236-L261)

## API 密钥与环境配置
- 密钥来源
  - 进程环境变量 OPENAI_API_KEY（优先）
  - 项目本地 .env.local（由 GUI/Web 保存）
- 加载顺序
  - CLI：启动时加载本地环境
  - Web/GUI：启动时加载本地环境，并在保存时写入 .env.local
- 配置项
  - openai_api_key_env：指定从哪个环境变量读取
  - openai_base_url：OpenAI 兼容服务地址
  - openai_model/openai_transcription_model：模型名称

```mermaid
sequenceDiagram
participant CLI as "cli.py"
participant ENV as "local_env.py"
participant WEB as "webapp.py"
participant GUI as "gui.py"
participant APP as "应用逻辑"
CLI->>ENV : load_local_env()
WEB->>ENV : load_local_env()
GUI->>ENV : load_local_env()
GUI->>ENV : save_local_env({OPENAI_API_KEY})
ENV-->>APP : 设置 OPENAI_API_KEY
WEB-->>APP : 读取 OPENAI_API_KEY
GUI-->>APP : 读取 OPENAI_API_KEY
```

图表来源
- [cli.py:44-46](file://src/subtitle_pipeline/cli.py#L44-L46)
- [local_env.py:15-31](file://src/subtitle_pipeline/local_env.py#L15-L31)
- [webapp.py:200-209](file://src/subtitle_pipeline/webapp.py#L200-L209)
- [gui.py:307-317](file://src/subtitle_pipeline/gui.py#L307-L317)

章节来源
- [README.md:79-85](file://README.md#L79-L85)
- [local_env.py:15-31](file://src/subtitle_pipeline/local_env.py#L15-L31)
- [webapp.py:200-209](file://src/subtitle_pipeline/webapp.py#L200-L209)
- [gui.py:307-317](file://src/subtitle_pipeline/gui.py#L307-L317)
- [config.py:59-65](file://src/subtitle_pipeline/config.py#L59-L65)

## 请求构建与响应处理
- OpenAI 语音转写（multipart/form-data）
  - 构造边界与字段：model、response_format、chunking_strategy、file
  - Content-Type：multipart/form-data; boundary=...
  - 超时：600 秒
- OpenAI 翻译（JSON）
  - Content-Type：application/json
  - Authorization：Bearer <api_key>
  - 超时：120 秒
- 响应解析
  - 语音转写：读取 diarized_json，提取 segments；若无段落，尝试提取纯文本
  - 翻译：提取 choices[0].message.content，去除代码围栏，解析 JSON 数组
- 错误处理
  - HTTPError：读取响应体并抛出 TranscriberError/TranslationError
  - URLError：网络不可达
  - 返回空数组/无内容：抛出对应错误

章节来源
- [transcribers.py:75-93](file://src/subtitle_pipeline/transcribers.py#L75-L93)
- [transcribers.py:182-214](file://src/subtitle_pipeline/transcribers.py#L182-L214)
- [transcribers.py:95-101](file://src/subtitle_pipeline/transcribers.py#L95-L101)
- [transcribers.py:106-112](file://src/subtitle_pipeline/transcribers.py#L106-L112)
- [translators.py:186-194](file://src/subtitle_pipeline/translators.py#L186-L194)
- [translators.py:196-202](file://src/subtitle_pipeline/translators.py#L196-L202)
- [translators.py:204-210](file://src/subtitle_pipeline/translators.py#L204-L210)
- [translators.py:213-221](file://src/subtitle_pipeline/translators.py#L213-L221)
- [translators.py:224-233](file://src/subtitle_pipeline/translators.py#L224-L233)

## 工作流与错误处理
- 端到端流程
  - pipeline 读取配置，探测字幕流或提取音频
  - 调用 transcribe_audio 获取 Segment 列表
  - 调用 translate_segments 进行翻译（支持缓存与断点续传）
  - 生成 TTS、混合音频、渲染硬字幕/软字幕
- 错误类型
  - TranscriberError：转写失败（如 WhisperX 未安装、OpenAI 返回错误）
  - TranslationError：翻译失败（如 API 不可用、响应格式错误）
  - PipelineError：流水线整体错误
- 断点续传与重试
  - 翻译分块 checkpoint：translation_chunks 下以分块摘要命名的 JSON
  - whole_file 失败时可自动降级为 chunked
  - 单块翻译失败时自动二分拆分

```mermaid
sequenceDiagram
participant P as "pipeline.py"
participant T as "transcribers.py"
participant L as "translators.py"
participant FS as "文件系统"
P->>T : transcribe_audio(...)
T-->>P : Segment 列表
P->>L : translate_segments(segments)
alt whole_file 成功
L-->>P : 翻译结果
else whole_file 失败且允许降级
L->>L : 切换 chunked
L->>FS : 读取/写入 checkpoint
L-->>P : 翻译结果
end
```

图表来源
- [pipeline.py:218-224](file://src/subtitle_pipeline/pipeline.py#L218-L224)
- [transcribers.py:20-25](file://src/subtitle_pipeline/transcribers.py#L20-L25)
- [translators.py:31-55](file://src/subtitle_pipeline/translators.py#L31-L55)
- [translators.py:58-100](file://src/subtitle_pipeline/translators.py#L58-L100)
- [translators.py:304-319](file://src/subtitle_pipeline/translators.py#L304-L319)

章节来源
- [pipeline.py:55-59](file://src/subtitle_pipeline/pipeline.py#L55-L59)
- [translators.py:304-319](file://src/subtitle_pipeline/translators.py#L304-L319)
- [translators.py:322-358](file://src/subtitle_pipeline/translators.py#L322-L358)
- [translators.py:361-389](file://src/subtitle_pipeline/translators.py#L361-L389)

## 性能与成本优化
- 分块策略
  - translate_batch_size 控制每批翻译的 Segment 数量
  - 自动降级：whole_file 失败时切换 chunked
  - 自动拆分：单块失败时二分拆分，减少重试成本
- 缓存与断点续传
  - translation_chunks 目录下按分块摘要命名的 checkpoint.json
  - 重复运行时可复用已完成分块，避免重复 API 调用
- 超时与稳定性
  - 转写超时：600 秒
  - 翻译超时：120 秒
- 本地化与离线
  - WhisperX 本地转写可减少云端调用次数
  - 项目本地 .env.local 便于团队共享密钥，避免全局污染

章节来源
- [README.md:159-174](file://README.md#L159-L174)
- [translators.py:66-98](file://src/subtitle_pipeline/translators.py#L66-L98)
- [translators.py:269-286](file://src/subtitle_pipeline/translators.py#L269-L286)
- [translators.py:322-389](file://src/subtitle_pipeline/translators.py#L322-L389)
- [transcribers.py:95-99](file://src/subtitle_pipeline/transcribers.py#L95-L99)

## 调试与故障排查
- 日志与状态
  - Web/GUI：实时日志面板，显示阶段、状态与产物路径
  - CLI：标准输出打印开始/完成信息与产物路径
- 常见问题
  - 缺少 API Key：GUI/Web 会提示保存；CLI 会在运行前检查
  - 转写失败：检查 WhisperX 是否安装、音频是否可读、OpenAI 服务可达
  - 翻译失败：检查模型名称、分块大小、网络连通性
- 定位手段
  - 查看 _work 下的中间产物（如 .openai.diarized.json、translation_chunks）
  - 使用 inspect 子命令查看视频字幕流
  - 在 GUI 中保存 API Key 并重启应用

章节来源
- [webapp.py:140-178](file://src/subtitle_pipeline/webapp.py#L140-L178)
- [gui.py:157-162](file://src/subtitle_pipeline/gui.py#L157-L162)
- [cli.py:78-90](file://src/subtitle_pipeline/cli.py#L78-L90)
- [README.md:146-174](file://README.md#L146-L174)

## 结论
本项目提供了完整的 OpenAI API 集成方案：
- 语音转写：兼顾本地 WhisperX 与云端 OpenAI，支持说话人分离
- 文本翻译：基于 Chat 的提示工程与稳健的分块/断点续传策略
- 配置与密钥：灵活的环境变量与项目本地配置
- 错误处理与性能：统一异常、自动降级、断点续传与超时控制
- 调试与运维：CLI/Web/GUI 多入口，日志与状态可视化

通过合理设置 translate_mode、translate_batch_size 与分块策略，可在保证质量的同时优化成本与稳定性。