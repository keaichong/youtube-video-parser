<script setup lang="ts">
import { ref, onMounted, watch, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getTaskStatus, analyzeVideo, getVideoUrl, getSubtitles, type Chapter, type SubtitleCue } from '../api'

const route = useRoute()
const router = useRouter()
const taskId = route.params.taskId as string
const selectedModel = ref<'hunyuan' | 'claude'>((route.query.model as 'hunyuan' | 'claude') || 'hunyuan')

const videoRef = ref<HTMLVideoElement | null>(null)
const iframeRef = ref<HTMLIFrameElement | null>(null)
const currentTime = ref(0)
const duration = ref(0)
const isPlaying = ref(false)
const platform = ref<'youtube' | 'bilibili' | 'unknown'>('unknown')

const loading = ref(true)
const analyzing = ref(false)
const error = ref('')
const videoTitle = ref('视频解析')

const videoUrl = ref('')
const chapters = ref<Chapter[]>([])
const subtitles = ref<SubtitleCue[]>([])
const activeChapterIndex = ref(0)
const activeSubtitleIndex = ref(-1)

// Scroll refs
const transcriptRef = ref<HTMLElement | null>(null)
const chapterListRef = ref<HTMLElement | null>(null)

// Check task status and load video
const checkTaskStatus = async () => {
  try {
    const response = await getTaskStatus(taskId)
    const status = response.data

    if (status.status === 'completed') {
      // 设置视频标题
      if (status.video_info && status.video_info.title) {
        videoTitle.value = status.video_info.title
      }

      // 检测平台类型
      if (status.video_info && status.video_info.url) {
        const url = status.video_info.url
        if (url.includes('bilibili.com')) {
          platform.value = 'bilibili'
          // 提取 Bilibili BV 号并构建嵌入 URL
          const bvMatch = url.match(/BV[\w]+/)
          if (bvMatch) {
            videoUrl.value = `https://player.bilibili.com/player.html?bvid=${bvMatch[0]}&high_quality=1&danmaku=0`
          }
        } else if (url.includes('youtube.com') || url.includes('youtu.be')) {
          platform.value = 'youtube'
          // 提取 YouTube 视频 ID 并构建嵌入 URL
          let videoId = ''
          if (url.includes('youtube.com')) {
            const match = url.match(/[?&]v=([^&]+)/)
            videoId = match ? match[1] : ''
          } else if (url.includes('youtu.be')) {
            const match = url.match(/youtu\.be\/([^?]+)/)
            videoId = match ? match[1] : ''
          }
          if (videoId) {
            videoUrl.value = `https://www.youtube.com/embed/${videoId}`
          }
        } else {
          // 其他情况使用原始 URL
          videoUrl.value = status.video_info.url
        }
      } else {
        videoUrl.value = getVideoUrl(taskId)
      }

      // 立即显示视频，不等待分析完成
      loading.value = false

      // 立即加载字幕
      await loadSubtitles()

      // 在后台异步分析，不阻塞视频显示
      analyzeVideoContent()
    } else if (status.status === 'analyzed') {
      // 已经分析完成，直接加载数据
      if (status.video_info && status.video_info.title) {
        videoTitle.value = status.video_info.title
      }

      // 检测平台类型
      if (status.video_info && status.video_info.url) {
        const url = status.video_info.url
        if (url.includes('bilibili.com')) {
          platform.value = 'bilibili'
          const bvMatch = url.match(/BV[\w]+/)
          if (bvMatch) {
            videoUrl.value = `https://player.bilibili.com/player.html?bvid=${bvMatch[0]}&high_quality=1&danmaku=0`
          }
        } else if (url.includes('youtube.com') || url.includes('youtu.be')) {
          platform.value = 'youtube'
          let videoId = ''
          if (url.includes('youtube.com')) {
            const match = url.match(/[?&]v=([^&]+)/)
            videoId = match ? match[1] : ''
          } else if (url.includes('youtu.be')) {
            const match = url.match(/youtu\.be\/([^?]+)/)
            videoId = match ? match[1] : ''
          }
          if (videoId) {
            videoUrl.value = `https://www.youtube.com/embed/${videoId}`
          }
        } else {
          videoUrl.value = status.video_info.url
        }
      } else {
        videoUrl.value = getVideoUrl(taskId)
      }
      loading.value = false

      // 直接从任务状态中获取章节数据
      if (status.analysis) {
        chapters.value = status.analysis
      }

      // Load subtitles
      await loadSubtitles()
    } else if (status.status === 'failed') {
      error.value = status.message || '视频处理失败'
      loading.value = false
    } else if (status.status === 'processing') {
      // Still processing, check again
      setTimeout(checkTaskStatus, 2000)
    } else {
      // Unknown status, stop checking
      error.value = `未知状态: ${status.status}`
      loading.value = false
    }
  } catch (err: any) {
    error.value = err.response?.data?.error || '获取视频状态失败'
    loading.value = false
  }
}

