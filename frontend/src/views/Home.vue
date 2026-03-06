<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { parseVideo } from '../api'

const router = useRouter()
const youtubeUrl = ref('')
const selectedModel = ref<'hunyuan' | 'claude'>('hunyuan')
const loading = ref(false)
const error = ref('')

const handleParse = async () => {
  if (!youtubeUrl.value.trim()) {
    error.value = '请输入视频链接'
    return
  }

  // YouTube and Bilibili URL validation
  const youtubeRegex = /^(https?:\/\/)?(www\.)?(youtube\.com|youtu\.be)\/.+/
  const bilibiliRegex = /^(https?:\/\/)?(www\.)?bilibili\.com\/video\/.+/

  if (!youtubeRegex.test(youtubeUrl.value) && !bilibiliRegex.test(youtubeUrl.value)) {
    error.value = '请输入有效的 YouTube 或 Bilibili 链接'
    return
  }

  loading.value = true
  error.value = ''

  try {
    const response = await parseVideo(youtubeUrl.value)
    const taskId = response.data.task_id

    // Navigate to player page with selected model
    router.push(`/player/${taskId}?model=${selectedModel.value}`)
  } catch (err: any) {
    error.value = err.response?.data?.error || '解析失败，请重试'
    loading.value = false
  }
}

const handleKeyPress = (e: KeyboardEvent) => {
  if (e.key === 'Enter' && !loading.value) {
    handleParse()
  }
}
</script>

<template>
  <div class="home-container">
    <!-- Animated background -->
    <div class="bg-gradient"></div>
    <div class="bg-grid"></div>

    <!-- Main content -->
    <div class="content">
      <!-- Header with dramatic typography -->
      <div class="header">
        <h1 class="title">
          <span class="title-line">
            <span class="platform-text youtube">YouTube</span>
            <span class="separator">&</span>
            <span class="platform-text bilibili">Bilibili</span>
          </span>
          <span class="title-line accent">智能解析</span>
        </h1>
        <p class="subtitle">
          AI 驱动的视频内容分析 · 自动生成章节 · 逐字稿同步
        </p>
      </div>

      <!-- Input section -->
      <div class="input-section">
        <!-- Model selector -->
        <div class="model-selector-home">
          <label class="model-label">选择 AI 模型：</label>
          <div class="model-options">
            <button
              @click="selectedModel = 'hunyuan'"
              :class="['model-option', { active: selectedModel === 'hunyuan' }]"
              :disabled="loading"
            >
              <svg class="model-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
              </svg>
              混元 AI
            </button>
            <button
              @click="selectedModel = 'claude'"
              :class="['model-option', { active: selectedModel === 'claude' }]"
              :disabled="loading"
            >
              <svg class="model-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
              </svg>
              Claude AI
            </button>
          </div>
        </div>

        <div class="input-wrapper">
          <input
            v-model="youtubeUrl"
            @keypress="handleKeyPress"
            type="text"
            placeholder="粘贴 YouTube 或 Bilibili 视频链接..."
            class="url-input"
            :disabled="loading"
          />
          <button
            @click="handleParse"
            class="parse-btn"
            :disabled="loading"
          >
            <span v-if="!loading" class="btn-text">
              <svg class="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
              </svg>
              开始解析
            </span>
            <span v-else class="btn-text">
              <svg class="spinner" viewBox="0 0 24 24">
                <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" fill="none" opacity="0.25"/>
                <path fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" opacity="0.75"/>
              </svg>
              解析中...
            </span>
          </button>
        </div>

        <!-- Error message -->
        <transition name="error">
          <div v-if="error" class="error-message">
            <svg class="error-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
              <circle cx="12" cy="12" r="10" stroke-width="2"/>
              <line x1="12" y1="8" x2="12" y2="12" stroke-width="2" stroke-linecap="round"/>
              <line x1="12" y1="16" x2="12.01" y2="16" stroke-width="2" stroke-linecap="round"/>
            </svg>
            {{ error }}
          </div>
        </transition>
      </div>

      <!-- Features -->
      <div class="features">
        <div class="feature-card">
          <div class="feature-icon">🤖</div>
          <h3>AI 章节生成</h3>
          <p>Claude AI 智能分析视频内容，自动生成精准章节</p>
        </div>
        <div class="feature-card">
          <div class="feature-icon">📝</div>
          <h3>逐字稿同步</h3>
          <p>实时高亮显示当前播放位置的字幕内容</p>
        </div>
        <div class="feature-card">
          <div class="feature-icon">⚡</div>
          <h3>快速跳转</h3>
          <p>点击章节即可跳转到对应时间戳位置</p>
        </div>
      </div>
    </div>

    <!-- Decorative elements -->
    <div class="deco-circle deco-1"></div>
    <div class="deco-circle deco-2"></div>
  </div>
