import os
import json
import time
import base64
import subprocess
from tencentcloud.common import credential
from tencentcloud.common.profile.client_profile import ClientProfile
from tencentcloud.common.profile.http_profile import HttpProfile
from tencentcloud.asr.v20190614 import asr_client, models


def extract_audio_from_video(video_path, audio_path):
    """
    从视频文件中提取音频（使用 ffmpeg）

    Args:
        video_path: 视频文件路径
        audio_path: 输出音频文件路径

    Returns:
        bool: 是否成功
    """
    try:
        print(f"正在从视频提取音频: {video_path}")

        # 使用 ffmpeg 提取音频并转换为 16kHz 单声道 WAV
        cmd = [
            'ffmpeg',
            '-i', video_path,
            '-vn',  # 不处理视频
            '-acodec', 'pcm_s16le',  # PCM 16-bit
            '-ar', '16000',  # 16kHz 采样率
            '-ac', '1',  # 单声道
            '-y',  # 覆盖输出文件
            audio_path
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode == 0:
            print(f"音频提取成功: {audio_path}")
            return True
        else:
            print(f"音频提取失败: {result.stderr}")
            return False

    except Exception as e:
        print(f"音频提取失败: {str(e)}")
        return False


def split_audio(audio_path, chunk_duration_ms=60000):
    """
    将音频文件分割成小块（使用 ffmpeg）

    Args:
        audio_path: 音频文件路径
        chunk_duration_ms: 每块时长（毫秒），默认 60 秒

    Returns:
        list: 音频块文件路径列表
    """
    try:
        # 获取音频时长
        cmd = [
            'ffprobe',
            '-v', 'error',
            '-show_entries', 'format=duration',
            '-of', 'default=noprint_wrappers=1:nokey=1',
            audio_path
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)
        total_duration = float(result.stdout.strip()) * 1000  # 转换为毫秒

        chunk_duration_sec = chunk_duration_ms / 1000
        num_chunks = int((total_duration + chunk_duration_ms - 1) // chunk_duration_ms)

        print(f"音频总时长: {total_duration/1000:.2f} 秒，将分割为 {num_chunks} 块")

        chunks = []
        base_path = audio_path.rsplit('.', 1)[0]

        for i in range(num_chunks):
            start_time = i * chunk_duration_sec
            chunk_path = f"{base_path}_chunk_{i}.wav"

            # 使用 ffmpeg 分割音频
            cmd = [
                'ffmpeg',
                '-i', audio_path,
                '-ss', str(start_time),
                '-t', str(chunk_duration_sec),
                '-acodec', 'copy',
                '-y',
                chunk_path
            ]

            subprocess.run(cmd, capture_output=True)

            end_time = min((i + 1) * chunk_duration_sec, total_duration / 1000)

            chunks.append({
                'path': chunk_path,
                'start_time': start_time,
                'end_time': end_time
            })

        return chunks

    except Exception as e:
        print(f"音频分割失败: {str(e)}")
        return []


def transcribe_audio_with_tencent(audio_path, secret_id, secret_key, region='ap-guangzhou'):
    """
    使用腾讯云 ASR 进行语音识别

    Args:
        audio_path: 音频文件路径
        secret_id: 腾讯云 SecretId
        secret_key: 腾讯云 SecretKey
        region: 地域，默认广州

    Returns:
        dict: 识别结果
    """
    try:
        # 创建认证对象
        cred = credential.Credential(secret_id, secret_key)

        # 配置 HTTP 选项
        httpProfile = HttpProfile()
        httpProfile.endpoint = "asr.tencentcloudapi.com"

        clientProfile = ClientProfile()
        clientProfile.httpProfile = httpProfile

        # 创建客户端
        client = asr_client.AsrClient(cred, region, clientProfile)

        # 读取音频文件
        with open(audio_path, 'rb') as f:
            audio_data = f.read()

        # Base64 编码
        audio_base64 = base64.b64encode(audio_data).decode('utf-8')

        # 构建请求
        req = models.CreateRecTaskRequest()
        params = {
            "EngineModelType": "16k_zh",  # 16k 中文模型
            "ChannelNum": 1,
            "ResTextFormat": 0,  # 0: 基础识别结果
            "SourceType": 1,  # 1: 音频 URL, 0: 音频数据
            "Data": audio_base64,
            "DataLen": len(audio_data)
        }
        req.from_json_string(json.dumps(params))

        # 发起请求
        resp = client.CreateRecTask(req)
        task_id = resp.Data.TaskId

        print(f"ASR 任务已创建: {task_id}")

        # 轮询查询结果
        return poll_asr_result(client, task_id)

    except Exception as e:
        print(f"ASR 识别失败: {str(e)}")
        return {
            'success': False,
            'error': str(e)
        }


def poll_asr_result(client, task_id, max_attempts=60, interval=5):
    """
    轮询查询 ASR 识别结果

    Args:
        client: ASR 客户端
        task_id: 任务 ID
        max_attempts: 最大尝试次数
        interval: 查询间隔（秒）

    Returns:
        dict: 识别结果
    """
    try:
        req = models.DescribeTaskStatusRequest()
        params = {
            "TaskId": task_id
        }
        req.from_json_string(json.dumps(params))

        for attempt in range(max_attempts):
            resp = client.DescribeTaskStatus(req)
            status = resp.Data.Status

            print(f"ASR 任务状态 ({attempt + 1}/{max_attempts}): {status}")

            if status == 2:  # 成功
                result_text = resp.Data.Result
                return {
                    'success': True,
                    'text': result_text
                }
            elif status == 3:  # 失败
                return {
                    'success': False,
                    'error': resp.Data.ErrorMsg
                }

            # 等待后继续查询
            time.sleep(interval)

        return {
            'success': False,
            'error': '识别超时'
        }

    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }


def generate_srt_from_asr(asr_results, output_path):
    """
    将 ASR 识别结果转换为 SRT 字幕文件

    Args:
        asr_results: ASR 识别结果列表
        output_path: 输出 SRT 文件路径

    Returns:
        bool: 是否成功
    """
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            index = 1

            for chunk_result in asr_results:
                if not chunk_result.get('success'):
                    continue

                text = chunk_result.get('text', '')
                start_time = chunk_result.get('start_time', 0)

                # 简单分句（按句号、问号、感叹号分割）
                sentences = []
                current = ''
                for char in text:
                    current += char
                    if char in ['。', '？', '！', '.', '?', '!']:
                        sentences.append(current.strip())
                        current = ''

                if current.strip():
                    sentences.append(current.strip())

                # 为每句生成字幕条目（假设每句 3 秒）
                sentence_duration = 3.0
                current_time = start_time

                for sentence in sentences:
                    if not sentence:
                        continue

                    start = format_srt_time(current_time)
                    end = format_srt_time(current_time + sentence_duration)

                    f.write(f"{index}\n")
                    f.write(f"{start} --> {end}\n")
                    f.write(f"{sentence}\n\n")

                    index += 1
                    current_time += sentence_duration

        print(f"SRT 字幕文件生成成功: {output_path}")
        return True

    except Exception as e:
        print(f"SRT 生成失败: {str(e)}")
        return False


def format_srt_time(seconds):
    """
    将秒数转换为 SRT 时间格式 (HH:MM:SS,mmm)

    Args:
        seconds: 秒数

    Returns:
        str: SRT 时间格式
    """
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)

    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def process_video_with_asr(video_path, task_id, secret_id, secret_key):
    """
    处理视频：提取音频 -> ASR 识别 -> 生成字幕

    Args:
        video_path: 视频文件路径
        task_id: 任务 ID
        secret_id: 腾讯云 SecretId
        secret_key: 腾讯云 SecretKey

    Returns:
        dict: 处理结果
    """
    try:
        base_path = video_path.rsplit('.', 1)[0]
        audio_path = f"{base_path}.wav"
        subtitle_path = f"{base_path}.srt"

        # 1. 提取音频
        if not extract_audio_from_video(video_path, audio_path):
            return {
                'success': False,
                'error': '音频提取失败'
            }

        # 2. 分割音频
        audio_chunks = split_audio(audio_path)
        if not audio_chunks:
            return {
                'success': False,
                'error': '音频分割失败'
            }

        # 3. 对每个音频块进行 ASR 识别
        asr_results = []
        for i, chunk in enumerate(audio_chunks):
            print(f"正在识别第 {i + 1}/{len(audio_chunks)} 块音频...")

            result = transcribe_audio_with_tencent(
                chunk['path'],
                secret_id,
                secret_key
            )

            result['start_time'] = chunk['start_time']
            result['end_time'] = chunk['end_time']
            asr_results.append(result)

            # 删除临时音频块
            try:
                os.remove(chunk['path'])
            except:
                pass

        # 4. 生成 SRT 字幕
        if not generate_srt_from_asr(asr_results, subtitle_path):
            return {
                'success': False,
                'error': 'SRT 生成失败'
            }

        # 5. 清理临时音频文件
        try:
            os.remove(audio_path)
        except:
            pass

        return {
            'success': True,
            'subtitle_path': subtitle_path
        }

    except Exception as e:
        return {
            'success': False,
            'error': f'ASR 处理失败: {str(e)}'
        }