const analyzeVideoContent = async () => {
  analyzing.value = true
  try {
    const response = await analyzeVideo(taskId, selectedModel.value)
    chapters.value = response.data.chapters
  } catch (err: any) {
    console.error('章节分析失败:', err)
  } finally {
    analyzing.value = false
  }
}

const loadSubtitles = async () => {
  try {
    const response = await getSubtitles(taskId)
    subtitles.value = response.data
  } catch (err: any) {
    console.error('字幕加载失败:', err)
  }
}

// Video event handlers
const handleTimeUpdate = () => {
  if (videoRef.value) {
    currentTime.value = videoRef.value.currentTime
    updateActiveChapter()
    updateActiveSubtitle()
  }
}

const handleLoadedMetadata = () => {
  if (videoRef.value) {
    duration.value = videoRef.value.duration
  }
}

const handlePlay = () => {
  isPlaying.value = true
}

const handlePause = () => {
  isPlaying.value = false
}

// Update active chapter based on current time
const updateActiveChapter = () => {
  const current = currentTime.value
  const index = chapters.value.findIndex((chapter, i) => {
    const nextChapter = chapters.value[i + 1]
    return current >= chapter.start_seconds &&
           (!nextChapter || current < nextChapter.start_seconds)
  })

  if (index !== -1 && index !== activeChapterIndex.value) {
    activeChapterIndex.value = index
    scrollToActiveChapter()
  }
}

// Update active subtitle based on current time
const updateActiveSubtitle = () => {
  const current = currentTime.value
  const index = subtitles.value.findIndex(sub =>
    current >= sub.start && current <= sub.end
  )

  if (index !== activeSubtitleIndex.value) {
    activeSubtitleIndex.value = index
    scrollToActiveSubtitle()
  }
}

// Jump to chapter
const jumpToChapter = (chapter: Chapter) => {
  if (videoRef.value) {
    videoRef.value.currentTime = chapter.start_seconds
    videoRef.value.play()
  }
}

// Jump to subtitle
const jumpToSubtitle = (subtitle: SubtitleCue) => {
  if (videoRef.value) {
    videoRef.value.currentTime = subtitle.start
    videoRef.value.play()
  }
}

// Scroll to active chapter
const scrollToActiveChapter = () => {
  if (chapterListRef.value) {
    const activeElement = chapterListRef.value.querySelector('.chapter-item.active')
    if (activeElement) {
      activeElement.scrollIntoView({ behavior: 'smooth', block: 'nearest' })
    }
  }
}

// Scroll to active subtitle
const scrollToActiveSubtitle = () => {
  if (transcriptRef.value && activeSubtitleIndex.value !== -1) {
    const activeElement = transcriptRef.value.querySelector('.subtitle-item.active')
    if (activeElement) {
      activeElement.scrollIntoView({ behavior: 'smooth', block: 'center' })
    }
  }
}

// Format time
const formatTime = (seconds: number) => {
  const h = Math.floor(seconds / 3600)
  const m = Math.floor((seconds % 3600) / 60)
  const s = Math.floor(seconds % 60)

  if (h > 0) {
    return `${h}:${m.toString().padStart(2, '0')}:${s.toString().padStart(2, '0')}`
  }
  return `${m}:${s.toString().padStart(2, '0')}`
}

// Progress percentage
const progressPercentage = computed(() => {
  if (duration.value === 0) return 0
  return (currentTime.value / duration.value) * 100
})

onMounted(() => {
  checkTaskStatus()
})

const goBack = () => {
  router.push('/')
}
</script>

