#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
环境检测脚本 - 验证所有依赖和工具是否正确安装
"""

import sys
import subprocess

def check_python_packages():
    """检查 Python 包"""
    print("🔍 检查 Python 依赖...")
    packages = [
        'flask',
        'flask_cors',
        'anthropic',
        'yt_dlp',
        'pysrt',
        'dotenv'
    ]

    for package in packages:
        try:
            __import__(package)
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package} - 未安装")
            return False

    return True

def check_ffmpeg():
    """检查 FFmpeg"""
    print("\n🔍 检查 FFmpeg...")
    try:
        result = subprocess.run(['ffmpeg', '-version'],
                              capture_output=True,
                              text=True,
                              timeout=5)
        if result.returncode == 0:
            print("  ✅ FFmpeg 已安装")
            # 检查 libass 支持
            result = subprocess.run(['ffmpeg', '-filters'],
                                  capture_output=True,
                                  text=True,
                                  timeout=5)
            if 'subtitles' in result.stdout:
                print("  ✅ FFmpeg 支持字幕处理 (libass)")
                return True
            else:
                print("  ⚠️  FFmpeg 不支持字幕处理")
                return False
        else:
            print("  ❌ FFmpeg 未正确安装")
            return False
    except Exception as e:
        print(f"  ❌ FFmpeg 检查失败: {e}")
        return False

def check_env_file():
    """检查环境变量文件"""
    print("\n🔍 检查环境配置...")
    import os

    if os.path.exists('.env'):
        print("  ✅ .env 文件存在")
        from dotenv import load_dotenv
        load_dotenv()

        api_key = os.getenv('ANTHROPIC_API_KEY')
        if api_key and api_key != 'your_api_key_here':
            print("  ✅ ANTHROPIC_API_KEY 已配置")
            return True
        else:
            print("  ⚠️  ANTHROPIC_API_KEY 未配置或使用默认值")
            print("     请编辑 .env 文件并设置你的 API Key")
            return False
    else:
        print("  ⚠️  .env 文件不存在")
        print("     请复制 .env.example 为 .env 并配置 API Key")
        return False

def check_directories():
    """检查必要的目录"""
    print("\n🔍 检查目录结构...")
    import os

    dirs = ['downloads', 'uploads']
    for dir_name in dirs:
        if os.path.exists(dir_name):
            print(f"  ✅ {dir_name}/ 目录存在")
        else:
            print(f"  ⚠️  {dir_name}/ 目录不存在，正在创建...")
            os.makedirs(dir_name, exist_ok=True)
            print(f"  ✅ {dir_name}/ 目录已创建")

    return True

def main():
    print("=" * 60)
    print("YouTube 视频智能解析系统 - 环境检测")
    print("=" * 60)

    results = []

    # 检查 Python 版本
    print(f"\n📌 Python 版本: {sys.version}")

    # 执行各项检查
    results.append(("Python 依赖", check_python_packages()))
    results.append(("FFmpeg", check_ffmpeg()))
    results.append(("环境配置", check_env_file()))
    results.append(("目录结构", check_directories()))

    # 总结
    print("\n" + "=" * 60)
    print("检测结果总结")
    print("=" * 60)

    all_passed = True
    for name, passed in results:
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"{name:.<30} {status}")
        if not passed:
            all_passed = False

    print("=" * 60)

    if all_passed:
        print("\n🎉 所有检查通过！系统已准备就绪。")
        print("\n启动后端服务:")
        print("  python app.py")
        return 0
    else:
        print("\n⚠️  部分检查未通过，请根据上述提示进行修复。")
        return 1

if __name__ == '__main__':
    sys.exit(main())
