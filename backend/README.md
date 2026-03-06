# Python Backend for YouTube Video Analysis

这是一个基于 Flask 的后端服务，用于下载 YouTube 视频、提取字幕并使用 Claude AI 进行内容分析。

## 功能特性

- 下载 YouTube 视频和字幕
- 解析 SRT 字幕文件
- 使用 Claude AI 分析视频内容并生成章节
- 提供 RESTful API 接口
- 支持 CORS 跨域请求

## 项目结构

```
backend/
├── app.py                          # Flask 应用主入口
├── requirements.txt                # Python 依赖包
├── .env.example                    # 环境变量模板
├── scripts/
│   ├── download_video.py          # YouTube 视频下载模块
│   └── analyze_subtitles.py       # 字幕分析模块
├── downloads/                      # 下载的视频和字幕存储目录
└── uploads/                        # 上传文件存储目录
```

## 安装步骤

### 1. 创建 Conda 环境

```bash
conda create -n youtube-backend python=3.11
conda activate youtube-backend
```

### 2. 安装依赖

```bash
cd backend
conda install pip
pip install -r requirements.txt
```

### 3. 配置环境变量

复制 `.env.example` 为 `.env` 并填入你的 API 密钥：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```
ANTHROPIC_API_KEY=your_actual_api_key_here
```

## 运行服务

```bash
conda activate youtube-backend
python app.py
```

服务将在 `http://localhost:5000` 启动。

## API 端点

### 1. POST /api/parse

接收 YouTube URL，下载视频和字幕。

**请求体：**
```json
{
  "url": "https://www.youtube.com/watch?v=xxxxx"
}
```

**响应：**
```json
{
  "task_id": "uuid",
  "video_info": {
    "title": "视频标题",
    "duration": 300,
    "uploader": "上传者",
    "description": "视频描述",
    "thumbnail": "缩略图URL"
  },
  "message": "视频和字幕下载成功"
}
```

### 2. POST /api/analyze

调用 Claude AI 分析字幕，生成章节。

**请求体：**
```json
{
  "task_id": "uuid"
}
```

**响应：**
```json
{
  "task_id": "uuid",
  "chapters": [
    {
      "title": "章节标题",
      "start_time": "00:00:00",
      "end_time": "00:05:30",
      "summary": "章节摘要"
    }
  ],
  "message": "分析完成"
}
```

### 3. GET /api/video/:task_id

获取下载的视频文件。

**响应：** 视频文件（MP4 格式）

### 4. GET /api/subtitles/:task_id

获取字幕数据。

**响应：**
```json
{
  "task_id": "uuid",
  "subtitles": "字幕文件内容"
}
```

### 5. GET /api/task/:task_id

获取任务状态。

**响应：**
```json
{
  "status": "downloaded",
  "video_info": {...},
  "video_path": "路径",
  "subtitle_path": "路径"
}
```

## 依赖说明

- **Flask**: Web 框架
- **flask-cors**: CORS 支持
- **yt-dlp**: YouTube 视频下载工具
- **pysrt**: SRT 字幕文件解析
- **python-dotenv**: 环境变量管理
- **anthropic**: Claude AI SDK

## 注意事项

1. 确保已安装 ffmpeg（yt-dlp 需要）
2. 需要有效的 Anthropic API Key
3. 下载的文件会保存在 `downloads/` 目录
4. 任务状态存储在内存中，重启服务会丢失

## 错误处理

所有 API 端点都包含错误处理，返回适当的 HTTP 状态码和错误信息。