<template>
  <div class="player-container">
    <!-- Loading state -->
    <div v-if="loading" class="loading-overlay">
      <div class="loading-content">
        <div class="loading-spinner"></div>
        <p class="loading-text">正在处理视频...</p>
        <p class="loading-subtext">这可能需要几分钟时间</p>
      </div>
    </div>

    <!-- Error state -->
    <div v-else-if="error" class="error-overlay">
      <div class="error-content">
        <svg class="error-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
          <circle cx="12" cy="12" r="10" stroke-width="2"/>
          <line x1="15" y1="9" x2="9" y2="15" stroke-width="2" stroke-linecap="round"/>
          <line x1="9" y1="9" x2="15" y2="15" stroke-width="2" stroke-linecap="round"/>
        </svg>
        <h2>处理失败</h2>
        <p>{{ error }}</p>
        <button @click="goBack" class="back-btn">返回首页</button>
      </div>
    </div>

    <!-- Main content -->
    <div v-else class="player-content">
      <!-- Header -->
      <header class="player-header">
        <button @click="goBack" class="back-button">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
          </svg>
          返回
        </button>
        <div class="header-title">
          <h1>{{ videoTitle }}</h1>
          <span v-if="analyzing" class="analyzing-badge">
            <span class="pulse"></span>
            AI 分析中...
          </span>
          <span v-else class="model-badge">
            {{ selectedModel === 'hunyuan' ? '混元 AI' : 'Claude AI' }}
          </span>
        </div>
      </header>

      <!-- Content section -->
      <div class="content-section">
        <!-- Left side: Video + Chapters -->
        <div class="left-panel">
          <!-- Video section -->
          <div class="video-wrapper">
            <!-- 使用 iframe 播放 YouTube/Bilibili -->
            <iframe
              v-if="platform === 'youtube' || platform === 'bilibili'"
              ref="iframeRef"
              :src="videoUrl"
              class="video-player"
              frameborder="0"
              allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
              allowfullscreen
            ></iframe>

            <!-- 使用 video 标签播放本地视频 -->
            <video
              v-else
              ref="videoRef"
              :src="videoUrl"
              controls
              @timeupdate="handleTimeUpdate"
              @loadedmetadata="handleLoadedMetadata"
              @play="handlePlay"
              @pause="handlePause"
              class="video-player"
            ></video>

            <!-- Custom progress bar -->
            <div v-if="platform === 'unknown'" class="progress-bar">
              <div class="progress-fill" :style="{ width: progressPercentage + '%' }"></div>
            </div>
          </div>

          <!-- Chapters -->
          <div class="chapters-panel">
            <div class="panel-header">
              <h2>
                <svg class="panel-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
                </svg>
                章节导航
              </h2>
              <span class="chapter-count">{{ chapters.length }} 个章节</span>
            </div>

            <div ref="chapterListRef" class="chapter-list">
              <div
                v-for="(chapter, index) in chapters"
                :key="index"
                :class="['chapter-item', { active: index === activeChapterIndex }]"
                @click="jumpToChapter(chapter)"
              >
                <div class="chapter-number">{{ index + 1 }}</div>
                <div class="chapter-content">
                  <h3 class="chapter-title">{{ chapter.title }}</h3>
                  <p class="chapter-time">{{ chapter.start_time }} - {{ chapter.end_time }}</p>
                  <p class="chapter-summary">{{ chapter.summary }}</p>
                  <div class="chapter-keywords">
                    <span v-for="keyword in chapter.keywords" :key="keyword" class="keyword-tag">
                      {{ keyword }}
                    </span>
                  </div>
                </div>
              </div>

              <div v-if="chapters.length === 0 && !analyzing" class="empty-state">
                <p>暂无章节信息</p>
              </div>
            </div>
          </div>
        </div>

        <!-- Right side: Transcript + Chat -->
        <div class="right-panel">
          <!-- Transcript -->
          <div class="transcript-panel">
            <div class="panel-header">
              <h2>
                <svg class="panel-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
                逐字稿
              </h2>
              <span class="subtitle-count">{{ subtitles.length }} 条</span>
            </div>

            <div ref="transcriptRef" class="transcript-list">
              <div
                v-for="(subtitle, index) in subtitles"
                :key="index"
                :class="['subtitle-item', { active: index === activeSubtitleIndex }]"
                @click="jumpToSubtitle(subtitle)"
              >
                <span class="subtitle-time">{{ formatTime(subtitle.start) }}</span>
                <p class="subtitle-text">{{ subtitle.text }}</p>
              </div>

              <div v-if="subtitles.length === 0" class="empty-state">
                <p>暂无字幕信息</p>
              </div>
            </div>
          </div>

          <!-- Chat panel -->
          <div class="chat-panel">
            <div class="panel-header">
              <h2>
                <svg class="panel-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
                </svg>
                AI 对话
              </h2>
            </div>

            <div class="chat-content">
              <p class="chat-placeholder">对话功能开发中...</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

.player-container {
  min-height: 100vh;
  background: #0a0e27;
  font-family: 'Inter', sans-serif;
  color: #ffffff;
}

/* Loading overlay */
.loading-overlay {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #0a0e27 0%, #1a1f3a 100%);
}

