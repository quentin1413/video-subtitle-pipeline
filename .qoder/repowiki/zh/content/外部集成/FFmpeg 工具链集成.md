# FFmpeg 工具链集成

<cite>
**本文档引用的文件**
- [ffmpeg_tools.py](file://src/subtitle_pipeline/ffmpeg_tools.py)
- [cli.py](file://src/subtitle_pipeline/cli.py)
- [pipeline.py](file://src/subtitle_pipeline/pipeline.py)
- [subtitles.py](file://src/subtitle_pipeline/subtitles.py)
- [models.py](file://src/subtitle_pipeline/models.py)
- [config.py](file://src/subtitle_pipeline/config.py)
- [manifest_tools.py](file://src/subtitle_pipeline/manifest_tools.py)
- [webapp.py](file://src/subtitle_pipeline/webapp.py)
- [README.md](file://README.md)
- [jobs.example.toml](file://jobs.example.toml)
- [pyproject.toml](file://pyproject.toml)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能考虑](#性能考虑)
8. [故障排除指南](#故障排除指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
本项目提供了一个完整的本地化字幕处理流水线，围绕 FFmpeg 和 ffprobe 的工具链进行集成，涵盖媒体探测、字幕流检测、音频提取、媒体转码与封装等能力。通过命令行接口（CLI）与浏览器 Web UI，用户可以批量处理视频，自动选择嵌入式文本字幕或回退到语音转写，完成英文字幕翻译、英文配音生成、硬字幕与软字幕输出等全流程。

## 项目结构
项目采用模块化设计，核心功能集中在 src/subtitle_pipeline 包内，主要模块职责如下：
- ffmpeg_tools.py：FFmpeg/ffprobe 命令构建与执行、媒体探测、字幕流检测、音频提取、音视频封装等
- pipeline.py：端到端流水线编排，协调字幕提取/转写、翻译、配音、硬软字幕渲染
- subtitles.py：SRT/JSON 字幕解析与规范化、分段切分与时间轴分配
- models.py：数据模型定义（作业配置、字幕流、片段等）
- config.py：TOML 清单加载与作业配置构建
- manifest_tools.py：批量清单生成、视频发现与默认参数合并
- cli.py：命令行入口，支持 run/inspect/scan 子命令
- webapp.py：本地 Web UI 后端，提供状态查询、清单生成、批量运行等接口
- README.md：使用说明、快速开始、输出文件与关键选项说明
- jobs.example.toml：示例作业清单
- pyproject.toml：包元数据与脚本入口

```mermaid
graph TB
subgraph "应用层"
CLI["CLI 命令行<br/>cli.py"]
WEB["Web UI 后端<br/>webapp.py"]
end
subgraph "业务逻辑层"
PIPE["流水线编排<br/>pipeline.py"]
SUB["字幕处理<br/>subtitles.py"]
CFG["配置加载<br/>config.py"]
MAN["清单工具<br/>manifest_tools.py"]
end
subgraph "工具链层"
FFM["FFmpeg/ffprobe 工具集<br/>ffmpeg_tools.py"]
end
subgraph "数据模型层"
MOD["数据模型<br/>models.py"]
end
CLI --> CFG
CLI --> PIPE
WEB --> CFG
WEB --> PIPE
PIPE --> FFM
PIPE --> SUB
CFG --> MOD
MAN --> MOD
FFM --> MOD
```

图表来源
- [cli.py:17-41](file://src/subtitle_pipeline/cli.py#L17-L41)
- [webapp.py:140-463](file://src/subtitle_pipeline/webapp.py#L140-L463)
- [pipeline.py:19-41](file://src/subtitle_pipeline/pipeline.py#L19-L41)
- [ffmpeg_tools.py:24-260](file://src/subtitle_pipeline/ffmpeg_tools.py#L24-L260)
- [subtitles.py:33-86](file://src/subtitle_pipeline/subtitles.py#L33-L86)
- [config.py:10-21](file://src/subtitle_pipeline/config.py#L10-L21)
- [manifest_tools.py:122-214](file://src/subtitle_pipeline/manifest_tools.py#L122-L214)
- [models.py:19-182](file://src/subtitle_pipeline/models.py#L19-L182)

章节来源
- [README.md:1-241](file://README.md#L1-L241)
- [pyproject.toml:1-24](file://pyproject.toml#L1-L24)

## 核心组件
- 外部工具封装与命令执行
  - 统一的命令执行器负责调用 FFmpeg/ffprobe，捕获标准输出/错误并进行多编码解码尝试，失败时抛出统一异常
  - 提供二进制可用性检查，确保 PATH 中存在或清单中显式指定路径
- 媒体探测与字幕流检测
  - 使用 ffprobe 探测媒体格式与流信息，解析 JSON 输出
  - 过滤字幕流并识别文本型字幕（基于已知文本字幕编码集合）
- 字幕流选择算法
  - 优先选择文本型字幕流，按语言提示进行归一化匹配，若无匹配则选择首个文本字幕
- 音频提取与转码
  - 支持全时长音频提取与指定片段提取，可配置声道数与采样率，输出 PCM16LE
- 音视频封装与软字幕封装
  - 将英文配音与原视频封装为最终视频，MP4 容器启用 faststart 优化
  - 软字幕封装根据容器类型选择 mov_text 或 srt 编码，并保留原音频轨道
- 流水线编排
  - 按阶段推进：源字幕提取/转写 → 翻译 → 配音 → 硬字幕 → 软字幕 → 元数据写入
  - 支持中途停止、断点续跑、复用已有中间产物以提升效率

章节来源
- [ffmpeg_tools.py:12-260](file://src/subtitle_pipeline/ffmpeg_tools.py#L12-L260)
- [pipeline.py:55-560](file://src/subtitle_pipeline/pipeline.py#L55-L560)
- [subtitles.py:33-447](file://src/subtitle_pipeline/subtitles.py#L33-L447)
- [models.py:7-182](file://src/subtitle_pipeline/models.py#L7-L182)

## 架构总览
下图展示了从 CLI/Web UI 到流水线与工具链的整体交互：

```mermaid
sequenceDiagram
participant User as "用户"
participant CLI as "CLI/WEB"
participant CFG as "配置加载"
participant PIPE as "流水线"
participant FFM as "FFmpeg/ffprobe"
participant FS as "文件系统"
User->>CLI : 触发 run/inspect/scan
CLI->>CFG : 加载 TOML 清单
CFG-->>CLI : 返回 JobConfig 列表
CLI->>PIPE : 执行 run_job(...)
PIPE->>FFM : 探测媒体/字幕流
FFM-->>PIPE : JSON 探测结果
PIPE->>PIPE : 选择字幕流/决定转写
PIPE->>FFM : 提取音频/封装音视频
FFM-->>PIPE : 命令执行结果
PIPE->>FS : 写入 SRT/JSON/视频/元数据
PIPE-->>CLI : 返回路径与进度
CLI-->>User : 展示结果与日志
```

图表来源
- [cli.py:44-114](file://src/subtitle_pipeline/cli.py#L44-L114)
- [webapp.py:303-388](file://src/subtitle_pipeline/webapp.py#L303-L388)
- [config.py:10-21](file://src/subtitle_pipeline/config.py#L10-L21)
- [pipeline.py:55-560](file://src/subtitle_pipeline/pipeline.py#L55-L560)
- [ffmpeg_tools.py:24-260](file://src/subtitle_pipeline/ffmpeg_tools.py#L24-L260)

## 详细组件分析

### FFmpeg 工具链封装（ffmpeg_tools.py）
- 命令构建与执行
  - 统一 run_command：调用 subprocess，捕获 stdout/stderr，按 UTF-8、GB18030、GBK 顺序尝试解码，失败时回退到 UTF-8
  - 失败时优先返回 stderr，其次 stdout，均为空则返回“未知外部工具错误”
- 媒体探测
  - probe_media/probe_media_path：调用 ffprobe -show_streams/-show_format -print_format json，解析并校验输出
- 字幕流检测
  - detect_subtitle_streams：遍历流，过滤 codec_type="subtitle"，提取索引、编码名、标签（语言/标题），判断是否文本型字幕
- 字幕流选择
  - choose_subtitle_stream：优先文本字幕，按语言提示归一化匹配，无匹配则选第一个文本字幕
- 字幕提取
  - extract_subtitle_stream：使用 ffmpeg 提取指定字幕流并转换为 SRT
- 音频提取
  - extract_audio/extract_audio_excerpt：配置声道数、采样率、禁视频流，输出 PCM16LE；支持片段抽取
- 音视频封装
  - mux_audio_track：封装英文配音到原视频，复制视频流，音频按配置编码，MP4 容器启用 faststart
- 软字幕封装
  - mux_soft_subtitles：根据容器选择 mov_text 或 srt 编码，保留原音频轨道（可选）
- 权限与路径检查
  - ensure_media_path_readable：检查输入路径存在性与权限，避免共享/权限限制导致的失败
- 语言归一化
  - normalize_language：处理简繁中文、英语变体等别名映射

```mermaid
flowchart TD
Start(["开始：构建 FFmpeg 命令"]) --> CheckBin["检查二进制可用性"]
CheckBin --> BuildCmd["组装参数列表<br/>输入/映射/编码/输出"]
BuildCmd --> Exec["执行子进程并捕获输出"]
Exec --> ParseOut{"解析输出成功？"}
ParseOut --> |否| RaiseErr["抛出 ExternalToolError"]
ParseOut --> |是| ReturnOK["返回 CompletedProcess 对象"]
```

图表来源
- [ffmpeg_tools.py:246-260](file://src/subtitle_pipeline/ffmpeg_tools.py#L246-L260)
- [ffmpeg_tools.py:16-22](file://src/subtitle_pipeline/ffmpeg_tools.py#L16-L22)

章节来源
- [ffmpeg_tools.py:12-299](file://src/subtitle_pipeline/ffmpeg_tools.py#L12-L299)

### 字幕处理与规范化（subtitles.py）
- 解析与写入
  - parse_srt：正则解析 SRT 块，标准化换行与空白，构造 Segment 列表
  - parse_segments_json：从 JSON 加载带说话人信息的片段
  - write_srt/write_segments_json：写出 SRT 与 JSON
- 文本规范化与断句
  - normalize_text：去除多余空白与全角空格
  - split_segment_text：按句子/逗号/冒号边界切分，控制每行与每段最大字符数
  - split_with_boundaries：按断句/断词边界递归切分，避免过长片段
  - flatten_overlong_pieces：对超长片段进一步按逗号/冒号切分
  - split_long_text：按单词/字符逐段切分
- 时间轴分配
  - assign_piece_timings：按权重（文本长度）分配时长，合并短片段，保证最小/最大时长约束
  - merge_short_duration_pieces：合并过短片段，避免字幕闪烁
- 字符宽度估算
  - text_display_length：中日韩字符计为 2，英文计为 1，用于行宽与段宽计算
  - is_compact_language_text：根据语言提示与空格判断紧凑语言，调整行宽与段宽

```mermaid
flowchart TD
In(["输入文本"]) --> Normalize["normalize_text 标准化"]
Normalize --> SplitBound["按句/逗号/冒号边界切分"]
SplitBound --> Flatten["flatten_overlong_pieces 进一步切分"]
Flatten --> MergeTiny["merge_tiny_pieces 合并短片段"]
MergeTiny --> Assign["assign_piece_timings 分配时长"]
Assign --> MergeShort["merge_short_duration_pieces 合并过短片段"]
MergeShort --> Out(["输出规范化片段列表"])
```

图表来源
- [subtitles.py:160-276](file://src/subtitle_pipeline/subtitles.py#L160-L276)
- [subtitles.py:278-447](file://src/subtitle_pipeline/subtitles.py#L278-L447)

章节来源
- [subtitles.py:1-447](file://src/subtitle_pipeline/subtitles.py#L1-L447)

### 流水线编排（pipeline.py）
- 作业准备与路径
  - prepare_paths：按作业 ID 创建工作目录与输出目录，确定最终输出位置
- 阶段推进
  - 源字幕阶段：探测媒体 → 检测字幕 → 可选：提取嵌入字幕 → 可选：转写音频 → 写入 source.srt/source.json
  - 翻译阶段：读取缓存或重新翻译 → 写入 target.srt/target.json
  - 配音阶段：可选：本地人声分离 → 生成英文配音 → 封装为 dubbed.mp4
  - 硬字幕阶段：渲染硬字幕视频（黑条/模糊遮罩）
  - 软字幕阶段：封装英文软字幕 track
  - 元数据阶段：写入 metadata.json，记录各阶段产物与配置
- 断点续跑与复用
  - should_regenerate_output：比较依赖文件修改时间，决定是否重跑
  - should_reuse_dubbing_artifacts：复用配音音频/视频与混音配置一致时直接使用
- 进度回调与取消
  - emit_progress：向 UI/CLI 回传阶段状态与产物路径
  - ensure_not_cancelled/cancel_check：支持用户请求停止

```mermaid
sequenceDiagram
participant P as "pipeline.run_job"
participant F as "ffmpeg_tools"
participant S as "subtitles"
participant D as "Dubbing/Renderer"
P->>F : 探测媒体/字幕流
alt 发现嵌入字幕
P->>F : 提取字幕流为 SRT
F-->>P : 返回 SRT 文件
P->>S : 解析/规范化片段
else 无嵌入字幕
P->>F : 提取音频 PCM16LE
F-->>P : 返回音频文件
P->>P : 转写/翻译
end
P->>D : 生成英文配音并封装
D-->>P : 返回 dubbed.mp4
P->>P : 渲染硬/软字幕
P->>P : 写入 metadata.json
```

图表来源
- [pipeline.py:55-560](file://src/subtitle_pipeline/pipeline.py#L55-L560)
- [ffmpeg_tools.py:24-260](file://src/subtitle_pipeline/ffmpeg_tools.py#L24-L260)
- [subtitles.py:33-86](file://src/subtitle_pipeline/subtitles.py#L33-L86)

章节来源
- [pipeline.py:1-934](file://src/subtitle_pipeline/pipeline.py#L1-L934)

### 数据模型（models.py）
- Segment：字幕片段，包含索引、起止时间、文本、可选说话人与来源
- SubtitleStream：字幕流描述，含索引、编码名、类型、语言、标题与是否文本型
- JobConfig：作业配置，包含输入输出路径、FFmpeg/ffprobe 路径、语言、音频参数、渲染选项、TTS/翻译配置等
- JobPaths：作业输出路径集合，便于统一管理
- TEXT_SUBTITLE_CODECS：文本型字幕编码集合，用于筛选可直接提取的字幕流

章节来源
- [models.py:19-182](file://src/subtitle_pipeline/models.py#L19-L182)

### 配置与清单（config.py、manifest_tools.py、jobs.example.toml）
- 配置加载
  - load_jobs：解析 TOML，合并 defaults 与 job 级覆盖，构建 JobConfig 列表
  - build_job_config：将相对路径解析为绝对路径，合并 Whisper/OpenAI 默认值
- 清单生成
  - discover_videos：扫描目录中的视频文件
  - build_batch_manifest/build_single_manifest：生成 TOML 清单，支持默认参数与覆盖
- 示例清单
  - jobs.example.toml：展示常用选项，如音频采样率、声道数、渲染开关、TTS 参数等

章节来源
- [config.py:10-183](file://src/subtitle_pipeline/config.py#L10-L183)
- [manifest_tools.py:112-257](file://src/subtitle_pipeline/manifest_tools.py#L112-L257)
- [jobs.example.toml:1-70](file://jobs.example.toml#L1-L70)

### 命令行与 Web UI（cli.py、webapp.py）
- CLI
  - run：加载清单并逐个执行作业，打印结果路径
  - inspect：探测视频字幕流并输出 JSON
  - scan：扫描目录生成批量清单
- Web UI
  - 提供上传视频、保存 API 密钥、生成清单、批量运行、停止运行、查看日志等接口
  - inspect_video/list_videos 等接口用于前端展示与操作

章节来源
- [cli.py:17-114](file://src/subtitle_pipeline/cli.py#L17-L114)
- [webapp.py:140-800](file://src/subtitle_pipeline/webapp.py#L140-L800)

## 依赖关系分析
- 模块耦合
  - pipeline.py 依赖 ffmpeg_tools.py（媒体探测、封装）、subtitles.py（字幕解析/规范化）、models.py（数据结构）
  - cli.py/webapp.py 依赖 config.py（清单加载）、manifest_tools.py（清单生成）、pipeline.py（执行）
- 外部依赖
  - FFmpeg/ffprobe：必须在 PATH 或清单中显式指定
  - Python 3.11+、可选 whisperx、OpenAI API Key（翻译/配音）

```mermaid
graph LR
CLI["cli.py"] --> CFG["config.py"]
CLI --> PIPE["pipeline.py"]
WEB["webapp.py"] --> CFG
WEB --> PIPE
PIPE --> FFM["ffmpeg_tools.py"]
PIPE --> SUB["subtitles.py"]
CFG --> MOD["models.py"]
MAN["manifest_tools.py"] --> MOD
```

图表来源
- [cli.py:8-14](file://src/subtitle_pipeline/cli.py#L8-L14)
- [webapp.py:17-36](file://src/subtitle_pipeline/webapp.py#L17-L36)
- [pipeline.py:19-41](file://src/subtitle_pipeline/pipeline.py#L19-L41)
- [ffmpeg_tools.py:9](file://src/subtitle_pipeline/ffmpeg_tools.py#L9)
- [subtitles.py:7](file://src/subtitle_pipeline/subtitles.py#L7)
- [config.py:7](file://src/subtitle_pipeline/config.py#L7)
- [manifest_tools.py:7](file://src/subtitle_pipeline/manifest_tools.py#L7)

章节来源
- [pyproject.toml:12-13](file://pyproject.toml#L12-L13)

## 性能考虑
- 命令执行与输出解析
  - 统一的命令执行器按多编码解码，避免乱码导致的解析失败
  - 建议在高并发场景下控制同时运行的子进程数量，避免磁盘与 CPU 抢占
- 音频参数
  - 采样率与声道数影响转写与 TTS 性能，建议根据目标设备与网络条件权衡
  - 配音阶段可选择 AAC 等高效音频编码
- 输出策略
  - 硬字幕适合广泛播放环境，软字幕便于切换语言但需要播放器支持
  - MP4 容器启用 faststart 可改善在线播放体验
- 断点续跑
  - 通过比较依赖文件修改时间决定是否重跑，减少重复计算
  - 复用配音产物可显著缩短后续批次运行时间

## 故障排除指南
- 外部工具缺失
  - 现象：提示找不到 ffmpeg/ffprobe
  - 处理：将二进制加入 PATH，或在清单中显式指定路径
- 输入路径不可读/权限不足
  - 现象：提示无法读取输入路径
  - 处理：检查文件是否存在、共享权限、UNC 路径访问权限
- ffprobe 输出为空或非 JSON
  - 现象：媒体探测失败
  - 处理：确认输入文件完整、编码格式受支持；检查 ffprobe 版本
- 无可用文本字幕但强制提取
  - 现象：subtitle_mode=extract 且无文本字幕
  - 处理：系统会自动降级为 auto 模式；或手动添加字幕
- 翻译/配音 API 失败
  - 现象：OpenAI API 报错
  - 处理：检查 API Key、网络连通性、配额与速率限制
- Web UI 无法启动
  - 现象：端口占用或依赖未安装
  - 处理：更换端口、确认 Python 环境与依赖

章节来源
- [ffmpeg_tools.py:16-22](file://src/subtitle_pipeline/ffmpeg_tools.py#L16-L22)
- [ffmpeg_tools.py:43-49](file://src/subtitle_pipeline/ffmpeg_tools.py#L43-L49)
- [webapp.py:1059-1080](file://src/subtitle_pipeline/webapp.py#L1059-L1080)

## 结论
本项目以 FFmpeg/ffprobe 为核心，结合本地化字幕处理与 AI 配音能力，提供了从媒体探测、字幕提取/转写、翻译、配音到硬软字幕输出的完整流水线。通过 CLI 与 Web UI，用户可以灵活地批量处理视频，利用断点续跑与产物复用机制提升效率。建议在生产环境中关注工具链可用性、输入权限与 API 配额，并根据目标平台选择合适的输出策略与编码参数。

## 附录

### 命令行参数详解（CLI）
- run 子命令
  - 参数：manifest（清单路径）、--job（可选，按 ID 运行单个作业）
  - 行为：加载清单 → 逐个执行作业 → 打印 source_srt/target_srt 路径
- inspect 子命令
  - 参数：video（视频路径）、--ffprobe-bin（可选，ffprobe 路径）
  - 行为：探测媒体 → 检测字幕流 → 输出包含字幕流信息的 JSON
- scan 子命令
  - 参数：input_dir（输入目录）、manifest（输出清单路径）、--output-root（输出根目录）
  - 行为：扫描目录 → 生成批量清单

章节来源
- [cli.py:17-114](file://src/subtitle_pipeline/cli.py#L17-L114)

### 关键配置项说明（节选）
- 媒体与字幕
  - subtitle_mode：auto/extract，自动选择或强制提取
  - source_language/target_language：源语言与目标语言
- 音频与 TTS
  - audio_sample_rate/audio_channels：音频采样率与声道数
  - tts_provider/tts_model/tts_voice/tts_voice_profile：TTS 提供商与声音配置
- 渲染与输出
  - render_dubbed_video/render_hard_subtitle_video/render_soft_subtitle_video：是否生成对应产物
  - output_container/soft_subtitle_container：输出容器与软字幕容器
  - overlay_subtitles/mask_mode：字幕覆盖与遮罩模式

章节来源
- [jobs.example.toml:1-70](file://jobs.example.toml#L1-L70)
- [models.py:45-146](file://src/subtitle_pipeline/models.py#L45-L146)