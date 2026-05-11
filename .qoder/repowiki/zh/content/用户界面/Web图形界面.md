# Web图形界面

<cite>
**本文档引用的文件**
- [index.html](file://src/subtitle_pipeline/webui/index.html)
- [app.js](file://src/subtitle_pipeline/webui/app.js)
- [styles.css](file://src/subtitle_pipeline/webui/styles.css)
- [webapp.py](file://src/subtitle_pipeline/webapp.py)
- [config.py](file://src/subtitle_pipeline/config.py)
- [manifest_tools.py](file://src/subtitle_pipeline/manifest_tools.py)
- [models.py](file://src/subtitle_pipeline/models.py)
- [pipeline.py](file://src/subtitle_pipeline/pipeline.py)
- [launch_gui.ps1](file://scripts/launch_gui.ps1)
- [launch_gui.cmd](file://launch_gui.cmd)
- [README.md](file://README.md)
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
本指南面向视频字幕处理管道的Web图形界面（Browser UI），帮助用户通过浏览器完成从API密钥配置、视频上传、批处理清单生成到处理进度监控的全流程操作。相比CLI，Web界面提供：
- 可视化操作与实时反馈
- 交互式参数面板与输出预览
- 实时状态栏、作业板与日志
- 批量视频扫描与逐条设置
- 音色试听与本地音色库管理
- 停止/重跑失败任务等控制能力

## 项目结构
Web界面由前端静态资源与后端HTTP服务组成，后端负责业务逻辑与与底层管道交互。

```mermaid
graph TB
subgraph "浏览器端"
UI["index.html<br/>界面布局"]
JS["app.js<br/>前端逻辑"]
CSS["styles.css<br/>样式"]
end
subgraph "后端服务"
WEBAPP["webapp.py<br/>HTTP服务/路由"]
CONFIG["config.py<br/>加载Manifest"]
MANTOOLS["manifest_tools.py<br/>构建Manifest"]
MODELS["models.py<br/>数据模型"]
PIPELINE["pipeline.py<br/>执行流水线"]
end
UI --> JS
JS --> WEBAPP
WEBAPP --> CONFIG
WEBAPP --> MANTOOLS
WEBAPP --> MODELS
WEBAPP --> PIPELINE
```

图表来源
- [index.html:1-872](file://src/subtitle_pipeline/webui/index.html#L1-L872)
- [app.js:1-2710](file://src/subtitle_pipeline/webui/app.js#L1-L2710)
- [styles.css:1-946](file://src/subtitle_pipeline/webui/styles.css#L1-L946)
- [webapp.py:1-1242](file://src/subtitle_pipeline/webapp.py#L1-L1242)
- [config.py:1-183](file://src/subtitle_pipeline/config.py#L1-L183)
- [manifest_tools.py:1-257](file://src/subtitle_pipeline/manifest_tools.py#L1-L257)
- [models.py:1-182](file://src/subtitle_pipeline/models.py#L1-L182)
- [pipeline.py:1-934](file://src/subtitle_pipeline/pipeline.py#L1-L934)

章节来源
- [index.html:1-872](file://src/subtitle_pipeline/webui/index.html#L1-L872)
- [app.js:1-2710](file://src/subtitle_pipeline/webui/app.js#L1-L2710)
- [styles.css:1-946](file://src/subtitle_pipeline/webui/styles.css#L1-L946)
- [webapp.py:1-1242](file://src/subtitle_pipeline/webapp.py#L1-L1242)

## 核心组件
- 前端界面（index.html + app.js + styles.css）：提供API密钥配置、模式切换、批量/单视频参数面板、输出预览、执行按钮与状态展示。
- 后端HTTP服务（webapp.py）：提供静态资源服务与REST接口，负责状态查询、上传、Manifest生成、批处理启动/停止、重跑失败任务、音色试听与本地音色库管理等。
- 配置与模型（config.py, models.py）：解析Manifest、构建JobConfig对象，定义数据结构。
- 清单工具（manifest_tools.py）：将视频列表与覆盖参数转换为TOML格式的Manifest。
- 流水线（pipeline.py）：执行具体步骤（提取/转写、翻译、配音、硬/软字幕输出）并上报进度。

章节来源
- [webapp.py:140-463](file://src/subtitle_pipeline/webapp.py#L140-L463)
- [config.py:10-183](file://src/subtitle_pipeline/config.py#L10-L183)
- [manifest_tools.py:122-257](file://src/subtitle_pipeline/manifest_tools.py#L122-L257)
- [models.py:46-182](file://src/subtitle_pipeline/models.py#L46-L182)
- [pipeline.py:55-200](file://src/subtitle_pipeline/pipeline.py#L55-L200)

## 架构总览
浏览器通过XHR调用后端接口，后端根据请求执行相应动作（如生成Manifest、启动批处理、停止运行、列出音色等），并将状态、日志与作业板信息返回前端，前端实时更新界面。

```mermaid
sequenceDiagram
participant Browser as "浏览器"
participant Front as "前端(app.js)"
participant API as "后端(webapp.py)"
participant Pipe as "流水线(pipeline.py)"
Browser->>Front : 打开页面
Front->>API : GET /api/status
API-->>Front : 返回环境/状态/日志/作业板
Front->>API : POST /api/save_api_key
API-->>Front : 保存成功
Front->>API : POST /api/list_videos
API-->>Front : 返回批量视频列表
Front->>API : POST /api/generate_manifest
API-->>Front : 返回Manifest路径与统计
Front->>API : POST /api/run_manifest
API->>Pipe : 启动批处理
Pipe-->>API : 进度回调/状态更新
API-->>Front : 状态/日志/作业板轮询更新
Front->>API : POST /api/stop_run
API-->>Front : 停止请求已接收
```

图表来源
- [app.js:384-568](file://src/subtitle_pipeline/webui/app.js#L384-L568)
- [webapp.py:140-463](file://src/subtitle_pipeline/webapp.py#L140-L463)
- [pipeline.py:971-1040](file://src/subtitle_pipeline/pipeline.py#L971-L1040)

## 详细组件分析

### 前端界面布局与交互
- 顶部英雄区：步骤引导、快速入门、形态说明。
- 状态栏：FFmpeg/FFprobe/API Key/队列状态。
- 项目密钥：保存到项目目录的.env.local。
- 处理模式：单视频审核模式与批量处理模式切换。
- 批量输入与输出：视频目录、Manifest路径、输出根目录、已处理/未处理子目录、递归扫描、自动跳过纯音乐、翻译模式与分块大小等。
- 单视频审核区：上传本地视频、检查源视频信息、输出预览。
- 字幕来源与处理停靠点：字幕获取方式、是否翻译、处理到哪一步停止。
- 视频类型与输出预设：内容预设（如“治愈女声旁白+英文字幕”）、是否生成英文配音、音色/风格、原音轨保留策略。
- 字幕与遮盖策略：源/目标语言、遮盖模式（黑条/模糊/无）、底部遮盖比例、叠加英文字幕、覆盖已有产物。
- 英文配音与音轨：TTS提供方（OpenAI/GPT-SoVITS）、音色/风格、时间对齐、英文配音音量、音频混音策略、本地人声/BGM分离、问答双声线等。
- 音色试听库：生成当前音色试听、生成全部音色试听、刷新列表、播放本地缓存。
- 执行区：生成当前任务、开始处理当前任务、停止当前批处理、仅重跑失败任务、刷新状态。

章节来源
- [index.html:1-872](file://src/subtitle_pipeline/webui/index.html#L1-L872)
- [styles.css:1-946](file://src/subtitle_pipeline/webui/styles.css#L1-L946)

### 前端JavaScript逻辑（app.js）
- 全局状态与DOM元素绑定：API Key、处理模式、批量/单视频参数、输出预览、音色试听等。
- 事件监听：保存API Key、扫描批量视频、生成Manifest、运行/停止/重跑失败、刷新状态、参数变更联动等。
- 与后端通信：request函数封装fetch，统一处理响应与错误提示。
- 状态轮询：定时刷新状态，更新日志与作业板。
- 批量快捷设置：将主表单中的常用参数快速应用到当前选中视频。
- 本地音色库：加载/保存/应用本地音色预设，支持GPT-SoVITS本地API与OpenAI音色选项切换。

章节来源
- [app.js:1-2710](file://src/subtitle_pipeline/webui/app.js#L1-L2710)

### 后端HTTP服务（webapp.py）
- 静态资源：提供index.html、styles.css、app.js。
- 接口：
  - GET /api/status：返回运行状态、日志、作业板、环境信息（FFmpeg/FFprobe/API Key）。
  - POST /api/save_api_key：保存OpenAI API Key到.env.local。
  - POST /api/list_videos：扫描视频目录，返回视频列表（含预览URL、相对路径、是否选中等）。
  - POST /api/generate_manifest：生成批量Manifest（支持递归扫描、自动跳过纯音乐、输出布局覆盖等）。
  - POST /api/generate_single_manifest：生成单视频Manifest。
  - POST /api/run_manifest：启动批处理，后台线程执行。
  - POST /api/stop_run：请求停止当前批处理。
  - POST /api/rerun_failed：仅重跑失败任务。
  - GET /api/voice_samples：列出音色试听缓存。
  - POST /api/generate_voice_samples：生成音色试听缓存。
  - POST /api/local_voices：列出本地音色库。
  - POST /api/save_local_voice_profile：保存本地音色资料。
  - GET /api/media：提供媒体文件（视频/音频）范围读取。
- 状态管理：AppState维护日志、运行状态、作业板、最后错误等，支持并发安全。
- 进度回调：将流水线进度映射为前端可见的状态与日志。

章节来源
- [webapp.py:140-463](file://src/subtitle_pipeline/webapp.py#L140-L463)
- [webapp.py:851-944](file://src/subtitle_pipeline/webapp.py#L851-L944)
- [webapp.py:971-1040](file://src/subtitle_pipeline/webapp.py#L971-L1040)
- [webapp.py:1209-1235](file://src/subtitle_pipeline/webapp.py#L1209-L1235)

### 清单生成与配置（manifest_tools.py, config.py）
- 清单生成：将视频列表与覆盖参数渲染为TOML格式，支持全局默认、WhisperX/OpenAI默认、作业级覆盖、强制作业ID等。
- 配置解析：加载Manifest并构建JobConfig对象，包含字幕、翻译、TTS、音频分离、音乐跳过等全部参数。

章节来源
- [manifest_tools.py:122-257](file://src/subtitle_pipeline/manifest_tools.py#L122-L257)
- [config.py:10-183](file://src/subtitle_pipeline/config.py#L10-L183)

### 流水线执行（pipeline.py）
- 执行流程：输入检查、音乐类视频自动跳过、字幕提取/转写、翻译、配音、硬/软字幕输出、元数据写入。
- 进度回调：将每个阶段的状态与消息传递给前端，前端实时更新作业板。
- 取消机制：支持用户请求停止，流水线在当前步骤完成后退出。

章节来源
- [pipeline.py:55-200](file://src/subtitle_pipeline/pipeline.py#L55-L200)
- [pipeline.py:971-1040](file://src/subtitle_pipeline/pipeline.py#L971-L1040)

## 依赖关系分析
- 前端依赖后端接口：所有操作均通过XHR调用后端路由实现。
- 后端依赖流水线：批处理启动后，后端通过pipeline模块执行具体步骤并上报进度。
- 配置与清单：后端读取Manifest并构建JobConfig，驱动流水线行为。
- 音色与本地音色库：前端与后端共同维护音色试听缓存与本地音色资料。

```mermaid
graph LR
APPJS["app.js"] --> WEBAPP["webapp.py"]
WEBAPP --> CONFIG["config.py"]
WEBAPP --> MANTOOLS["manifest_tools.py"]
WEBAPP --> MODELS["models.py"]
WEBAPP --> PIPELINE["pipeline.py"]
INDEX["index.html"] --> APPJS
STYLES["styles.css"] --> INDEX
```

图表来源
- [app.js:1-2710](file://src/subtitle_pipeline/webui/app.js#L1-L2710)
- [webapp.py:1-1242](file://src/subtitle_pipeline/webapp.py#L1-L1242)
- [config.py:1-183](file://src/subtitle_pipeline/config.py#L1-L183)
- [manifest_tools.py:1-257](file://src/subtitle_pipeline/manifest_tools.py#L1-L257)
- [models.py:1-182](file://src/subtitle_pipeline/models.py#L1-L182)
- [pipeline.py:1-934](file://src/subtitle_pipeline/pipeline.py#L1-L934)
- [index.html:1-872](file://src/subtitle_pipeline/webui/index.html#L1-L872)
- [styles.css:1-946](file://src/subtitle_pipeline/webui/styles.css#L1-L946)

## 性能考虑
- 批量处理：建议先在单视频审核模式确认效果，再批量运行，减少失败重跑成本。
- 翻译模式：整份文件一次性翻译（whole_file）为默认推荐，分块翻译（chunked）适用于超长字幕文件。
- 音色试听：首次生成会消耗一次API，后续直接播放本地缓存，避免重复调用。
- 输出布局：中间文件与最终成品分离存放，避免成品目录混乱。
- 本地音色库：通过本地音色库减少远程API调用，提升稳定性与速度。

## 故障排除指南
- API Key未配置：前端状态栏显示API Key未配置，需先保存API Key。
- FFmpeg/FFprobe不可用：状态栏显示工具状态为“checking”，需确保工具在PATH中。
- 批处理无法启动：检查Manifest是否存在、输入视频路径是否可读、是否已有批处理在运行。
- 停止批处理：点击“停止当前批处理”，当前步骤完成后会暂停。
- 仅重跑失败任务：点击“仅重跑失败任务”，后端会重新加载上次Manifest并仅运行失败作业。
- 日志查看：前端日志面板实时显示后端日志，便于定位问题。

章节来源
- [webapp.py:466-486](file://src/subtitle_pipeline/webapp.py#L466-L486)
- [webapp.py:334-342](file://src/subtitle_pipeline/webapp.py#L334-L342)
- [webapp.py:344-387](file://src/subtitle_pipeline/webapp.py#L344-L387)

## 结论
Web图形界面提供了可视化的视频字幕处理体验，结合后端的实时状态与日志、作业板，使用户能够高效地完成从API密钥配置、视频上传、清单生成到批处理执行与结果监控的全流程。相比CLI，Web界面更适合非技术用户与团队协作场景，具备更强的操作直观性与反馈能力。

## 附录

### 使用示例：从API密钥设置到结果下载的全过程
1. 启动本地UI
   - 在PowerShell中运行：`F:\Codex_Project\Video_Subtitle_Pipeline\launch_gui.cmd`
   - 或执行：`F:\Codex_Project\Video_Subtitle_Pipeline\scripts\launch_gui.ps1`
   - 默认访问地址：http://127.0.0.1:8765

2. 保存OpenAI API Key
   - 在“项目密钥”区域输入API Key，点击“保存到项目”。

3. 选择视频目录
   - 在“批量输入与输出”区域设置“视频目录”，可为本地路径、映射盘或UNC路径。

4. 生成Manifest
   - 点击“扫描并加载批量视频”，勾选要处理的视频，点击“生成当前任务”。

5. 开始批处理
   - 确认参数后，点击“开始处理当前任务”，观察状态栏、日志与作业板。

6. 停止/重跑
   - 如需停止，点击“停止当前批处理”；如需重跑失败任务，点击“仅重跑失败任务”。

7. 查看结果
   - 成品视频位于“已处理视频”目录下，中间产物位于对应作业的`_work`目录。

章节来源
- [README.md:110-121](file://README.md#L110-L121)
- [launch_gui.ps1:1-34](file://scripts/launch_gui.ps1#L1-L34)
- [launch_gui.cmd:1-16](file://launch_gui.cmd#L1-L16)

### 界面定制选项与最佳实践
- 翻译模式：整份文件一次性翻译为默认推荐；分块翻译适用于超长字幕文件。
- 输出预设：按视频氛围选择预设（如“治愈女声旁白+英文字幕”），再微调参数。
- 遮盖策略：默认针对抖音式底部字幕场景，可选择黑条或模糊遮盖。
- 英文配音：可选择OpenAI或本地GPT-SoVITS，支持问答双声线与本地人声/BGM分离。
- 音色试听：首次生成会消耗一次API，后续播放本地缓存。
- 最佳实践：先单视频审核，确认效果后再批量处理；合理设置翻译分块大小；使用本地音色库减少API调用。

章节来源
- [index.html:144-175](file://src/subtitle_pipeline/webui/index.html#L144-L175)
- [index.html:350-380](file://src/subtitle_pipeline/webui/index.html#L350-L380)
- [index.html:425-583](file://src/subtitle_pipeline/webui/index.html#L425-L583)
- [README.md:161-175](file://README.md#L161-L175)