import pysrt
import os
import json
import re
import httpx
from openai import OpenAI


def parse_srt_file(subtitle_path):
    """
    解析 SRT 字幕文件

    Args:
        subtitle_path: 字幕文件路径

    Returns:
        list: 字幕条目列表
    """
    try:
        subs = pysrt.open(subtitle_path, encoding='utf-8')

        subtitle_data = []
        for sub in subs:
            subtitle_data.append({
                'index': sub.index,
                'start': str(sub.start),
                'end': str(sub.end),
                'text': sub.text
            })

        return subtitle_data
    except Exception as e:
        raise Exception(f'解析字幕文件失败: {str(e)}')


def get_hunyuan_client(api_key: str):
    """获取腾讯混元客户端"""
    http_client = httpx.Client(
        trust_env=False,
        verify=False,
        timeout=60.0
    )

    return OpenAI(
        api_key=api_key,
        base_url="https://api.hunyuan.cloud.tencent.com/v1",
        http_client=http_client
    )


def get_claude_client(api_key: str, base_url: str):
    """获取 Claude 客户端（通过代理）"""
    http_client = httpx.Client(
        timeout=60.0
    )

    return OpenAI(
        api_key=api_key,
        base_url=base_url,
        http_client=http_client
    )


def analyze_with_claude(subtitle_path, model_type='hunyuan'):
    """
    使用 AI 分析字幕内容，生成视频章节

    Args:
        subtitle_path: 字幕文件路径
        model_type: 模型类型 ('hunyuan' 或 'claude')

    Returns:
        dict: 包含章节信息的字典
    """
    try:
        # 解析字幕文件
        subtitle_data = parse_srt_file(subtitle_path)

        # 将字幕内容合并为文本
        full_text = '\n'.join([f"[{item['start']} --> {item['end']}] {item['text']}"
                               for item in subtitle_data])

        # 根据模型类型选择客户端
        if model_type == 'claude':
            api_key = os.getenv('CLAUDE_API_KEY')
            base_url = os.getenv('CLAUDE_BASE_URL')
            if not api_key or not base_url:
                return {
                    'success': False,
                    'error': '未设置 CLAUDE_API_KEY 或 CLAUDE_BASE_URL 环境变量'
                }
            client = get_claude_client(api_key, base_url)
            model_name = "claude-3-5-sonnet-20241022"
            max_tokens = 4096
        else:  # hunyuan
            api_key = os.getenv('HUNYUAN_API_KEY')
            if not api_key:
                return {
                    'success': False,
                    'error': '未设置 HUNYUAN_API_KEY 环境变量'
                }
            client = get_hunyuan_client(api_key)
            model_name = "hunyuan-lite"
            max_tokens = 2000

        # 构建提示词
        prompt = f"""请分析以下视频字幕内容，将视频划分为有意义的章节。

字幕内容：
{full_text[:3000]}

请按照以下 JSON 格式返回章节信息（控制在 10 个章节以内）：
{{
  "chapters": [
    {{
      "title": "章节标题（10-20字）",
      "start_time": "00:00",
      "end_time": "03:15",
      "summary": "章节内容摘要（50-100字）",
      "keywords": ["关键词1", "关键词2", "关键词3"]
    }}
  ]
}}

要求：
1. 根据内容主题变化划分章节，每个章节 2-5 分钟
2. 章节数量控制在 10 个以内
3. 每个章节应该有清晰的主题
4. 时间戳格式为 MM:SS 或 HH:MM:SS
5. 提供简洁的章节摘要（50-100字）
6. 提取 3-5 个核心关键词
7. 确保所有视频内容都被覆盖，无遗漏
8. 只返回 JSON 格式，不要其他说明文字"""

        # 调用 AI API
        response = client.chat.completions.create(
            model=model_name,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=max_tokens
        )

        # 解析响应
        response_text = response.choices[0].message.content

        # 尝试提取 JSON
        json_match = re.search(r'\{[\s\S]*\}', response_text)
        if json_match:
            chapters_data = json.loads(json_match.group())
            chapters = chapters_data.get('chapters', [])

            # 转换时间字符串为秒数
            for chapter in chapters:
                chapter['start_seconds'] = time_to_seconds(chapter['start_time'])
                chapter['end_seconds'] = time_to_seconds(chapter['end_time'])
        else:
            return {
                'success': False,
                'error': 'AI 返回的格式不正确'
            }

        return {
            'success': True,
            'chapters': chapters
        }

    except Exception as e:
        return {
            'success': False,
            'error': f'分析失败: {str(e)}'
        }


def time_to_seconds(time_str):
    """
    将时间字符串转换为秒数

    Args:
        time_str: 时间字符串，格式为 MM:SS 或 HH:MM:SS

    Returns:
        int: 秒数
    """
    try:
        parts = time_str.split(':')
        if len(parts) == 2:  # MM:SS
            minutes, seconds = map(int, parts)
            return minutes * 60 + seconds
        elif len(parts) == 3:  # HH:MM:SS
            hours, minutes, seconds = map(int, parts)
            return hours * 3600 + minutes * 60 + seconds
        else:
            return 0
    except:
        return 0
