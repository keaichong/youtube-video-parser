import axios from 'axios'

const API_BASE_URL = 'http://localhost:5000/api'

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 300000, // 5 minutes for video processing
})

export interface ParseResponse {
  task_id: string
  message: string
}

export interface AnalyzeResponse {
  chapters: Chapter[]
  total_duration: string
}

export interface Chapter {
  title: string
  start_time: string
  end_time: string
  start_seconds: number
  end_seconds: number
  summary: string
  keywords: string[]
}

export interface SubtitleCue {
  start: number
  end: number
  text: string
}

export interface VideoInfo {
  title: string
  duration: number
  uploader: string
  description: string
  thumbnail: string
  url: string
}

export interface TaskStatus {
  status: 'processing' | 'completed' | 'failed' | 'analyzed'
  message?: string
  video_path?: string
  subtitle_path?: string
  video_info?: VideoInfo
  analysis?: Chapter[]
  model_type?: string
}

export const parseVideo = (url: string) => {
  return api.post<ParseResponse>('/parse', { url })
}

export const analyzeVideo = (taskId: string, modelType: 'hunyuan' | 'claude' = 'hunyuan') => {
  return api.post<AnalyzeResponse>('/analyze', { task_id: taskId, model_type: modelType })
}

export const getTaskStatus = (taskId: string) => {
  return api.get<TaskStatus>(`/task/${taskId}`)
}

export const getVideoUrl = (taskId: string) => {
  return `${API_BASE_URL}/video/${taskId}`
}

export const getSubtitles = (taskId: string) => {
  return api.get<SubtitleCue[]>(`/subtitles/${taskId}`)
}

export default api
