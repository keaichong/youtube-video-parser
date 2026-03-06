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


def analyze_with_claude(subtitle_path, model_type='hunyuan', max_retries=3):
    """
    使用 AI 分析字幕内容，生成视频章节

    Args:
        subtitle_path: 字幕文件路径
        model_type: 模型类型 ('hunyuan' 或 'claude')
        max_retries: 最大重试次数，默认 3 次

    Returns:
        dict: 包含章节信息的字典
    """
    last_error = None

    for attempt in range(max_retries):
        try:
            # 解析字幕文件
            subtitle_data = parse_srt_file(subtitle_path)

            # 将字幕内容合并为文本
            full_text = '\n'.join([f"[{item['start']} --> {item['end']}] {item['text']}"
                                   for item in subtitle_data])

            # 计算视频总时长（从最后一条字幕）
            if subtitle_data:
                last_subtitle = subtitle_data[-1]
                # 解析最后一条字幕的结束时间
                end_time_parts = last_subtitle['end'].split(':')
                if len(end_time_parts) == 3:  # HH:MM:SS,mmm
                    hours = int(end_time_parts[0])
                    minutes = int(end_time_parts[1])
                    seconds = float(end_time_parts[2].replace(',', '.'))
                    total_minutes = hours * 60 + minutes + seconds / 60
                else:
                    total_minutes = 10  # 默认值
            else:
                total_minutes = 10

            # 根据视频时长计算建议章节数
            if total_minutes <= 5:
                suggested_chapters = "2-3"
                chapter_duration = "2-3 分钟"
            elif total_minutes <= 10:
                suggested_chapters = "3-5"
                chapter_duration = "2-3 分钟"
            elif total_minutes <= 20:
                suggested_chapters = "5-7"
                chapter_duration = "3-4 分钟"
            elif total_minutes <= 30:
                suggested_chapters = "7-10"
                chapter_duration = "3-4 分钟"
            else:
                suggested_chapters = "8-10"
                chapter_duration = "4-6 分钟"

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
                model_name = "claude-sonnet-4-6"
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

视频总时长：约 {int(total_minutes)} 分钟
建议章节数量：{suggested_chapters} 个

字幕内容：
{full_text}

请按照以下 JSON 格式返回章节信息：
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
1. 根据内容主题变化划分章节，每个章节约 {chapter_duration}
2. 章节数量建议 {suggested_chapters} 个，最多不超过 10 个
3. 每个章节应该有清晰的主题，避免主题过于宽泛
4. 时间戳格式为 MM:SS 或 HH:MM:SS
5. 提供简洁的章节摘要（50-100字）
6. 提取 3-5 个核心关键词
7. 确保所有视频内容都被覆盖，无遗漏
8. 章节划分要细致，充分利用建议的章节数量
9. 只返回 JSON 格式，不要其他说明文字"""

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
                print(f"\n=== 开始转换章节时间 ===")
                for i, chapter in enumerate(chapters):
                    print(f"\n章节 {i+1}: {chapter.get('title', 'N/A')}")
                    print(f"  原始 start_time: {chapter.get('start_time', 'N/A')}")
                    print(f"  原始 end_time: {chapter.get('end_time', 'N/A')}")

                    chapter['start_seconds'] = time_to_seconds(chapter['start_time'])
                    chapter['end_seconds'] = time_to_seconds(chapter['end_time'])

                    print(f"  转换后 start_seconds: {chapter['start_seconds']}")
                    print(f"  转换后 end_seconds: {chapter['end_seconds']}")
                print(f"=== 章节时间转换完成 ===\n")

                return {
                    'success': True,
                    'chapters': chapters
                }
            else:
                last_error = 'AI 返回的格式不正确'
                if attempt < max_retries - 1:
                    print(f"尝试 {attempt + 1}/{max_retries} 失败: {last_error}，正在重试...")
                    continue
                else:
                    return {
                        'success': False,
                        'error': last_error
                    }

        except Exception as e:
            last_error = str(e)
            if attempt < max_retries - 1:
                print(f"尝试 {attempt + 1}/{max_retries} 失败: {last_error}，正在重试...")
                continue
            else:
                return {
                    'success': False,
                    'error': f'分析失败（已重试 {max_retries} 次）: {last_error}'
                }

    return {
        'success': False,
        'error': f'分析失败（已重试 {max_retries} 次）: {last_error}'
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
        # 移除可能的空格
        time_str = str(time_str).strip()

        parts = time_str.split(':')
        if len(parts) == 2:  # MM:SS
            minutes = int(parts[0])
            seconds = int(parts[1])
            result = minutes * 60 + seconds
            print(f"时间转换: {time_str} -> {result} 秒")
            return result
        elif len(parts) == 3:  # HH:MM:SS
            hours = int(parts[0])
            minutes = int(parts[1])
            seconds = int(parts[2])
            result = hours * 3600 + minutes * 60 + seconds
            print(f"时间转换: {time_str} -> {result} 秒")
            return result
        else:
            print(f"时间格式错误: {time_str}")
            return 0
    except Exception as e:
        print(f"时间转换失败: {time_str}, 错误: {str(e)}")
        return 0
