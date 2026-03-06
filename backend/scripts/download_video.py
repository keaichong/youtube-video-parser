import yt_dlp
import os
import re
import json
from .tencent_asr import process_video_with_asr


def load_auth_config():
    """
    加载认证配置文件

    Returns:
        dict: 认证配置
    """
    config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config', 'auth.json')
    if os.path.exists(config_path):
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}


def detect_platform(url):
    """
    检测视频平台类型

    Args:
        url: 视频 URL

    Returns:
        str: 'youtube', 'bilibili', 或 'unknown'
    """
    if re.search(r'(youtube\.com|youtu\.be)', url):
        return 'youtube'
    elif re.search(r'bilibili\.com', url):
        return 'bilibili'
    else:
        return 'unknown'


def download_video(url, output_folder, task_id, tencent_secret_id=None, tencent_secret_key=None):
    """
    使用 yt-dlp 下载视频和字幕（支持 YouTube 和 Bilibili）

    Args:
        url: 视频 URL（YouTube 或 Bilibili）
        output_folder: 输出文件夹路径
        task_id: 任务唯一标识符
        tencent_secret_id: 腾讯云 SecretId（可选，用于 ASR）
        tencent_secret_key: 腾讯云 SecretKey（可选，用于 ASR）

    Returns:
        dict: 包含下载结果的字典
    """
    try:
        # 检测视频平台
        platform = detect_platform(url)
        print(f"检测到视频平台: {platform}")

        # 设置输出文件名
        video_filename = f"{task_id}.mp4"
        subtitle_filename = f"{task_id}.srt"

        video_path = os.path.join(output_folder, video_filename)
        subtitle_path = os.path.join(output_folder, subtitle_filename)

        # yt-dlp 基础配置选项
        ydl_opts = {
            'outtmpl': os.path.join(output_folder, f"{task_id}.%(ext)s"),
            'writesubtitles': True,
            'writeautomaticsub': True,
            'subtitleslangs': ['zh-Hans', 'zh-CN', 'zh', 'en'],
            'subtitlesformat': 'srt',
            'skip_download': True,  # 默认不下载视频，只下载字幕
            'quiet': False,
            'no_warnings': False,
        }

        # 根据平台添加特定配置
        if platform == 'youtube':
            ydl_opts['format'] = 'best[ext=mp4]'
            ydl_opts['extractor_args'] = {
                'youtube': {
                    'player_client': ['android', 'web'],
                    'player_skip': ['webpage', 'configs'],
                }
            }
        elif platform == 'bilibili':
            # Bilibili 需要合并音视频流
            ydl_opts['format'] = 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best'

            # 加载 Bilibili 认证信息
            auth_config = load_auth_config()
            bilibili_auth = auth_config.get('bilibili', {})

            if bilibili_auth.get('SESSDATA'):
                # 使用 cookies 认证
                ydl_opts['cookiefile'] = None  # 不使用文件
                # 直接设置 cookies
                import http.cookiejar
                cookie_jar = http.cookiejar.CookieJar()
                cookie = http.cookiejar.Cookie(
                    version=0, name='SESSDATA', value=bilibili_auth['SESSDATA'],
                    port=None, port_specified=False,
                    domain='.bilibili.com', domain_specified=True, domain_initial_dot=True,
                    path='/', path_specified=True,
                    secure=False, expires=None, discard=True,
                    comment=None, comment_url=None, rest={}, rfc2109=False
                )
                cookie_jar.set_cookie(cookie)
                ydl_opts['cookiejar'] = cookie_jar
                print("使用 Bilibili SESSDATA 认证")

        # 第一步：先尝试只下载字幕
        print("尝试下载字幕...")
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)

            video_info = {
                'title': info.get('title', ''),
                'duration': info.get('duration', 0),
                'uploader': info.get('uploader', ''),
                'description': info.get('description', ''),
                'thumbnail': info.get('thumbnail', ''),
                'url': url,  # 保存原始 URL 用于前端播放
            }

        # 查找下载的字幕文件
        subtitle_found = False

        # Bilibili 通常没有传统字幕，只有弹幕
        if platform == 'bilibili':
            print("Bilibili 视频通常没有传统字幕")
        else:
            # 尝试查找 YouTube 字幕
            for lang in ['zh-Hans', 'zh-CN', 'zh', 'en']:
                possible_subtitle = os.path.join(output_folder, f"{task_id}.{lang}.srt")
                if os.path.exists(possible_subtitle):
                    # 重命名为统一的字幕文件名
                    if possible_subtitle != subtitle_path:
                        os.rename(possible_subtitle, subtitle_path)
                    subtitle_found = True
                    print(f"找到字幕文件: {lang}")
                    break

        # 如果没有找到字幕，需要下载视频并使用 ASR
        if not subtitle_found:
            print("未找到字幕文件，需要下载视频并使用 ASR 生成字幕...")

            if not tencent_secret_id or not tencent_secret_key:
                return {
                    'success': False,
                    'error': '未找到字幕文件，且未配置腾讯云 ASR（需要 TENCENT_SECRET_ID 和 TENCENT_SECRET_KEY）'
                }

            # 重新配置 yt-dlp 下载视频
            ydl_opts['skip_download'] = False

            print("正在下载视频...")
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])

            # 检查视频文件是否存在
            if not os.path.exists(video_path):
                return {
                    'success': False,
                    'error': '视频下载失败'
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
            'video_path': video_path if os.path.exists(video_path) else None,
            'subtitle_path': subtitle_path,
            'has_video': os.path.exists(video_path)  # 标记是否下载了视频
        }

    except Exception as e:
        return {
            'success': False,
            'error': f'下载失败: {str(e)}'
        }
