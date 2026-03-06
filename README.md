# 🎬 YouTube 视频智能解析系统

一个功能完整、设计精美的 YouTube 视频内容分析应用，基于 Vue 3 + Python + Claude AI 构建。

![Status](https://img.shields.io/badge/status-ready-brightgreen)
![Vue](https://img.shields.io/badge/Vue-3.x-42b883)
![Python](https://img.shields.io/badge/Python-3.13-3776ab)
![Claude](https://img.shields.io/badge/Claude-Sonnet%204.6-8b5cf6)

---

## ✨ 功能特性

- 🎥 **YouTube 视频解析** - 自动下载视频和字幕
- 🤖 **AI 智能章节生成** - Claude AI 分析内容，生成 2-5 分钟粒度的章节
- 📝 **逐字稿实时同步** - 视频播放时自动高亮当前字幕
- ⏱️ **时间戳快速跳转** - 点击章节或字幕即可跳转
- 🎨 **现代化 UI 设计** - 深色主题，流畅动画，响应式布局

---

## 🚀 快速开始

### 前置要求

确保已安装以下工具：
- ✅ Python 3.13
- ✅ Node.js 18+
- ✅ FFmpeg（含 libass 支持）
- ✅ yt-dlp
- ✅ Anthropic API Key

### 1️⃣ 配置后端

```bash
# 进入后端目录
cd backend

# 编辑 .env 文件，添加你的 API Key
# 将 your_api_key_here 替换为实际的 Anthropic API Key
notepad .env  # Windows
# 或
nano .env     # Linux/Mac

# 运行环境检测（可选）
python check_env.py

# 启动后端服务
python app.py
```

后端将运行在 **http://localhost:5000**

### 2️⃣ 启动前端

```bash
# 打开新终端，进入前端目录
cd frontend

# 启动开发服务器
npm run dev
```

前端将运行在 **http://localhost:5173**

### 3️⃣ 开始使用

1. 打开浏览器访问 http://localhost:5173
2. 在首页输入 YouTube 视频链接
3. 点击"开始解析"按钮
4. 等待处理完成（通常需要 2-5 分钟）
5. 在播放页面体验完整功能

---

## 📸 界面预览

### 首页
- 精美的动画背景（渐变 + 网格）
- YouTube 链接输入框
- 功能特性展示卡片

### 播放页
- 上方：视频播放器 + 自定义进度条
- 左侧：章节导航面板（标题、时间、摘要、关键词）
- 右侧：逐字稿面板（实时同步高亮）

---

## 🛠️ 技术栈

### 前端
- **Vue 3** - Composition API + TypeScript
- **Vue Router 4** - 哈希路由
- **Vite** - 快速构建工具
- **Tailwind CSS** - 实用优先的 CSS 框架
- **Axios** - HTTP 客户端

### 后端
- **Flask 3.0** - Python Web 框架
- **yt-dlp** - YouTube 视频下载
- **FFmpeg** - 视频处理（含 libass 字幕支持）
- **pysrt** - SRT 字幕解析
- **Claude API** - AI 内容分析（Sonnet 4.6）

---

## 📁 项目结构

```
youtube/
├── frontend/                    # Vue 3 前端
│   ├── src/
│   │   ├── views/
│   │   │   ├── Home.vue        # 首页
│   │   │   └── Player.vue      # 播放页
│   │   ├── api/index.ts        # API 接口
│   │   ├── router/index.ts     # 路由配置
│   │   └── App.vue
│   └── package.json
│
├── backend/                     # Python 后端
│   ├── app.py                  # Flask 主应用
│   ├── scripts/
│   │   ├── download_video.py   # 视频下载
│   │   └── analyze_subtitles.py # AI 分析
│   ├── check_env.py            # 环境检测脚本
│   ├── requirements.txt
│   └── .env                    # 环境变量（需配置）
│
├── README.md                    # 本文件
├── QUICKSTART.md               # 快速启动指南
└── PROJECT_SUMMARY.md          # 项目完成总结
```

---

## 🔧 API 接口

### POST /api/parse
解析 YouTube 视频
```json
请求: { "url": "https://www.youtube.com/watch?v=xxxxx" }
响应: { "task_id": "uuid", "message": "视频和字幕下载成功" }
```

### POST /api/analyze
生成 AI 章节
```json
请求: { "task_id": "uuid" }
响应: { "chapters": [...], "total_duration": "HH:MM:SS" }
```

### GET /api/video/:task_id
获取视频文件（返回视频流）

### GET /api/subtitles/:task_id
获取字幕数据（返回结构化字幕数组）

### GET /api/task/:task_id
获取任务状态

---

## 🎨 设计特色

### 视觉风格
- **现代编辑风格**（Editorial Modern）
- **深色主题** - 护眼且专业
- **紫蓝渐变** - 强调色系
- **流畅动画** - 渐变移动、网格动画、元素淡入

### 字体选择
- **Playfair Display** - 标题字体（优雅、有力）
- **Inter** - 正文字体（清晰、现代）

### 交互体验
- 悬停效果、点击反馈
- 自动滚动、实时高亮
- 加载状态、错误提示

---

## ⚙️ 环境检测

运行环境检测脚本，确保所有依赖正确安装：

```bash
cd backend
python check_env.py
```

检测项目：
- ✅ Python 依赖（flask, anthropic, yt-dlp, pysrt 等）
- ✅ FFmpeg（含 libass 支持）
- ✅ 环境配置（.env 文件和 API Key）
- ✅ 目录结构（downloads, uploads）

---

## 📝 使用流程

1. **输入链接** → 在首页输入 YouTube 视频 URL
2. **开始解析** → 点击按钮，后端下载视频和字幕
3. **AI 分析** → Claude AI 自动分析字幕，生成章节
4. **观看视频** → 播放页面展示视频、章节、逐字稿
5. **交互体验** → 点击章节/字幕跳转，自动同步高亮

---

## ⚠️ 注意事项

1. **API Key 配置**
   - 必须在 `backend/.env` 中配置有效的 `ANTHROPIC_API_KEY`
   - 获取 API Key: https://console.anthropic.com/

2. **网络要求**
   - 需要能够访问 YouTube
   - 需要能够访问 Anthropic API

3. **处理时间**
   - 视频下载时间取决于视频大小和网络速度
   - AI 分析通常需要 30 秒到 2 分钟

4. **依赖要求**
   - FFmpeg 必须包含 libass 支持才能处理字幕
   - yt-dlp 需要定期更新以支持最新的 YouTube 格式

---

## 🐛 故障排除

### 后端无法启动
- 检查 Python 依赖是否完整安装
- 确认 .env 文件中的 API Key 是否正确
- 运行 `python check_env.py` 进行诊断

### 视频下载失败
- 检查 yt-dlp 是否正确安装：`yt-dlp --version`
- 确认 YouTube URL 是否有效
- 检查网络连接和防火墙设置

### 章节生成失败
- 确认 ANTHROPIC_API_KEY 是否有效
- 检查字幕文件是否存在
- 查看后端控制台日志获取详细错误

### 前端无法连接后端
- 确认后端服务是否运行在 http://localhost:5000
- 检查浏览器控制台是否有 CORS 错误
- 确认防火墙没有阻止本地连接

---

## 🚀 生产部署建议

### 后端
- 使用 Gunicorn 或 uWSGI 作为 WSGI 服务器
- 配置 Nginx 作为反向代理
- 使用 Redis 或数据库存储任务状态
- 实现异步任务队列（Celery）

### 前端
- 运行 `npm run build` 构建生产版本
- 部署到 CDN 或静态托管服务
- 配置正确的 API 基础 URL

### 安全
- 使用 HTTPS
- 实现 API 速率限制
- 添加用户认证和授权
- 定期更新依赖包

---

## 📄 许可证

MIT License

---

## 🙏 致谢

- **Vue.js** - 渐进式 JavaScript 框架
- **Flask** - Python Web 微框架
- **Anthropic Claude** - 强大的 AI 模型
- **yt-dlp** - YouTube 下载工具
- **FFmpeg** - 多媒体处理框架

---

## 📧 联系方式

如有问题或建议，欢迎提交 Issue 或 Pull Request。

---

**开发完成时间**: 2026-03-06
**技术栈**: Vue 3 + Python + Claude AI
**设计风格**: 现代编辑风格（Editorial Modern）

🎉 **项目已完成，可以立即使用！**
