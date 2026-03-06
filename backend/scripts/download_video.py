import yt_dlp
import os
from .tencent_asr import process_video_with_asr


def download_youtube_video(url, output_folder, task_id, tencent_secret_id=None, tencent_secret_key=None):
    """
    使用 yt-dlp 下载 YouTube 视频和字幕

    Args:
        url: YouTube 视频 URL
        output_folder: 输出文件夹路径
        task_id: 任务唯一标识符
        tencent_secret_id: 腾讯云 SecretId（可选，用于 ASR）
        tencent_secret_key: 腾讯云 SecretKey（可选，用于 ASR）

    Returns:
        dict: 包含下载结果的字典
    """
    try:
        # 设置输出文件名
        video_filename = f"{task_id}.mp4"
        subtitle_filename = f"{task_id}.srt"

        video_path = os.path.join(output_folder, video_filename)
        subtitle_path = os.path.join(output_folder, subtitle_filename)

        # yt-dlp 配置选项
        ydl_opts = {
            'format': 'best[ext=mp4]',
            'outtmpl': os.path.join(output_folder, f"{task_id}.%(ext)s"),
            'writesubtitles': True,
            'writeautomaticsub': True,
            'subtitleslangs': ['zh-Hans', 'zh-CN', 'zh', 'en'],
            'subtitlesformat': 'srt',
            'skip_download': False,
            'quiet': False,
            'no_warnings': False,
            # 添加更多选项来绕过检测
            'extractor_args': {
                'youtube': {
                    'player_client': ['android', 'web'],
                    'player_skip': ['webpage', 'configs'],
                }
            },
        }

        # 下载视频和字幕
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)

            video_info = {
                'title': info.get('title', ''),
                'duration': info.get('duration', 0),
                'uploader': info.get('uploader', ''),
                'description': info.get('description', ''),
                'thumbnail': info.get('thumbnail', ''),
            }

        # 查找下载的字幕文件
        subtitle_found = False
        for lang in ['zh-Hans', 'zh-CN', 'zh', 'en']:
            possible_subtitle = os.path.join(output_folder, f"{task_id}.{lang}.srt")
            if os.path.exists(possible_subtitle):
                # 重命名为统一的字幕文件名
                if possible_subtitle != subtitle_path:
                    os.rename(possible_subtitle, subtitle_path)
                subtitle_found = True
                break

        # 如果没有找到字幕，尝试使用腾讯云 ASR
        if not subtitle_found:
            print("未找到字幕文件，尝试使用腾讯云 ASR 生成字幕...")

            if not tencent_secret_id or not tencent_secret_key:
                return {
                    'success': False,
                    'error': '未找到字幕文件，且未配置腾讯云 ASR（需要 TENCENT_SECRET_ID 和 TENCENT_SECRET_KEY）'
                }

            # 使用 ASR 生成字幕
            asr_result = process_video_with_asr(
                video_path,
                task_id,
                tencent_secret_id,
                tencent_secret_key
            )

            if not asr_result['success']:
                return {
                    'success': False,
                    'error': f"ASR 生成字幕失败: {asr_result.get('error', '未知错误')}"
                }

            subtitle_path = asr_result['subtitle_path']
            print(f"ASR 字幕生成成功: {subtitle_path}")

        return {
            'success': True,
            'video_info': video_info,
            'video_path': video_path,
            'subtitle_path': subtitle_path
        }

    except Exception as e:
        return {
            'success': False,
            'error': f'下载失败: {str(e)}'
        }
