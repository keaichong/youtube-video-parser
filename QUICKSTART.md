# YouTube 视频智能解析系统 - 快速启动指南

## 项目概述

基于 Vue 3 + Python + Claude AI 的 YouTube 视频内容分析工具，自动生成章节和逐字稿。

## 功能特性

✅ YouTube 视频解析和下载
✅ Claude AI 智能章节生成（2-5分钟粒度）
✅ 逐字稿实时同步高亮
✅ 章节时间戳快速跳转
✅ 现代化美观 UI 设计

## 环境要求

- ✅ Python 3.13
- ✅ FFmpeg 8.0.1（含 libass 支持）
- ✅ yt-dlp（已安装）
- ✅ Node.js 18+
- ✅ Anthropic API Key

## 快速启动

### 1. 配置后端

```bash
# 进入后端目录
cd backend

# 安装依赖（如果还没安装）
pip install -r requirements.txt

# 配置 API Key
cp .env.example .env
# 编辑 .env 文件，填入你的 ANTHROPIC_API_KEY

# 启动后端服务
python app.py
```

后端将运行在 `http://localhost:5000`

### 2. 启动前端

```bash
# 打开新终端，进入前端目录
cd frontend

# 启动开发服务器
npm run dev
```

前端将运行在 `http://localhost:5173`

### 3. 使用应用

1. 打开浏览器访问 `http://localhost:5173`
2. 在首页输入 YouTube 视频链接
3. 点击"开始解析"按钮
4. 等待视频下载和 AI 分析完成
5. 在播放页面观看视频，点击章节跳转，查看同步逐字稿

## 项目结构

```
youtube/
├── frontend/              # Vue 3 前端
│   ├── src/
│   │   ├── views/
│   │   │   ├── Home.vue       # 首页
│   │   │   └── Player.vue     # 播放页
│   │   ├── api/
│   │   │   └── index.ts       # API 接口
│   │   ├── router/
│   │   │   └── index.ts       # 路由配置
│   │   └── App.vue
│   └── package.json
├── backend/               # Python 后端
│   ├── app.py                 # Flask 主应用
│   ├── scripts/
│   │   ├── download_video.py      # 视频下载
│   │   └── analyze_subtitles.py   # AI 分析
│   ├── requirements.txt
│   └── .env
└── README.md
```

## API 接口

### POST /api/parse
解析 YouTube 视频
```json
{
  "url": "https://www.youtube.com/watch?v=xxxxx"
}
```

### POST /api/analyze
生成 AI 章节
```json
{
  "task_id": "xxxxx"
}
```

### GET /api/video/:task_id
获取视频文件

### GET /api/subtitles/:task_id
获取字幕数据

### GET /api/task/:task_id
获取任务状态

## 技术栈

### 前端
- Vue 3 + TypeScript
- Vue Router（哈希路由）
- Vite
- Tailwind CSS
- Axios

### 后端
- Python 3.13
- Flask + Flask-CORS
- yt-dlp（视频下载）
- FFmpeg（视频处理）
- Claude API（AI 分析）
- pysrt（字幕解析）

## 设计特色

- 🎨 现代编辑风格设计
- ✨ 流畅的动画效果
- 🌙 深色主题界面
- 📱 响应式布局
- 🎯 直观的用户体验

## 注意事项

1. 确保已配置 `ANTHROPIC_API_KEY` 环境变量
2. 视频下载和分析可能需要几分钟时间
3. 确保网络连接稳定，能够访问 YouTube
4. FFmpeg 必须包含 libass 支持才能处理字幕

## 故障排除

### 后端无法启动
- 检查 Python 依赖是否安装完整
- 确认 .env 文件中的 API Key 是否正确

### 视频下载失败
- 检查 yt-dlp 是否正确安装
- 确认 YouTube URL 是否有效
- 检查网络连接

### 章节生成失败
- 确认 ANTHROPIC_API_KEY 是否有效
- 检查字幕文件是否存在
- 查看后端日志获取详细错误信息

## 开发状态

- ✅ 环境检测和依赖验证
- ✅ 项目架构设计
- ✅ Vue 3 前端开发
- ✅ Python 后端开发
- ✅ Claude AI 集成
- ✅ 视频播放器集成
- ✅ 逐字稿同步功能

## License

MIT