.loading-content {
  text-align: center;
}

.loading-spinner {
  width: 60px;
  height: 60px;
  border: 4px solid rgba(139, 92, 246, 0.2);
  border-top-color: #8b5cf6;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 1.5rem;
}

.loading-text {
  font-size: 1.25rem;
  font-weight: 600;
  margin: 0 0 0.5rem 0;
}

.loading-subtext {
  font-size: 0.9rem;
  color: rgba(255, 255, 255, 0.5);
  margin: 0;
}

/* Error overlay */
.error-overlay {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #0a0e27 0%, #1a1f3a 100%);
}

.error-content {
  text-align: center;
  max-width: 400px;
}

.error-icon {
  width: 60px;
  height: 60px;
  color: #ef4444;
  margin: 0 auto 1.5rem;
}

.error-content h2 {
  font-size: 1.5rem;
  margin: 0 0 0.5rem 0;
}

.error-content p {
  color: rgba(255, 255, 255, 0.6);
  margin: 0 0 2rem 0;
}

.back-btn {
  background: linear-gradient(135deg, #8b5cf6 0%, #3b82f6 100%);
  border: none;
  border-radius: 12px;
  padding: 0.75rem 2rem;
  color: #ffffff;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: transform 0.2s ease;
}

.back-btn:hover {
  transform: translateY(-2px);
}

/* Player content */
.player-content {
  display: flex;
  flex-direction: column;
  height: 100vh;
  overflow: hidden;
}

/* Header */
.player-header {
  display: flex;
  align-items: center;
  gap: 1.5rem;
  padding: 0.75rem 1.5rem;
  background: rgba(255, 255, 255, 0.03);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.back-button {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  padding: 0.5rem 1rem;
  color: #ffffff;
  font-size: 0.9rem;
  cursor: pointer;
  transition: all 0.2s ease;
}

.back-button svg {
  width: 16px;
  height: 16px;
}

.back-button:hover {
  background: rgba(255, 255, 255, 0.08);
  border-color: rgba(139, 92, 246, 0.5);
}

.header-title {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.header-title h1 {
  font-size: 1.5rem;
  font-weight: 700;
  margin: 0;
}

.analyzing-badge {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  background: rgba(139, 92, 246, 0.2);
  border: 1px solid rgba(139, 92, 246, 0.3);
  border-radius: 20px;
  padding: 0.25rem 0.75rem;
  font-size: 0.8rem;
  color: #a78bfa;
}

.model-badge {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  background: rgba(59, 130, 246, 0.2);
  border: 1px solid rgba(59, 130, 246, 0.3);
  border-radius: 20px;
  padding: 0.25rem 0.75rem;
  font-size: 0.8rem;
  color: #60a5fa;
}

.pulse {
  width: 8px;
  height: 8px;
  background: #8b5cf6;
  border-radius: 50%;
  animation: pulse 2s ease infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; transform: scale(1); }
  50% { opacity: 0.5; transform: scale(0.8); }
}

/* Video section */
.video-wrapper {
  flex: 3;
  background: #000000;
  border-radius: 12px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  min-height: 0;
  position: relative;
}

.video-player {
  width: 100%;
  height: 100%;
  display: block;
  background: #000000;
  object-fit: contain;
  border: none;
}

.progress-bar {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: rgba(255, 255, 255, 0.1);
  pointer-events: none;
  z-index: 10;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #8b5cf6 0%, #3b82f6 100%);
  transition: width 0.1s linear;
}

/* Content section */
.content-section {
  display: grid;
  grid-template-columns: 3fr 2fr;
  gap: 1.5rem;
  padding: 1.5rem;
  flex: 1;
  overflow: hidden;
  min-height: 0;
}

/* Left panel: Video + Chapters */
.left-panel {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  overflow: hidden;
  min-height: 0;
}

/* Right panel: Transcript + Chat */
.right-panel {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  overflow: hidden;
  min-height: 0;
}

/* Panels */
.chapters-panel,
.transcript-panel,
.chat-panel {
  background: rgba(255, 255, 255, 0.03);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 16px;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  min-height: 0;
}

.chapters-panel {
  flex: 2;
}

.transcript-panel {
  flex: 2;
}

.chat-panel {
  flex: 1;
  min-height: 250px;
}

.panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1rem 1.5rem;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.panel-header h2 {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 1rem;
  font-weight: 600;
  margin: 0;
}

.panel-icon {
  width: 20px;
  height: 20px;
}

.chapter-count,
.subtitle-count {
  font-size: 0.85rem;
  color: rgba(255, 255, 255, 0.5);
  background: rgba(255, 255, 255, 0.05);
  padding: 0.25rem 0.75rem;
  border-radius: 12px;
}

/* Chapter list */
.chapter-list {
  flex: 1;
  overflow-y: auto;
  padding: 1rem;
}

.chapter-item {
  display: flex;
  gap: 1rem;
  padding: 1.25rem;
  background: rgba(255, 255, 255, 0.02);
  border: 1px solid rgba(255, 255, 255, 0.05);
  border-radius: 12px;
  margin-bottom: 0.75rem;
  cursor: pointer;
  transition: all 0.2s ease;
}

.chapter-item:hover {
  background: rgba(255, 255, 255, 0.05);
  border-color: rgba(139, 92, 246, 0.3);
  transform: translateX(4px);
}

.chapter-item.active {
  background: rgba(139, 92, 246, 0.15);
  border-color: rgba(139, 92, 246, 0.5);
}

.chapter-number {
  flex-shrink: 0;
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(139, 92, 246, 0.2);
  border-radius: 8px;
  font-weight: 600;
  font-size: 0.9rem;
  color: #a78bfa;
}

.chapter-item.active .chapter-number {
  background: #8b5cf6;
  color: #ffffff;
}

.chapter-content {
  flex: 1;
  min-width: 0;
}

.chapter-title {
  font-size: 1rem;
  font-weight: 600;
  margin: 0 0 0.5rem 0;
  color: #ffffff;
}

.chapter-time {
  font-size: 0.8rem;
  color: rgba(255, 255, 255, 0.5);
  margin: 0 0 0.5rem 0;
}

.chapter-summary {
  font-size: 0.85rem;
  color: rgba(255, 255, 255, 0.7);
  line-height: 1.5;
  margin: 0 0 0.75rem 0;
}

.chapter-keywords {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.keyword-tag {
  font-size: 0.75rem;
  background: rgba(59, 130, 246, 0.2);
  color: #60a5fa;
  padding: 0.25rem 0.5rem;
  border-radius: 6px;
}

/* Transcript list */
.transcript-list {
  flex: 1;
  overflow-y: auto;
  padding: 1rem;
}

.subtitle-item {
  display: flex;
  align-items: flex-start;
  gap: 1rem;
  padding: 1rem;
  background: rgba(255, 255, 255, 0.02);
  border-left: 3px solid transparent;
  margin-bottom: 0.5rem;
  cursor: pointer;
  transition: all 0.2s ease;
}

.subtitle-item:hover {
  background: rgba(255, 255, 255, 0.05);
  border-left-color: rgba(139, 92, 246, 0.5);
}

.subtitle-item.active {
  background: rgba(139, 92, 246, 0.15);
  border-left-color: #8b5cf6;
}

.subtitle-time {
  flex-shrink: 0;
  width: 60px;
  font-size: 0.7rem;
  color: rgba(255, 255, 255, 0.5);
  font-weight: 600;
}

.subtitle-text {
  flex: 1;
  font-size: 0.85rem;
  color: rgba(255, 255, 255, 0.9);
  line-height: 1.6;
  margin: 0;
}

.subtitle-item.active .subtitle-time {
  color: #fbbf24;
}

.subtitle-item.active .subtitle-text {
  color: #fbbf24;
  font-weight: 500;
}

/* Empty state */
.empty-state {
  text-align: center;
  padding: 3rem 1rem;
  color: rgba(255, 255, 255, 0.4);
}

/* Chat panel */
.chat-content {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 2rem;
}

.chat-placeholder {
  color: rgba(255, 255, 255, 0.4);
  font-size: 0.9rem;
  text-align: center;
}

/* Scrollbar */
.chapter-list::-webkit-scrollbar,
.transcript-list::-webkit-scrollbar {
  width: 6px;
}

.chapter-list::-webkit-scrollbar-track,
.transcript-list::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.05);
}

.chapter-list::-webkit-scrollbar-thumb,
.transcript-list::-webkit-scrollbar-thumb {
  background: rgba(139, 92, 246, 0.5);
  border-radius: 3px;
}

/* Responsive */
@media (max-width: 1024px) {
  .content-section {
    grid-template-columns: 1fr;
  }

  .left-panel,
  .right-panel {
    min-height: 400px;
  }
}

@media (max-width: 768px) {
  .player-header {
    padding: 1rem;
  }

  .content-section {
    padding: 1rem;
    gap: 1rem;
  }
}

@keyframes spin {
  to { transform: rotate(360deg); }
}
</style>
