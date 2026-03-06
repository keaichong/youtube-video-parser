from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import uuid
import json
from dotenv import load_dotenv
from scripts.download_video import download_video
from scripts.analyze_subtitles import analyze_with_claude

load_dotenv()

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = 'uploads'
DOWNLOAD_FOLDER = 'downloads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

# 存储任务状态
tasks = {}

@app.route('/api/parse', methods=['POST'])
def parse_video():
    """接收视频 URL（YouTube 或 Bilibili），下载视频和字幕"""
    try:
        data = request.get_json()
        video_url = data.get('url')

        if not video_url:
            return jsonify({'error': '缺少视频 URL'}), 400

        # 生成唯一任务 ID
        task_id = str(uuid.uuid4())

        # 初始化任务状态
        tasks[task_id] = {
            'status': 'processing',
            'message': '正在下载视频和字幕...'
        }

        # 获取腾讯云 ASR 凭证（可选）
        tencent_secret_id = os.getenv('TENCENT_SECRET_ID')
        tencent_secret_key = os.getenv('TENCENT_SECRET_KEY')

        # 异步下载视频和字幕（这里简化为同步）
        result = download_video(
            video_url,
            DOWNLOAD_FOLDER,
            task_id,
            tencent_secret_id,
            tencent_secret_key
        )

        if result['success']:
            tasks[task_id] = {
                'status': 'completed',
                'video_info': result['video_info'],
                'video_path': result['video_path'],
                'subtitle_path': result['subtitle_path']
            }

            return jsonify({
                'task_id': task_id,
                'message': '视频和字幕下载成功'
            }), 200
        else:
            tasks[task_id] = {
                'status': 'failed',
                'message': result['error']
            }
            return jsonify({'error': result['error']}), 500

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analyze', methods=['POST'])
def analyze_video():
    """调用 AI 分析字幕，生成章节"""
    try:
        data = request.get_json()
        task_id = data.get('task_id')
        model_type = data.get('model_type', 'hunyuan')  # 默认使用混元

        if not task_id or task_id not in tasks:
            return jsonify({'error': '无效的任务 ID'}), 400

        task = tasks[task_id]
        subtitle_path = task.get('subtitle_path')

        if not subtitle_path or not os.path.exists(subtitle_path):
            return jsonify({'error': '字幕文件不存在'}), 404

        # 使用指定模型分析字幕
        analysis_result = analyze_with_claude(subtitle_path, model_type)

        if analysis_result['success']:
            chapters = analysis_result['chapters']

            # 计算总时长
            if chapters:
                last_chapter = chapters[-1]
                total_duration = last_chapter.get('end_time', '00:00')
            else:
                total_duration = '00:00'

            tasks[task_id]['analysis'] = chapters
            tasks[task_id]['status'] = 'analyzed'
            tasks[task_id]['model_type'] = model_type

            return jsonify({
                'chapters': chapters,
                'total_duration': total_duration,
                'model_type': model_type
            }), 200
        else:
            return jsonify({'error': analysis_result['error']}), 500

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/video/<task_id>', methods=['GET'])
def get_video(task_id):
    """获取处理后的视频文件"""
    try:
        if task_id not in tasks:
            return jsonify({'error': '任务不存在'}), 404

        task = tasks[task_id]
        video_path = task.get('video_path')

        if not video_path or not os.path.exists(video_path):
            return jsonify({'error': '视频文件不存在'}), 404

        return send_file(video_path, as_attachment=True)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/subtitles/<task_id>', methods=['GET'])
def get_subtitles(task_id):
    """获取字幕数据"""
    try:
        if task_id not in tasks:
            return jsonify({'error': '任务不存在'}), 404

        task = tasks[task_id]
        subtitle_path = task.get('subtitle_path')

        if not subtitle_path or not os.path.exists(subtitle_path):
            return jsonify({'error': '字幕文件不存在'}), 404

        # 解析 SRT 字幕文件
        import pysrt
        subs = pysrt.open(subtitle_path, encoding='utf-8')

        subtitle_data = []
        for sub in subs:
            # 转换时间为秒
            start_seconds = sub.start.hours * 3600 + sub.start.minutes * 60 + sub.start.seconds + sub.start.milliseconds / 1000
            end_seconds = sub.end.hours * 3600 + sub.end.minutes * 60 + sub.end.seconds + sub.end.milliseconds / 1000

            # 清理字幕文本
            text = sub.text.replace('\n', ' ').strip()

            # 过滤无效字幕：
            # 1. 文本为空
            # 2. 包含无效格式（如 [0:0.000,0:49.）
            # 3. 时间异常（开始时间 >= 结束时间）
            if not text:
                continue
            if '[' in text and ':' in text and '.' in text and text.count(':') > 2:
                continue
            if start_seconds >= end_seconds:
                continue

            subtitle_data.append({
                'start': start_seconds,
                'end': end_seconds,
                'text': text
            })

        return jsonify(subtitle_data), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/task/<task_id>', methods=['GET'])
def get_task_status(task_id):
    """获取任务状态"""
    try:
        if task_id not in tasks:
            return jsonify({'error': '任务不存在'}), 404

        return jsonify(tasks[task_id]), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
