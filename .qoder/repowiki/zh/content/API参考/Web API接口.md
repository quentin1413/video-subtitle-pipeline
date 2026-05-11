# Web API接口

<cite>
**本文档引用的文件**
- [webapp.py](file://src/subtitle_pipeline/webapp.py)
- [app.js](file://src/subtitle_pipeline/webui/app.js)
- [index.html](file://src/subtitle_pipeline/webui/index.html)
- [styles.css](file://src/subtitle_pipeline/webui/styles.css)
- [cli.py](file://src/subtitle_pipeline/cli.py)
- [config.py](file://src/subtitle_pipeline/config.py)
- [models.py](file://src/subtitle_pipeline/models.py)
- [local_env.py](file://src/subtitle_pipeline/local_env.py)
- [pipeline.py](file://src/subtitle_pipeline/pipeline.py)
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
本文件为视频字幕处理系统的Web API接口文档，涵盖HTTP端点、请求参数、响应格式、Web UI交互、媒体资源服务、认证与安全、错误码定义、前端JavaScript API使用方法与事件处理机制，以及测试与调试指南。系统采用本地浏览器界面与后端HTTP服务结合的方式，通过静态资源托管与RESTful API实现完整的批处理与单视频审核流程。

## 项目结构
Web API相关的核心文件组织如下：
- 后端HTTP服务：`src/subtitle_pipeline/webapp.py`
- 前端静态资源：`src/subtitle_pipeline/webui/`（HTML/CSS/JS）
- 命令行工具：`src/subtitle_pipeline/cli.py`
- 配置解析与模型：`src/subtitle_pipeline/config.py`、`src/subtitle_pipeline/models.py`
- 本地环境变量管理：`src/subtitle_pipeline/local_env.py`
- 处理流水线：`src/subtitle_pipeline/pipeline.py`

```mermaid
graph TB
subgraph "前端"
HTML["index.html"]
CSS["styles.css"]
JS["app.js"]
end
subgraph "后端"
WEBAPP["webapp.py<br/>HTTP服务"]
CONFIG["config.py<br/>配置解析"]
MODELS["models.py<br/>数据模型"]
ENV["local_env.py<br/>本地环境"]
PIPELINE["pipeline.py<br/>处理流水线"]
end
HTML --> JS
JS --> WEBAPP
WEBAPP --> CONFIG
WEBAPP --> MODELS
WEBAPP --> ENV
WEBAPP --> PIPELINE
```

**图表来源**
- [webapp.py](file://src/subtitle_pipeline/webapp.py)
- [app.js](file://src/subtitle_pipeline/webui/app.js)
- [index.html](file://src/subtitle_pipeline/webui/index.html)
- [styles.css](file://src/subtitle_pipeline/webui/styles.css)
- [config.py](file://src/subtitle_pipeline/config.py)
- [models.py](file://src/subtitle_pipeline/models.py)
- [local_env.py](file://src/subtitle_pipeline/local_env.py)
- [pipeline.py](file://src/subtitle_pipeline/pipeline.py)

**章节来源**
- [webapp.py](file://src/subtitle_pipeline/webapp.py)
- [app.js](file://src/subtitle_pipeline/webui/app.js)
- [index.html](file://src/subtitle_pipeline/webui/index.html)
- [styles.css](file://src/subtitle_pipeline/webui/styles.css)
- [cli.py](file://src/subtitle_pipeline/cli.py)
- [config.py](file://src/subtitle_pipeline/config.py)
- [models.py](file://src/subtitle_pipeline/models.py)
- [local_env.py](file://src/subtitle_pipeline/local_env.py)
- [pipeline.py](file://src/subtitle_pipeline/pipeline.py)

## 核心组件
- HTTP服务器与路由：基于Python标准库HTTPServer实现，提供静态资源服务与REST API端点。
- 前端JavaScript控制器：负责UI交互、状态轮询、任务提交、媒体资源预览与音色试听。
- 配置与模型：定义作业配置、路径、字幕与音频参数等数据结构。
- 本地环境管理：读取与写入项目级.env.local文件，注入运行时环境变量。
- 处理流水线：封装字幕提取、转写、翻译、配音、渲染等阶段。

**章节来源**
- [webapp.py](file://src/subtitle_pipeline/webapp.py)
- [app.js](file://src/subtitle_pipeline/webui/app.js)
- [config.py](file://src/subtitle_pipeline/config.py)
- [models.py](file://src/subtitle_pipeline/models.py)
- [local_env.py](file://src/subtitle_pipeline/local_env.py)
- [pipeline.py](file://src/subtitle_pipeline/pipeline.py)

## 架构总览
系统采用浏览器端UI + 本地HTTP后端的服务模式。前端通过AJAX请求后端API，后端根据请求类型调用相应的业务逻辑（如生成清单、运行批处理、列出音色库等），并将状态与结果以JSON返回。媒体资源通过/media端点提供范围请求支持，便于大文件预览与播放。

```mermaid
sequenceDiagram
participant Browser as "浏览器"
participant Frontend as "前端app.js"
participant HTTP as "webapp.py"
participant Config as "config.py"
participant Models as "models.py"
participant Env as "local_env.py"
participant Pipeline as "pipeline.py"
Browser->>Frontend : 打开页面 /index.html
Frontend->>HTTP : GET /api/status
HTTP->>Env : 加载本地环境
HTTP->>HTTP : 组装状态响应
HTTP-->>Frontend : 返回JSON状态
Frontend->>HTTP : POST /api/save_api_key
HTTP->>Env : 写入 .env.local
HTTP-->>Frontend : 返回保存结果
Frontend->>HTTP : POST /api/generate_manifest
HTTP->>Config : 解析清单参数
HTTP->>HTTP : 生成清单/视频列表
HTTP-->>Frontend : 返回清单路径与统计
Frontend->>HTTP : POST /api/run_manifest
HTTP->>Pipeline : 启动批处理线程
HTTP-->>Frontend : 返回执行状态
Frontend->>HTTP : GET /api/media?path=...
HTTP->>HTTP : 范围请求处理与二进制流
HTTP-->>Frontend : 返回媒体片段
```

**图表来源**
- [webapp.py](file://src/subtitle_pipeline/webapp.py)
- [app.js](file://src/subtitle_pipeline/webui/app.js)
- [config.py](file://src/subtitle_pipeline/config.py)
- [models.py](file://src/subtitle_pipeline/models.py)
- [local_env.py](file://src/subtitle_pipeline/local_env.py)
- [pipeline.py](file://src/subtitle_pipeline/pipeline.py)

## 详细组件分析

### HTTP端点定义

#### GET /
- 描述：提供Web UI首页
- 响应：text/html
- 示例响应：页面HTML内容

**章节来源**
- [webapp.py](file://src/subtitle_pipeline/webapp.py)

#### GET /styles.css
- 描述：提供前端样式文件
- 响应：text/css

**章节来源**
- [webapp.py](file://src/subtitle_pipeline/webapp.py)

#### GET /app.js
- 描述：提供前端脚本文件
- 响应：application/javascript

**章节来源**
- [webapp.py](file://src/subtitle_pipeline/webapp.py)

#### GET /api/status
- 描述：获取系统状态、运行标志、最后清单、错误信息、日志与作业列表，以及环境工具可用性与API Key配置状态
- 响应：JSON对象
  - 字段：
    - running: 布尔，是否正在运行
    - stop_requested: 布尔，是否请求停止
    - last_manifest: 字符串，上次清单路径
    - last_error: 字符串，最近错误
    - logs: 数组，日志列表
    - jobs: 数组，作业状态列表
    - environment: 对象，包含工具路径与API Key状态
- 示例响应：见“请求响应示例”

**章节来源**
- [webapp.py](file://src/subtitle_pipeline/webapp.py)

#### GET /api/voice_samples
- 描述：获取音色试听缓存列表
- 响应：JSON对象
  - ok: 布尔
  - samples: 数组，每个元素包含voice、label、available、path、preview_url
- 示例响应：见“请求响应示例”

**章节来源**
- [webapp.py](file://src/subtitle_pipeline/webapp.py)

#### GET /api/local_voices
- 描述：获取本地音色库列表
- 响应：JSON对象
  - ok: 布尔
  - voices: 数组，每个元素包含id、name、path、prompt_text、prompt_lang、size_bytes、preview_url、has_prompt_text
- 示例响应：见“请求响应示例”

**章节来源**
- [webapp.py](file://src/subtitle_pipeline/webapp.py)

#### GET /api/media
- 描述：提供媒体文件预览，支持HTTP Range请求
- 查询参数：
  - path: 字符串，媒体文件路径（支持file://协议与UNC路径）
- 响应：二进制流（媒体文件）
- 错误：400 Bad Request，返回{"error": "..."}，或404 Not Found

**章节来源**
- [webapp.py](file://src/subtitle_pipeline/webapp.py)

#### POST /api/upload_video
- 描述：上传单视频至审核区
- 请求头：
  - X-Filename: 字符串，原始文件名
- 请求体：JSON
  - 无字段要求，内容长度决定上传大小
- 响应：JSON对象
  - ok: 布尔
  - video_path: 字符串，保存路径
  - size_bytes: 整数，文件大小
- 错误：400 Bad Request，返回{"error": "..."}

**章节来源**
- [webapp.py](file://src/subtitle_pipeline/webapp.py)

#### POST /api/save_api_key
- 描述：保存OpenAI API Key到项目本地环境
- 请求体：JSON
  - api_key: 字符串，API Key
- 响应：JSON对象
  - ok: 布尔
- 错误：400 Bad Request，返回{"error": "API key is required."}

**章节来源**
- [webapp.py](file://src/subtitle_pipeline/webapp.py)

#### POST /api/generate_voice_samples
- 描述：生成音色试听缓存（需已保存API Key）
- 请求体：JSON
  - voices: 数组，可选，指定音色列表；为空则生成全部
  - regenerate: 布尔，是否重新生成
- 响应：JSON对象
  - ok: 布尔
  - generated: 数组，已生成的音色列表
  - samples: 数组，更新后的试听列表
- 错误：400 Bad Request，返回{"error": "..."}

**章节来源**
- [webapp.py](file://src/subtitle_pipeline/webapp.py)

#### POST /api/save_local_voice_profile
- 描述：保存本地音色资料（参考音频、提示文本、语言）
- 请求体：JSON
  - path: 字符串，参考音频路径
  - prompt_text: 字符串，提示文本
  - prompt_lang: 字符串，默认"zh"
  - name: 字符串，显示名称
- 响应：JSON对象
  - ok: 布尔
  - profile: 对象，保存的音色资料
  - voices: 数组，更新后的本地音色库
- 错误：400 Bad Request，返回{"error": "..."}

**章节来源**
- [webapp.py](file://src/subtitle_pipeline/webapp.py)

#### POST /api/generate_manifest
- 描述：生成批量任务清单（批量模式）
- 请求体：JSON
  - input_dir: 字符串，视频输入目录
  - recursive_scan: 布尔，是否递归扫描
  - manifest_path: 字符串，清单输出路径
  - output_root: 字符串，输出根目录
  - processed_subfolder_name: 字符串，默认"已处理视频"
  - skipped_subfolder_name: 字符串，默认"未处理视频"
  - skipped_copy_root: 字符串，跳过复制的目标根目录
  - overrides: 对象，全局覆盖参数
  - video_jobs: 数组，每个元素包含id、input_path、selected、overrides
- 响应：JSON对象
  - ok: 布尔
  - manifest_path: 字符串
  - video_count: 整数
  - selected_count: 整数
  - skipped_count: 整数
- 错误：400 Bad Request，返回{"error": "..."}

**章节来源**
- [webapp.py](file://src/subtitle_pipeline/webapp.py)

#### POST /api/list_videos
- 描述：扫描并列出视频（批量模式）
- 请求体：JSON
  - input_dir: 字符串，输入目录
  - recursive_scan: 布尔，是否递归
- 响应：JSON对象
  - ok: 布尔
  - videos: 数组，每个元素包含video_path、file_name、duration_seconds、size_bytes、has_audio、subtitle_stream_count、subtitle_streams、id、relative_path、selected、preview_url
- 错误：400 Bad Request，返回{"error": "..."}

**章节来源**
- [webapp.py](file://src/subtitle_pipeline/webapp.py)

#### POST /api/generate_single_manifest
- 描述：生成单视频任务清单（单视频审核模式）
- 请求体：JSON
  - video_path: 字符串，已上传视频路径
  - manifest_path: 字符串，清单输出路径
  - output_root: 字符串，输出根目录
  - job_id: 字符串，任务ID
  - overrides: 对象，覆盖参数
- 响应：JSON对象
  - ok: 布尔
  - manifest_path: 字符串
  - video_count: 整数（固定为1）
- 错误：400 Bad Request，返回{"error": "..."}

**章节来源**
- [webapp.py](file://src/subtitle_pipeline/webapp.py)

#### POST /api/inspect_video
- 描述：检查视频元信息（时长、音轨、字幕流等）
- 请求体：JSON
  - video_path: 字符串，视频路径
- 响应：JSON对象
  - ok: 布尔
  - inspection: 对象，包含video_path、file_name、duration_seconds、size_bytes、has_audio、subtitle_stream_count、subtitle_streams
- 错误：400 Bad Request，返回{"error": "..."}

**章节来源**
- [webapp.py](file://src/subtitle_pipeline/webapp.py)

#### POST /api/run_manifest
- 描述：启动批处理任务
- 请求体：JSON
  - manifest_path: 字符串，清单路径
- 响应：JSON对象
  - ok: 布尔
- 错误：400 Bad Request，返回{"error": "..."}；409 Conflict，返回{"error": "A batch job is already running."}

**章节来源**
- [webapp.py](file://src/subtitle_pipeline/webapp.py)

#### POST /api/stop_run
- 描述：请求停止当前批处理（在当前步骤完成后停止）
- 请求体：JSON
  - 无
- 响应：JSON对象
  - ok: 布尔
- 错误：409 Conflict，返回{"error": "No batch job is currently running."}

**章节来源**
- [webapp.py](file://src/subtitle_pipeline/webapp.py)

#### POST /api/rerun_failed
- 描述：仅重跑上次失败的任务
- 请求体：JSON
  - 无
- 响应：JSON对象
  - ok: 布尔
  - job_count: 整数，重跑任务数量
- 错误：400 Bad Request，返回{"error": "..."}；409 Conflict，返回{"error": "A batch job is already running."}

**章节来源**
- [webapp.py](file://src/subtitle_pipeline/webapp.py)

### 前端JavaScript API与事件处理

#### 基础请求函数
- 函数：request(url, options)
- 功能：封装fetch请求，统一设置Content-Type为application/json，解析JSON响应，非2xx抛出错误
- 返回：Promise<JSON对象>
- 异常：当响应非2xx时，抛出包含error字段的错误

**章节来源**
- [app.js](file://src/subtitle_pipeline/webui/app.js)

#### 状态轮询与UI更新
- 定时器：setInterval(refreshStatus, 2500)
- 刷新函数：refreshStatus()
  - 发送GET /api/status
  - 更新状态芯片、日志与作业板
  - 错误时显示横幅提示

**章节来源**
- [app.js](file://src/subtitle_pipeline/webui/app.js)

#### 关键交互流程
- 保存API Key：saveApiKey()
  - POST /api/save_api_key
  - 成功后刷新音色试听与状态
- 扫描批量视频：scanBatchVideos()
  - POST /api/list_videos
  - 收集模板覆盖参数，渲染视频列表与预览
- 生成清单：generateCurrentManifest()
  - 单视频：POST /api/generate_single_manifest
  - 批量：POST /api/generate_manifest
- 启动批处理：runCurrentManifest()
  - POST /api/run_manifest
- 停止批处理：stopRun()
  - POST /api/stop_run
- 重跑失败：rerunFailedJobs()
  - POST /api/rerun_failed
- 音色试听：loadVoiceSamples()、generateVoiceSamples()、loadLocalVoiceProfiles()、saveLocalVoiceProfile()

**章节来源**
- [app.js](file://src/subtitle_pipeline/webui/app.js)

### 数据模型与配置

#### JobConfig（作业配置）
- 关键字段（节选）：
  - id: 字符串
  - input_path: 路径
  - output_root: 路径
  - subtitle_mode: 字符串，默认"auto"
  - transcriber: 字符串，默认"whisperx_cli"
  - translator: 字符串，默认"openai_chat"
  - source_language: 字符串，默认"zh"
  - target_language: 字符串，默认"en"
  - render_hard_subtitle_video: 布尔
  - render_soft_subtitle_video: 布尔
  - render_dubbed_video: 布尔
  - overlay_subtitles: 布尔
  - mask_mode: 字符串，默认"none"
  - mask_bottom_ratio: 浮点数，默认0.18
  - audio_mix_mode: 字符串，默认"keep_original"
  - original_audio_volume: 浮点数，默认0.12
  - tts_provider: 字符串，默认"openai_speech"
  - tts_model: 字符串，默认"gpt-4o-mini-tts"
  - tts_voice: 字符串，默认"cedar"
  - tts_voice_profile: 字符串，默认"cinematic_baritone"
  - tts_gain: 浮点数，默认2.5
  - gptsovits_api_url: 字符串，默认"http://127.0.0.1:9880/tts"
  - gptsovits_ref_audio_path: 字符串
  - gptsovits_prompt_text: 字符串
  - gptsovits_prompt_lang: 字符串，默认"zh"
  - gptsovits_text_lang: 字符串
  - gptsovits_text_split_method: 字符串，默认"cut5"
  - gptsovits_speed_factor: 浮点数，默认1.0
  - qa_dual_voice_mode: 字符串，默认"auto"
  - qa_question_tts_voice: 字符串，默认"shimmer"
  - qa_answer_tts_voice: 字符串，默认"cedar"
  - enable_audio_separation: 布尔
  - keep_separated_bgm_for_mix: 布尔
  - use_separated_vocal_as_reference: 布尔
  - separated_bgm_volume: 浮点数，默认0.3
  - auto_skip_music_only: 布尔
  - music_skip_copy_root: 路径
  - music_skip_relative_to: 路径
  - music_skip_subfolder_name: 字符串，默认"无需处理"

**章节来源**
- [models.py](file://src/subtitle_pipeline/models.py)
- [config.py](file://src/subtitle_pipeline/config.py)

### 认证机制、安全与访问控制
- 认证方式：无内置认证。API Key通过本地文件保存，供后续处理阶段使用。
- 安全措施：
  - 本地环境文件写入与读取，避免在进程外暴露敏感信息
  - 媒体文件访问通过路径校验与范围请求限制
  - 前端仅通过受控端点访问资源
- 访问控制：当前实现未包含用户身份验证与授权逻辑，建议在生产环境中增加鉴权层（如Bearer Token或Cookie会话）。

**章节来源**
- [webapp.py](file://src/subtitle_pipeline/webapp.py)
- [local_env.py](file://src/subtitle_pipeline/local_env.py)

### 错误码定义
- 400 Bad Request：请求体缺失、参数无效、文件不可读、API Key缺失等
- 404 Not Found：静态资源不存在、端点不存在
- 409 Conflict：批处理已在运行或无批处理在运行
- 其他：由HTTP服务器默认行为或网络异常导致

**章节来源**
- [webapp.py](file://src/subtitle_pipeline/webapp.py)

### 请求响应示例
以下为常见端点的示例响应结构（字段示意）：

- GET /api/status
  - {
      "running": true,
      "stop_requested": false,
      "last_manifest": "C:/.../batch_jobs.toml",
      "last_error": "",
      "logs": ["..."],
      "jobs": [{"id":"...","status":"running","current_stage":"...","message":"...","stages":[],"artifacts":{}}],
      "environment": {
        "ffmpeg": "C:/.../ffmpeg.exe",
        "ffprobe": "C:/.../ffprobe.exe",
        "whisperx": "C:/.../whisperx.exe",
        "api_key_configured": true,
        "api_key_source": ".env.local",
        "api_key_suffix": "xxxx"
      }
    }

- GET /api/voice_samples
  - {
      "ok": true,
      "samples": [
        {
          "voice": "shimmer",
          "label": "治愈柔和女声",
          "available": true,
          "path": "F:/.../voice_samples/shimmer.mp3",
          "preview_url": "/api/media?path=F%3A%5C...%5Cvoice_samples%5Cshimmer.mp3"
        }
      ]
    }

- GET /api/local_voices
  - {
      "ok": true,
      "voices": [
        {
          "id": "f:...\\main.wav",
          "name": "默认参考音",
          "path": "F:/.../main.wav",
          "prompt_text": "示例提示文本",
          "prompt_lang": "zh",
          "size_bytes": 123456,
          "preview_url": "/api/media?path=F%3A%5C...%5Cmain.wav",
          "has_prompt_text": true
        }
      ]
    }

- POST /api/upload_video
  - {
      "ok": true,
      "video_path": "F:/.../20241201_123456_video.mp4",
      "size_bytes": 123456789
    }

- POST /api/generate_manifest
  - {
      "ok": true,
      "manifest_path": "F:/.../batch_jobs.toml",
      "video_count": 10,
      "selected_count": 8,
      "skipped_count": 2
    }

- POST /api/run_manifest
  - {"ok": true}

- GET /api/media
  - 二进制流（媒体文件）

**章节来源**
- [webapp.py](file://src/subtitle_pipeline/webapp.py)

## 依赖关系分析

```mermaid
graph TB
APP["app.js"]
WEB["webapp.py"]
CFG["config.py"]
MOD["models.py"]
ENV["local_env.py"]
PIPE["pipeline.py"]
APP --> WEB
WEB --> CFG
WEB --> MOD
WEB --> ENV
WEB --> PIPE
```

**图表来源**
- [app.js](file://src/subtitle_pipeline/webui/app.js)
- [webapp.py](file://src/subtitle_pipeline/webapp.py)
- [config.py](file://src/subtitle_pipeline/config.py)
- [models.py](file://src/subtitle_pipeline/models.py)
- [local_env.py](file://src/subtitle_pipeline/local_env.py)
- [pipeline.py](file://src/subtitle_pipeline/pipeline.py)

**章节来源**
- [app.js](file://src/subtitle_pipeline/webui/app.js)
- [webapp.py](file://src/subtitle_pipeline/webapp.py)
- [config.py](file://src/subtitle_pipeline/config.py)
- [models.py](file://src/subtitle_pipeline/models.py)
- [local_env.py](file://src/subtitle_pipeline/local_env.py)
- [pipeline.py](file://src/subtitle_pipeline/pipeline.py)

## 性能考虑
- 媒体预览：/api/media支持HTTP Range请求，前端可利用此特性实现渐进式加载与播放。
- 轮询频率：前端每2.5秒刷新一次状态，可根据网络与负载适当调整。
- 批处理并发：后端使用线程启动批处理，避免阻塞其他请求；建议在生产环境引入队列与限流。
- 静态资源：缓存控制头设置为no-store/no-cache，确保前端获取最新资源。

[本节为通用指导，无需特定文件引用]

## 故障排除指南
- API Key未配置
  - 症状：生成音色试听时报错
  - 处理：先调用POST /api/save_api_key保存Key，再生成试听
- 批处理冲突
  - 症状：409 Conflict
  - 处理：等待当前批处理结束或调用POST /api/stop_run请求停止
- 文件不可读
  - 症状：400 Bad Request，错误信息包含路径
  - 处理：检查路径权限与UNC共享可用性
- 媒体预览空白
  - 症状：/api/media返回空或错误
  - 处理：确认路径编码正确，使用file://协议时注意UNC格式

**章节来源**
- [webapp.py](file://src/subtitle_pipeline/webapp.py)

## 结论
本Web API为本地视频字幕处理提供了完整的前端交互与后端服务接口，支持从视频上传、清单生成、批处理执行到媒体预览的全流程。当前实现未包含内置认证机制，建议在部署到公网或多人共享环境时增加鉴权与访问控制。通过合理的错误处理与前端轮询策略，系统能够稳定地支撑批量与单视频处理场景。

[本节为总结性内容，无需特定文件引用]

## 附录

### WebSocket与实时通信
- 当前实现未包含WebSocket或长轮询机制。前端通过定时轮询/请求获取状态更新。若需实时推送，可在后端引入WebSocket或Server-Sent Events（SSE）并在前端相应处理。

[本节为概念性说明，无需特定文件引用]

### API测试与调试
- 使用浏览器开发者工具Network面板观察请求与响应
- 在Console中直接调用前端request函数进行端点测试
- 通过GET /api/status观察系统状态变化
- 使用curl或Postman验证各端点的请求格式与响应结构

[本节为通用指导，无需特定文件引用]