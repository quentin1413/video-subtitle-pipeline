# CLI命令参考

<cite>
**本文档引用的文件**
- [cli.py](file://src/subtitle_pipeline/cli.py)
- [__main__.py](file://src/subtitle_pipeline/__main__.py)
- [pipeline.py](file://src/subtitle_pipeline/pipeline.py)
- [manifest_tools.py](file://src/subtitle_pipeline/manifest_tools.py)
- [ffmpeg_tools.py](file://src/subtitle_pipeline/ffmpeg_tools.py)
- [config.py](file://src/subtitle_pipeline/config.py)
- [README.md](file://README.md)
- [DOCUMENTATION.md](file://DOCUMENTATION.md)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构概览](#架构概览)
5. [详细组件分析](#详细组件分析)
6. [依赖分析](#依赖分析)
7. [性能考虑](#性能考虑)
8. [故障排除指南](#故障排除指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介

本文档为视频字幕管道项目的CLI命令行接口提供详细的命令参考文档。该CLI提供了三个核心子命令：`run`、`scan`、`inspect`，用于批量处理视频字幕、生成批处理清单和检查视频字幕流。

该项目是一个面向Windows的本地优先视频字幕与配音批处理工具，主要针对从抖音等平台下载的短视频。其核心功能包括字幕提取、语音转写、字幕翻译、英文配音生成、硬字幕和软字幕视频输出等。

## 项目结构

CLI命令行接口位于`src/subtitle_pipeline/cli.py`文件中，采用标准的argparse模式实现。项目采用模块化设计，各个功能模块职责明确：

```mermaid
graph TB
subgraph "CLI层"
CLI[cli.py<br/>命令解析器]
Main[__main__.py<br/>入口点]
end
subgraph "核心功能层"
Config[config.py<br/>配置加载]
Pipeline[pipeline.py<br/>流水线执行]
Manifest[manifest_tools.py<br/>清单生成]
FFmpeg[ffmpeg_tools.py<br/>FFmpeg封装]
end
subgraph "辅助功能层"
LocalEnv[local_env.py<br/>环境变量]
Models[models.py<br/>数据模型]
Transcribers[transcribers.py<br/>语音转写]
Translators[translators.py<br/>字幕翻译]
Dubbing[dubbing.py<br/>配音生成]
Renderer[renderer.py<br/>视频渲染]
end
CLI --> Config
CLI --> Pipeline
CLI --> Manifest
CLI --> FFmpeg
Main --> CLI
```

**图表来源**
- [cli.py:17-41](file://src/subtitle_pipeline/cli.py#L17-L41)
- [__main__.py:1-6](file://src/subtitle_pipeline/__main__.py#L1-L6)

**章节来源**
- [cli.py:1-114](file://src/subtitle_pipeline/cli.py#L1-L114)
- [__main__.py:1-6](file://src/subtitle_pipeline/__main__.py#L1-L6)

## 核心组件

CLI命令行接口的核心组件包括：

### 命令解析器
- 支持三个子命令：`run`、`scan`、`inspect`
- 每个命令都有明确的参数定义和帮助信息
- 统一的错误处理机制

### 命令执行器
- `run_command`: 执行批处理清单中的作业
- `scan_command`: 扫描目录生成批处理清单
- `inspect_command`: 检查视频字幕流信息

### 错误处理机制
- 捕获并处理多种异常类型
- 提供清晰的错误信息输出
- 返回适当的退出码

**章节来源**
- [cli.py:17-60](file://src/subtitle_pipeline/cli.py#L17-L60)

## 架构概览

CLI命令行接口的整体架构遵循分层设计原则：

```mermaid
sequenceDiagram
participant User as 用户
participant CLI as CLI解析器
participant Command as 命令处理器
participant Pipeline as 流水线引擎
participant FFmpeg as FFmpeg工具
participant Files as 文件系统
User->>CLI : 执行命令
CLI->>CLI : 解析参数
CLI->>Command : 调用相应命令
Command->>Pipeline : 执行业务逻辑
Pipeline->>FFmpeg : 调用外部工具
FFmpeg->>Files : 读写文件
Files-->>FFmpeg : 返回结果
FFmpeg-->>Pipeline : 返回状态
Pipeline-->>Command : 返回处理结果
Command-->>CLI : 返回退出码
CLI-->>User : 输出结果
```

**图表来源**
- [cli.py:44-59](file://src/subtitle_pipeline/cli.py#L44-L59)
- [pipeline.py:55-75](file://src/subtitle_pipeline/pipeline.py#L55-L75)

## 详细组件分析

### run命令参考

#### 功能概述
`run`命令用于执行TOML清单文件中的所有作业，支持选择性执行特定作业。

#### 参数选项
- `manifest` (必需): TOML清单文件路径
- `--job` (可选): 按作业ID执行特定作业

#### 使用示例
```bash
# 执行全部作业
python -m subtitle_pipeline run jobs.example.toml

# 只执行特定作业
python -m subtitle_pipeline run jobs.example.toml --job demo_video
```

#### 执行流程
```mermaid
flowchart TD
Start([开始执行]) --> LoadJobs["加载清单文件"]
LoadJobs --> FilterJob{"指定作业ID?"}
FilterJob --> |是| FilterJobs["过滤特定作业"]
FilterJob --> |否| ProcessAll["处理所有作业"]
FilterJobs --> ValidateJob{"作业存在?"}
ValidateJob --> |否| RaiseError["抛出ValueError"]
ValidateJob --> |是| ProcessJobs["逐个处理作业"]
ProcessAll --> ProcessJobs
ProcessJobs --> PrintStart["打印开始信息"]
PrintStart --> RunJob["执行run_job"]
RunJob --> PrintResults["打印结果路径"]
PrintResults --> NextJob{"还有作业?"}
NextJob --> |是| ProcessJobs
NextJob --> |否| End([执行完成])
RaiseError --> End
```

**图表来源**
- [cli.py:62-75](file://src/subtitle_pipeline/cli.py#L62-L75)
- [config.py:10-20](file://src/subtitle_pipeline/config.py#L10-L20)

#### 返回值
- 成功: 0
- 失败: 1（包含具体错误信息）

#### 错误处理
- 清单文件不存在或格式错误
- 指定的作业ID不存在
- 作业执行过程中的各种异常

**章节来源**
- [cli.py:62-75](file://src/subtitle_pipeline/cli.py#L62-L75)
- [config.py:10-20](file://src/subtitle_pipeline/config.py#L10-L20)

### scan命令参考

#### 功能概述
`scan`命令用于扫描目录中的视频文件并生成批处理清单。

#### 参数选项
- `input_dir` (必需): 包含下载视频的目录路径
- `manifest` (必需): 生成的TOML清单文件路径
- `--output-root` (可选): 嵌入清单中的输出根目录，默认为"output"

#### 使用示例
```bash
python -m subtitle_pipeline scan F:\videos\douyin F:\videos\douyin\batch_jobs.toml
```

#### 执行流程
```mermaid
flowchart TD
Start([开始扫描]) --> ResolvePaths["解析路径"]
ResolvePaths --> ValidateDir{"输入目录存在?"}
ValidateDir --> |否| RaiseFileError["抛出FileNotFoundError"]
ValidateDir --> |是| DiscoverVideos["发现视频文件"]
DiscoverVideos --> CheckVideos{"找到视频?"}
CheckVideos --> |否| RaiseValueError["抛出ValueError"]
CheckVideos --> |是| BuildManifest["构建清单文本"]
BuildManifest --> CreateDir["创建输出目录"]
CreateDir --> WriteManifest["写入清单文件"]
WriteManifest --> PrintSuccess["打印成功信息"]
PrintSuccess --> End([扫描完成])
RaiseFileError --> End
RaiseValueError --> End
```

**图表来源**
- [cli.py:93-109](file://src/subtitle_pipeline/cli.py#L93-L109)
- [manifest_tools.py:112-119](file://src/subtitle_pipeline/manifest_tools.py#L112-L119)

#### 返回值
- 成功: 0
- 失败: 1（包含具体错误信息）

#### 错误处理
- 输入目录不存在或不是目录
- 扫描过程中找不到支持的视频文件
- 文件写入权限问题

**章节来源**
- [cli.py:93-109](file://src/subtitle_pipeline/cli.py#L93-L109)
- [manifest_tools.py:112-119](file://src/subtitle_pipeline/manifest_tools.py#L112-L119)

### inspect命令参考

#### 功能概述
`inspect`命令用于检查视频文件中的字幕流信息。

#### 参数选项
- `video` (必需): 输入视频文件路径
- `--ffprobe-bin` (可选): 使用的ffprobe二进制文件，默认为"ffprobe"

#### 使用示例
```bash
python -m subtitle_pipeline inspect F:\videos\douyin\sample.mp4
```

#### 执行流程
```mermaid
flowchart TD
Start([开始检查]) --> ValidateVideo["验证视频文件"]
ValidateVideo --> VideoExists{"视频文件存在?"}
VideoExists --> |否| RaiseFileError["抛出FileNotFoundError"]
ValidateVideo --> ProbeMedia["探测媒体信息"]
ProbeMedia --> DetectStreams["检测字幕流"]
DetectStreams --> BuildPayload["构建输出载荷"]
BuildPayload --> PrintJSON["打印JSON格式输出"]
PrintJSON --> End([检查完成])
RaiseFileError --> End
```

**图表来源**
- [cli.py:78-90](file://src/subtitle_pipeline/cli.py#L78-L90)
- [ffmpeg_tools.py:24-49](file://src/subtitle_pipeline/ffmpeg_tools.py#L24-L49)

#### 返回值
- 成功: 0
- 失败: 1（包含具体错误信息）

#### 输出格式
命令输出为JSON格式，包含视频路径和字幕流信息数组：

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

**章节来源**
- [cli.py:78-90](file://src/subtitle_pipeline/cli.py#L78-L90)
- [ffmpeg_tools.py:52-69](file://src/subtitle_pipeline/ffmpeg_tools.py#L52-L69)

## 依赖分析

CLI命令之间的依赖关系和执行顺序：

```mermaid
graph LR
subgraph "命令依赖关系"
Scan[scan命令] --> Manifest[生成清单文件]
Manifest --> Run[run命令]
Inspect[inspect命令] --> FFprobe[ffprobe工具]
Run --> Pipeline[流水线引擎]
Pipeline --> FFmpeg[ffmpeg工具]
end
subgraph "外部依赖"
FFprobe --> FFprobeBin[ffprobe二进制]
FFmpeg --> FFmpegBin[ffmpeg二进制]
OpenAI[OpenAI API] --> Run
end
subgraph "配置依赖"
Config[配置文件] --> Run
Manifest --> Config
end
```

**图表来源**
- [cli.py:17-41](file://src/subtitle_pipeline/cli.py#L17-L41)
- [config.py:10-20](file://src/subtitle_pipeline/config.py#L10-L20)

### 命令间关系
1. **scan → run**: 扫描命令生成的清单文件是run命令的输入
2. **inspect**: 独立命令，不依赖其他命令
3. **执行顺序**: scan → run（可选：inspect）

### 外部依赖
- FFmpeg和ffprobe工具必须在PATH中可用
- OpenAI API密钥（使用OpenAI相关功能时）
- Python 3.11+环境

**章节来源**
- [cli.py:17-41](file://src/subtitle_pipeline/cli.py#L17-L41)
- [README.md:16-21](file://README.md#L16-L21)

## 性能考虑

### 批处理优化
- 增量复用机制：避免重复处理已完成的作业
- 并行处理：多个作业可以并行执行
- 缓存策略：重用已生成的中间结果

### I/O优化
- 批量文件操作：减少磁盘I/O次数
- 内存管理：合理处理大文件
- 临时文件清理：及时清理工作目录

### 网络优化
- API调用缓存：避免重复的网络请求
- 错误重试：合理的重试机制
- 超时控制：防止长时间阻塞

## 故障排除指南

### 常见错误及解决方案

#### 环境配置问题
- **FFmpeg/ffprobe未找到**: 确保工具在PATH中可用
- **OpenAI API Key缺失**: 在项目目录创建.env.local文件
- **Python版本不兼容**: 使用Python 3.11+

#### 文件路径问题
- **路径不存在**: 检查输入路径的有效性
- **权限不足**: 确保有足够的文件访问权限
- **UNC路径问题**: 确保网络共享可用

#### 清单文件问题
- **格式错误**: 检查TOML语法正确性
- **作业ID不存在**: 确认清单中的作业ID
- **缺少必需字段**: 确保清单包含必要参数

#### 处理过程问题
- **内存不足**: 减少同时处理的作业数量
- **网络超时**: 检查网络连接稳定性
- **API配额限制**: 管理API使用频率

### 调试技巧
1. 使用`--help`查看命令帮助信息
2. 检查项目根目录的.log文件
3. 使用verbose模式获取更多调试信息
4. 分步执行：先inspect再run

**章节来源**
- [DOCUMENTATION.md:903-964](file://DOCUMENTATION.md#L903-L964)
- [README.md:216-228](file://README.md#L216-L228)

## 结论

CLI命令行接口为视频字幕管道项目提供了简洁而强大的命令行操作方式。三个核心命令分别对应了项目的主要使用场景：

1. **scan命令**: 自动化清单生成，简化批量处理准备工作
2. **run命令**: 批量执行字幕处理流水线，支持增量复用和错误恢复
3. **inspect命令**: 快速检查视频字幕流，便于调试和验证

该CLI接口具有良好的错误处理机制、清晰的输出格式和灵活的参数配置，能够满足从个人用户到团队协作的各种使用需求。

## 附录

### 命令完整参考

#### run命令
```bash
python -m subtitle_pipeline run <manifest> [--job <job_id>]
```

#### scan命令
```bash
python -m subtitle_pipeline scan <input_dir> <manifest> [--output-root <root>]
```

#### inspect命令
```bash
python -m subtitle_pipeline inspect <video> [--ffprobe-bin <binary>]
```

### 最佳实践建议

1. **先inspect后run**: 使用inspect命令验证视频字幕流
2. **合理配置输出根目录**: 使用--output-root参数统一管理输出
3. **增量复用**: 设置overwrite=false避免重复处理
4. **监控执行进度**: 关注命令输出的进度信息
5. **错误处理**: 建立完善的错误处理和重试机制