</template>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=Inter:wght@400;500;600&family=Orbitron:wght@700;900&display=swap');

.home-container {
  min-height: 100vh;
  position: relative;
  overflow: hidden;
  background: linear-gradient(135deg, #0a0e27 0%, #1a1f3a 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 2rem;
}

/* Animated background */
.bg-gradient {
  position: absolute;
  top: -50%;
  left: -50%;
  width: 200%;
  height: 200%;
  background: radial-gradient(circle at 30% 50%, rgba(139, 92, 246, 0.15) 0%, transparent 50%),
              radial-gradient(circle at 70% 50%, rgba(59, 130, 246, 0.15) 0%, transparent 50%);
  animation: gradientShift 20s ease infinite;
}

@keyframes gradientShift {
  0%, 100% { transform: translate(0, 0) rotate(0deg); }
  50% { transform: translate(-10%, -10%) rotate(180deg); }
}

.bg-grid {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-image:
    linear-gradient(rgba(255, 255, 255, 0.02) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255, 255, 255, 0.02) 1px, transparent 1px);
  background-size: 50px 50px;
  animation: gridMove 30s linear infinite;
}

@keyframes gridMove {
  0% { transform: translate(0, 0); }
  100% { transform: translate(50px, 50px); }
}

/* Main content */
.content {
  position: relative;
  z-index: 10;
  max-width: 900px;
  width: 100%;
  animation: fadeInUp 1s ease;
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* Header */
.header {
  text-align: center;
  margin-bottom: 4rem;
}

.title {
  font-family: 'Orbitron', sans-serif;
  font-size: clamp(2.5rem, 7vw, 5rem);
  font-weight: 900;
  line-height: 1.2;
  margin: 0 0 1.5rem 0;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.title-line {
  display: block;
  animation: titleSlide 1s ease;
  animation-fill-mode: both;
}

.title-line:first-child {
  animation-delay: 0.2s;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 1rem;
  flex-wrap: wrap;
}

.platform-text {
  position: relative;
  display: inline-block;
  font-weight: 900;
  letter-spacing: 0.05em;
  text-shadow: 0 0 20px currentColor;
}

.platform-text.youtube {
  color: #FF0000;
  animation: glowYouTube 3s ease-in-out infinite;
}

.platform-text.bilibili {
  color: #FB7299;
  animation: glowBilibili 3s ease-in-out infinite 1.5s;
}

@keyframes glowYouTube {
  0%, 100% {
    text-shadow:
      0 0 10px rgba(255, 0, 0, 0.5),
      0 0 20px rgba(255, 0, 0, 0.3),
      0 0 30px rgba(255, 0, 0, 0.2);
  }
  50% {
    text-shadow:
      0 0 20px rgba(255, 0, 0, 0.8),
      0 0 40px rgba(255, 0, 0, 0.5),
      0 0 60px rgba(255, 0, 0, 0.3);
  }
}

@keyframes glowBilibili {
  0%, 100% {
    text-shadow:
      0 0 10px rgba(251, 114, 153, 0.5),
      0 0 20px rgba(251, 114, 153, 0.3),
      0 0 30px rgba(251, 114, 153, 0.2);
  }
  50% {
    text-shadow:
      0 0 20px rgba(251, 114, 153, 0.8),
      0 0 40px rgba(251, 114, 153, 0.5),
      0 0 60px rgba(251, 114, 153, 0.3);
  }
}

.separator {
  color: rgba(255, 255, 255, 0.5);
  font-weight: 700;
  font-size: 0.8em;
  animation: pulse 2s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 0.5; transform: scale(1); }
  50% { opacity: 1; transform: scale(1.1); }
}

.title-line.accent {
  background: linear-gradient(135deg, #8b5cf6 0%, #3b82f6 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  animation-delay: 0.4s;
  position: relative;
}

.title-line.accent::before {
  content: '';
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 120%;
  height: 120%;
  background: linear-gradient(135deg, rgba(139, 92, 246, 0.2) 0%, rgba(59, 130, 246, 0.2) 100%);
  filter: blur(30px);
  z-index: -1;
  animation: accentGlow 3s ease-in-out infinite;
}

@keyframes accentGlow {
  0%, 100% { opacity: 0.3; transform: translate(-50%, -50%) scale(1); }
  50% { opacity: 0.6; transform: translate(-50%, -50%) scale(1.1); }
}

@keyframes titleSlide {
  from {
    opacity: 0;
    transform: translateX(-50px);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}

.subtitle {
  font-family: 'Inter', sans-serif;
  font-size: 1.125rem;
  color: rgba(255, 255, 255, 0.6);
  font-weight: 400;
  letter-spacing: 0.05em;
  animation: fadeIn 1s ease 0.6s both;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

/* Input section */
.input-section {
  margin-bottom: 4rem;
  animation: fadeInUp 1s ease 0.8s both;
}

/* Model selector */
.model-selector-home {
  margin-bottom: 2rem;
  text-align: center;
}

.model-label {
  display: block;
  font-size: 1rem;
  color: rgba(255, 255, 255, 0.7);
  margin-bottom: 1rem;
  font-weight: 500;
}

.model-options {
  display: flex;
  gap: 1rem;
  justify-content: center;
}

.model-option {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.75rem 1.5rem;
  background: rgba(255, 255, 255, 0.05);
  border: 2px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  color: rgba(255, 255, 255, 0.7);
  font-size: 1rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
}

.model-option:hover:not(:disabled) {
  background: rgba(255, 255, 255, 0.08);
  border-color: rgba(139, 92, 246, 0.5);
  transform: translateY(-2px);
}

.model-option.active {
  background: linear-gradient(135deg, rgba(139, 92, 246, 0.2) 0%, rgba(59, 130, 246, 0.2) 100%);
  border-color: #8b5cf6;
  color: #ffffff;
}

.model-option:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.model-icon {
  width: 20px;
  height: 20px;
}


.input-wrapper {
  display: flex;
  gap: 1rem;
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  padding: 0.75rem;
  transition: all 0.3s ease;
}

.input-wrapper:focus-within {
  background: rgba(255, 255, 255, 0.08);
  border-color: rgba(139, 92, 246, 0.5);
  box-shadow: 0 0 0 4px rgba(139, 92, 246, 0.1);
}

.url-input {
  flex: 1;
  background: transparent;
  border: none;
  outline: none;
  color: #ffffff;
  font-size: 1rem;
  font-family: 'Inter', sans-serif;
  padding: 0.75rem 1rem;
}

.url-input::placeholder {
  color: rgba(255, 255, 255, 0.4);
}

.url-input:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.parse-btn {
  background: linear-gradient(135deg, #8b5cf6 0%, #3b82f6 100%);
  border: none;
  border-radius: 12px;
  padding: 1rem 2rem;
  color: #ffffff;
  font-family: 'Inter', sans-serif;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.parse-btn::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
  transition: left 0.5s ease;
}

.parse-btn:hover::before {
  left: 100%;
}

.parse-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 30px rgba(139, 92, 246, 0.4);
}

.parse-btn:active {
  transform: translateY(0);
}

.parse-btn:disabled {
  opacity: 0.7;
  cursor: not-allowed;
  transform: none;
}

.btn-text {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  position: relative;
  z-index: 1;
}

.btn-icon {
  width: 20px;
  height: 20px;
}

.spinner {
  width: 20px;
  height: 20px;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* Error message */
.error-message {
  margin-top: 1rem;
  padding: 1rem 1.5rem;
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.3);
  border-radius: 12px;
  color: #fca5a5;
  display: flex;
  align-items: center;
  gap: 0.75rem;
  font-family: 'Inter', sans-serif;
}

.error-icon {
  width: 20px;
  height: 20px;
  flex-shrink: 0;
}

.error-enter-active, .error-leave-active {
  transition: all 0.3s ease;
}

.error-enter-from, .error-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

/* Features */
.features {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1.5rem;
  animation: fadeInUp 1s ease 1s both;
}

.feature-card {
  background: rgba(255, 255, 255, 0.03);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 16px;
  padding: 2rem;
  transition: all 0.3s ease;
}

.feature-card:hover {
  background: rgba(255, 255, 255, 0.05);
  border-color: rgba(139, 92, 246, 0.3);
  transform: translateY(-5px);
}

.feature-icon {
  font-size: 2.5rem;
  margin-bottom: 1rem;
}

.feature-card h3 {
  font-family: 'Inter', sans-serif;
  font-size: 1.25rem;
  font-weight: 600;
  color: #ffffff;
  margin: 0 0 0.5rem 0;
}

.feature-card p {
  font-family: 'Inter', sans-serif;
  font-size: 0.9rem;
  color: rgba(255, 255, 255, 0.5);
  margin: 0;
  line-height: 1.6;
}

/* Decorative circles */
.deco-circle {
  position: absolute;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(139, 92, 246, 0.2) 0%, transparent 70%);
  filter: blur(60px);
  pointer-events: none;
}

.deco-1 {
  width: 400px;
  height: 400px;
  top: -200px;
  right: -200px;
  animation: float 20s ease-in-out infinite;
}

.deco-2 {
  width: 300px;
  height: 300px;
  bottom: -150px;
  left: -150px;
  animation: float 15s ease-in-out infinite reverse;
}

@keyframes float {
  0%, 100% { transform: translate(0, 0); }
  50% { transform: translate(30px, 30px); }
}

/* Responsive */
@media (max-width: 768px) {
  .home-container {
    padding: 1rem;
  }

  .input-wrapper {
    flex-direction: column;
  }

  .features {
    grid-template-columns: 1fr;
  }
}
</style>
