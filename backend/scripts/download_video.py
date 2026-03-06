import yt_dlp
import os


def download_youtube_video(url, output_folder, task_id):
    """
    使用 yt-dlp 下载 YouTube 视频和字幕

    Args:
        url: YouTube 视频 URL
        output_folder: 输出文件夹路径
        task_id: 任务唯一标识符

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
            'cookiesfrombrowser': ('chrome',),  # 使用 Chrome 浏览器的 cookies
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

        if not subtitle_found:
            return {
                'success': False,
                'error': '未找到字幕文件，请确保视频有可用字幕'
            }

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
