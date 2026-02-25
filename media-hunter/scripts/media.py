#!/usr/bin/env python3
"""
Media Hunter - 全能视频媒体工具
整合功能：网站分析、m3u8提取、Cloudflare绕过、视频下载
"""

import argparse
import re
import json
import sys
import subprocess
import os
from urllib.request import Request, urlopen
from urllib.parse import urlparse, urljoin

# ============== 工具函数 ==============

def fetch_html(url, timeout=15, use_cloudscraper=False, verify_ssl=True):
    """获取页面HTML，可选择使用 cloudscraper"""
    if use_cloudscraper:
        try:
            import cloudscraper
            import urllib3
            import ssl
            urllib3.disable_warnings()
            
            scraper = cloudscraper.create_scraper(
                browser={'browser': 'chrome', 'platform': 'windows', 'desktop': True},
                ssl_context=None if verify_ssl else ssl._create_unverified_context()
            )
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = scraper.get(url, headers=headers, timeout=timeout, verify=verify_ssl)
            return response.text if response.status_code == 200 else None
        except:
            return None
    else:
        try:
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
            req = Request(url, headers=headers)
            with urlopen(req, timeout=timeout) as response:
                return response.read().decode('utf-8', errors='ignore')
        except:
            return None

# ============== 网站分析 ==============

def analyze_site(url):
    """分析视频网站类型"""
    print(f"🔍 正在分析: {url}\n")
    
    content = fetch_html(url)
    if not content:
        print("❌ 无法获取页面内容")
        return None
    
    info = {
        'url': url,
        'site_type': 'unknown',
        'player_type': 'unknown',
        'features': [],
        'url_patterns': [],
        'api_endpoints': []
    }
    
    # 检测 MacCMS
    if 'maccms' in content.lower():
        info['site_type'] = 'MacCMS (苹果CMS)'
        info['player_type'] = 'MacPlayer'
        info['features'].append('✓ 包含 maccms 关键词')
    
    if '/api.php/provide/vod/' in content:
        info['features'].append('✓ 发现 MacCMS API 路径')
    
    if '/vod/play/id/' in content and '/sid/' in content:
        info['features'].append('✓ URL结构: /vod/play/id/{id}/sid/{sid}')
    
    if '/vod/detail/id/' in content:
        info['features'].append('✓ URL结构: /vod/detail/id/{id}')
    
    # 检测 nnyy 类型
    if any(d in url for d in ['nnyy.in', 'nunuyy']):
        info['site_type'] = '努努影院 (nnyy)'
        info['features'].append('✓ 努努影院特定接口')
    
    # 检测 YouTube
    if any(d in url for d in ['youtube.com', 'youtu.be']):
        info['site_type'] = 'YouTube'
        info['player_type'] = 'YouTube Player'
        info['features'].append('✓ YouTube 视频平台')
        
        # 提取视频 ID
        video_id = extract_youtube_id(url)
        if video_id:
            info['features'].append(f'✓ 视频 ID: {video_id}')
            info['video_id'] = video_id
            
            # 尝试获取视频信息
            video_info = get_youtube_info(url)
            if video_info:
                info['video_title'] = video_info.get('title', 'Unknown')
                info['video_duration'] = video_info.get('duration', 'Unknown')
                info['video_uploader'] = video_info.get('uploader', 'Unknown')
                info['formats_count'] = video_info.get('formats_count', 0)
    
    # 检测今日头条/西瓜视频
    if any(d in url for d in ['toutiao.com', 'ixigua.com']):
        info['site_type'] = '今日头条/西瓜视频'
        info['player_type'] = '西瓜视频播放器'
        info['features'].append('✓ 今日头条/西瓜视频平台')
        
        # 提取视频 ID
        video_id = extract_toutiao_id(url)
        if video_id:
            info['features'].append(f'✓ 视频 ID: {video_id}')
            info['video_id'] = video_id
            
            # 尝试获取视频信息
            video_info = get_toutiao_info(url)
            if video_info:
                info['video_title'] = video_info.get('title', 'Unknown')
                info['video_duration'] = video_info.get('duration', 'Unknown')
                info['video_uploader'] = video_info.get('uploader', 'Unknown')
                info['formats_count'] = video_info.get('formats_count', 0)
    
    # 检测爱奇艺
    if any(d in url for d in ['iqiyi.com', 'iq.com']):
        info['site_type'] = '爱奇艺 (iQIYI)'
        info['player_type'] = '爱奇艺播放器'
        info['features'].append('✓ 爱奇艺视频平台')
        
        # 提取视频 ID
        video_id = extract_iqiyi_id(url)
        if video_id:
            info['features'].append(f'✓ 视频 ID: {video_id}')
            info['video_id'] = video_id
            
            # 尝试获取视频信息
            video_info = get_iqiyi_info(url)
            if video_info:
                info['video_title'] = video_info.get('title', 'Unknown')
                info['video_duration'] = video_info.get('duration', 'Unknown')
                info['video_uploader'] = video_info.get('uploader', 'Unknown')
                info['formats_count'] = video_info.get('formats_count', 0)
    
    # 检测抖音
    if any(d in url for d in ['douyin.com', 'iesdouyin.com']):
        info['site_type'] = '抖音 (Douyin)'
        info['player_type'] = '抖音播放器'
        info['features'].append('✓ 抖音短视频平台')
        
        # 提取视频 ID
        video_id = extract_douyin_id(url)
        if video_id:
            info['features'].append(f'✓ 视频 ID: {video_id}')
            info['video_id'] = video_id
            
            # 尝试获取视频信息
            video_info = get_douyin_info(url)
            if video_info:
                info['video_title'] = video_info.get('title', 'Unknown')
                info['video_duration'] = video_info.get('duration', 'Unknown')
                info['video_uploader'] = video_info.get('uploader', 'Unknown')
                info['formats_count'] = video_info.get('formats_count', 0)
                if 'description' in video_info:
                    info['video_desc'] = video_info.get('description', '')
    
    # 提取 URL 模式
    patterns = [
        r'(/vod/play/id/\d+/sid/\d+)',
        r'(/vod/detail/id/\d+)',
        r'(/_gp/\d+/)',
    ]
    
    for pattern in patterns:
        matches = re.findall(pattern, content)
        if matches:
            info['url_patterns'].extend(list(set(matches))[:3])
    
    return info

def extract_youtube_id(url):
    """从 YouTube URL 提取视频 ID"""
    patterns = [
        r'(?:youtube\.com/watch\?v=|youtu\.be/|youtube\.com/embed/)([a-zA-Z0-9_-]{11})',
        r'youtube\.com/shorts/([a-zA-Z0-9_-]{11})',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None

def get_youtube_info(url):
    """使用 yt-dlp 获取 YouTube 视频信息"""
    try:
        cmd = [
            'yt-dlp',
            '--dump-json',
            '--no-download',
            '--no-warnings',
            url
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0 and result.stdout:
            data = json.loads(result.stdout.strip().split('\n')[0])
            return {
                'title': data.get('title', 'Unknown'),
                'duration': format_duration(data.get('duration', 0)),
                'uploader': data.get('uploader', data.get('channel', 'Unknown')),
                'formats_count': len(data.get('formats', [])),
                'view_count': data.get('view_count', 0),
                'upload_date': data.get('upload_date', 'Unknown'),
                'description': data.get('description', '')[:200] + '...' if data.get('description') else ''
            }
    except Exception as e:
        pass
    
    return None

def format_duration(seconds):
    """格式化时长"""
    if not seconds:
        return 'Unknown'
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    if hours > 0:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"

def extract_toutiao_id(url):
    """从今日头条/西瓜视频 URL 提取视频 ID"""
    patterns = [
        r'toutiao\.com/video/(\d+)',
        r'ixigua\.com/(\d+)',
        r'ixigua\.com/i(\d+)',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None

def extract_iqiyi_id(url):
    """从爱奇艺 URL 提取视频 ID"""
    patterns = [
        r'iqiyi\.com/v_(\w+)',
        r'iqiyi\.com/w_(\w+)',
        r'iq\.com/play/(\w+)',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None

def extract_douyin_id(url):
    """从抖音 URL 提取视频 ID"""
    patterns = [
        r'douyin\.com/video/(\d+)',
        r'iesdouyin\.com/share/video/(\d+)',
        r'douyin\.com/\?video_id=(\d+)',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None

def get_iqiyi_info(url):
    """使用 yt-dlp 获取爱奇艺视频信息"""
    try:
        cmd = [
            'yt-dlp',
            '--dump-json',
            '--no-download',
            '--no-warnings',
            url
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0 and result.stdout:
            data = json.loads(result.stdout.strip().split('\n')[0])
            return {
                'title': data.get('title', 'Unknown'),
                'duration': format_duration(data.get('duration', 0)),
                'uploader': data.get('uploader', data.get('channel', 'Unknown')),
                'formats_count': len(data.get('formats', [])),
                'view_count': data.get('view_count', 0),
                'upload_date': data.get('upload_date', 'Unknown'),
                'description': data.get('description', '')[:200] + '...' if data.get('description') else ''
            }
    except Exception as e:
        pass
    
    return None

def get_douyin_info(url):
    """使用 yt-dlp 获取抖音视频信息"""
    try:
        cmd = [
            'yt-dlp',
            '--dump-json',
            '--no-download',
            '--no-warnings',
            url
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0 and result.stdout:
            data = json.loads(result.stdout.strip().split('\n')[0])
            return {
                'title': data.get('title', 'Unknown'),
                'duration': format_duration(data.get('duration', 0)),
                'uploader': data.get('uploader', data.get('channel', data.get('creator', 'Unknown'))),
                'formats_count': len(data.get('formats', [])),
                'view_count': data.get('view_count', 0),
                'upload_date': data.get('upload_date', 'Unknown'),
                'description': data.get('description', '')[:200] + '...' if data.get('description') else ''
            }
    except Exception as e:
        pass
    
    return None

def get_toutiao_info(url):
    """使用 yt-dlp 获取今日头条/西瓜视频信息"""
    try:
        cmd = [
            'yt-dlp',
            '--dump-json',
            '--no-download',
            '--no-warnings',
            url
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0 and result.stdout:
            data = json.loads(result.stdout.strip().split('\n')[0])
            return {
                'title': data.get('title', 'Unknown'),
                'duration': format_duration(data.get('duration', 0)),
                'uploader': data.get('uploader', data.get('channel', 'Unknown')),
                'formats_count': len(data.get('formats', [])),
                'view_count': data.get('view_count', 0),
                'upload_date': data.get('upload_date', 'Unknown'),
                'description': data.get('description', '')[:200] + '...' if data.get('description') else ''
            }
    except Exception as e:
        pass
    
    return None

def print_analysis(info):
    """打印分析结果"""
    if not info:
        return
    
    print("=" * 80)
    print("📊 网站分析结果")
    print("=" * 80)
    print(f"\n🌐 URL: {info['url']}")
    print(f"🎬 类型: {info['site_type']}")
    print(f"📺 播放器: {info['player_type']}")
    
    # 显示 YouTube 特有信息
    if info['site_type'] == 'YouTube':
        if 'video_title' in info:
            print(f"\n🎥 视频标题: {info['video_title']}")
        if 'video_duration' in info:
            print(f"⏱️  时长: {info['video_duration']}")
        if 'video_uploader' in info:
            print(f"👤 上传者: {info['video_uploader']}")
        if 'view_count' in info:
            print(f"👁️  观看次数: {info['view_count']:,}")
        if 'upload_date' in info:
            print(f"📅 上传日期: {info['upload_date']}")
        if 'formats_count' in info:
            print(f"📊 可用格式: {info['formats_count']} 种")
        if 'description' in info and info['description']:
            print(f"\n📝 简介:\n   {info['description']}")
    
    if info['features']:
        print(f"\n🔍 检测特征:")
        for feature in info['features']:
            print(f"   {feature}")
    
    if info['url_patterns']:
        print(f"\n🔗 URL 模式:")
        for pattern in info['url_patterns'][:5]:
            print(f"   - {pattern}")
    
    # 显示今日头条/西瓜视频特有信息
    if info['site_type'] == '今日头条/西瓜视频':
        if 'video_title' in info:
            print(f"\n🎥 视频标题: {info['video_title']}")
        if 'video_duration' in info:
            print(f"⏱️  时长: {info['video_duration']}")
        if 'video_uploader' in info:
            print(f"👤 上传者: {info['video_uploader']}")
        if 'formats_count' in info:
            print(f"📊 可用格式: {info['formats_count']} 种")
        if 'description' in info and info['description']:
            print(f"\n📝 简介:\n   {info['description']}")

    # YouTube 下载提示
    if info['site_type'] == 'YouTube':
        print("\n" + "=" * 80)
        print("💡 YouTube 视频下载方法:")
        print("   1. 使用 yt-dlp 直接下载:")
        print(f"      yt-dlp '{info['url']}' -o 'video.mp4'")
        print("   2. 查看所有可用格式:")
        print(f"      yt-dlp -F '{info['url']}'")
        print("   3. 下载最佳质量:")
        print(f"      yt-dlp -f 'bestvideo+bestaudio' '{info['url']}'")

    # 显示爱奇艺特有信息
    if info['site_type'] == '爱奇艺 (iQIYI)':
        if 'video_title' in info:
            print(f"\n🎥 视频标题: {info['video_title']}")
        if 'video_duration' in info:
            print(f"⏱️  时长: {info['video_duration']}")
        if 'video_uploader' in info:
            print(f"👤 上传者: {info['video_uploader']}")
        if 'formats_count' in info:
            print(f"📊 可用格式: {info['formats_count']} 种")
        if 'description' in info and info['description']:
            print(f"\n📝 简介:\n   {info['description']}")

    # 显示抖音特有信息
    if info['site_type'] == '抖音 (Douyin)':
        if 'video_title' in info:
            print(f"\n🎥 视频标题: {info['video_title']}")
        if 'video_duration' in info:
            print(f"⏱️  时长: {info['video_duration']}")
        if 'video_uploader' in info:
            print(f"👤 上传者: {info['video_uploader']}")
        if 'formats_count' in info:
            print(f"📊 可用格式: {info['formats_count']} 种")
        if 'video_desc' in info and info['video_desc']:
            print(f"\n📝 视频描述:\n   {info['video_desc']}")

    # YouTube 下载提示
    if info['site_type'] == 'YouTube':
        print("\n" + "=" * 80)
        print("💡 YouTube 视频下载方法:")
        print("   1. 使用 yt-dlp 直接下载:")
        print(f"      yt-dlp '{info['url']}' -o 'video.mp4'")
        print("   2. 查看所有可用格式:")
        print(f"      yt-dlp -F '{info['url']}'")
        print("   3. 下载最佳质量:")
        print(f"      yt-dlp -f 'bestvideo+bestaudio' '{info['url']}'")

    # 今日头条/西瓜视频下载提示
    if info['site_type'] == '今日头条/西瓜视频':
        print("\n" + "=" * 80)
        print("💡 今日头条/西瓜视频下载方法:")
        print("   1. 使用 yt-dlp 直接下载:")
        print(f"      yt-dlp '{info['url']}' -o 'video.mp4'")
        print("   2. 查看所有可用格式:")
        print(f"      yt-dlp -F '{info['url']}'")
        print("   3. 使用本工具下载:")
        print(f"      python3 media.py download '{info['url']}' -o video.mp4")

    # 爱奇艺下载提示
    if info['site_type'] == '爱奇艺 (iQIYI)':
        print("\n" + "=" * 80)
        print("💡 爱奇艺视频下载方法:")
        print("   1. 使用 yt-dlp 直接下载:")
        print(f"      yt-dlp '{info['url']}' -o 'video.mp4'")
        print("   2. 查看所有可用格式:")
        print(f"      yt-dlp -F '{info['url']}'")
        print("   3. 使用本工具下载:")
        print(f"      python3 media.py download '{info['url']}' -o video.mp4")

    # 抖音下载提示
    if info['site_type'] == '抖音 (Douyin)':
        print("\n" + "=" * 80)
        print("💡 抖音视频下载方法:")
        print("   1. 使用 yt-dlp 直接下载:")
        print(f"      yt-dlp '{info['url']}' -o 'video.mp4'")
        print("   2. 下载无水印版本:")
        print(f"      yt-dlp -f 'best' '{info['url']}' -o video.mp4")
        print("   3. 使用本工具下载:")
        print(f"      python3 media.py download '{info['url']}' -o video.mp4")

    print("\n" + "=" * 80)

# ============== m3u8 提取 ==============

def extract_m3u8_nnyy(url):
    """从努努影院提取 m3u8"""
    patterns = [
        r'/dianying/(\d+)\.html',
        r'/dianshiju/(\d+)\.html',
        r'/zongyi/(\d+)\.html',
        r'/dongman/(\d+)\.html'
    ]
    
    video_id = None
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            video_id = match.group(1)
            break
    
    if not video_id:
        return None
    
    episode_types = ['zheng_pian', 'hd', 'tc', '1', '2', '3']
    all_urls = []
    seen = set()
    
    for ep_type in episode_types:
        api_url = f"https://nnyy.in/_gp/{video_id}/{ep_type}"
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Referer': url
            }
            req = Request(api_url, headers=headers)
            with urlopen(req, timeout=8) as response:
                data = json.loads(response.read().decode('utf-8'))
            
            if 'video_plays' in data:
                for play in data['video_plays']:
                    video_url = play.get('play_data', '')
                    if video_url and video_url not in seen:
                        seen.add(video_url)
                        quality_map = {'zheng_pian': '正片', 'hd': '高清', 'tc': '抢先版'}
                        all_urls.append({
                            'url': video_url,
                            'source': play.get('src_site', 'unknown'),
                            'quality': quality_map.get(ep_type, ep_type),
                            'type': 'm3u8'
                        })
        except:
            continue
    
    return all_urls

def extract_m3u8_generic(content):
    """通用 m3u8 提取"""
    m3u8_pattern = r'(https?://[^\s"\'<>]+\.m3u8[^\s"\'<>]*)'
    matches = re.findall(m3u8_pattern, content, re.IGNORECASE)
    
    urls = []
    seen = set()
    for match in matches:
        clean = match.strip().rstrip('"\',')
        if clean not in seen:
            seen.add(clean)
            urls.append({
                'url': clean,
                'source': 'page',
                'quality': 'unknown',
                'type': 'm3u8'
            })
    
    return urls

def extract_youtube_formats(url):
    """提取 YouTube 视频格式信息"""
    try:
        cmd = ['yt-dlp', '-F', '--no-warnings', url]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')
            formats = []
            
            for line in lines:
                # 解析格式行 (ID EXT RESOLUTION FPS CH │ FILESIZE TBR PROTO │ VCODEC VBR ACODEC ABR ASR MORE)
                if line and not line.startswith('ID') and not line.startswith('-'):
                    parts = line.split()
                    if len(parts) >= 2:
                        format_id = parts[0]
                        ext = parts[1] if len(parts) > 1 else 'unknown'
                        resolution = parts[2] if len(parts) > 2 else 'unknown'
                        
                        formats.append({
                            'format_id': format_id,
                            'ext': ext,
                            'resolution': resolution,
                            'raw': line
                        })
            
            return formats
    except Exception as e:
        pass
    return None

def extract_toutiao_formats(url):
    """提取今日头条/西瓜视频格式信息"""
    try:
        cmd = ['yt-dlp', '-F', '--no-warnings', url]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')
            formats = []
            
            for line in lines:
                if line and not line.startswith('ID') and not line.startswith('-'):
                    parts = line.split()
                    if len(parts) >= 2:
                        format_id = parts[0]
                        ext = parts[1] if len(parts) > 1 else 'unknown'
                        resolution = parts[2] if len(parts) > 2 else 'unknown'
                        
                        formats.append({
                            'format_id': format_id,
                            'ext': ext,
                            'resolution': resolution,
                            'raw': line
                        })
            
            return formats
    except Exception as e:
        pass
    return None

def extract_iqiyi_formats(url):
    """提取爱奇艺视频格式信息"""
    try:
        cmd = ['yt-dlp', '-F', '--no-warnings', url]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')
            formats = []
            
            for line in lines:
                if line and not line.startswith('ID') and not line.startswith('-'):
                    parts = line.split()
                    if len(parts) >= 2:
                        format_id = parts[0]
                        ext = parts[1] if len(parts) > 1 else 'unknown'
                        resolution = parts[2] if len(parts) > 2 else 'unknown'
                        
                        formats.append({
                            'format_id': format_id,
                            'ext': ext,
                            'resolution': resolution,
                            'raw': line
                        })
            
            return formats
    except Exception as e:
        pass
    return None

def extract_douyin_formats(url):
    """提取抖音视频格式信息"""
    try:
        cmd = ['yt-dlp', '-F', '--no-warnings', url]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')
            formats = []
            
            for line in lines:
                if line and not line.startswith('ID') and not line.startswith('-'):
                    parts = line.split()
                    if len(parts) >= 2:
                        format_id = parts[0]
                        ext = parts[1] if len(parts) > 1 else 'unknown'
                        resolution = parts[2] if len(parts) > 2 else 'unknown'
                        
                        formats.append({
                            'format_id': format_id,
                            'ext': ext,
                            'resolution': resolution,
                            'raw': line
                        })
            
            return formats
    except Exception as e:
        pass
    return None

def extract_m3u8(url, use_bypass=False):
    """提取 m3u8 链接或视频格式"""
    print(f"🔍 正在提取: {url}\n")
    
    # YouTube 处理
    if any(d in url for d in ['youtube.com', 'youtu.be']):
        print("🎬 检测到 YouTube 视频，提取可用格式...\n")
        formats = extract_youtube_formats(url)
        
        if formats:
            # 转换为统一的返回格式
            results = []
            for fmt in formats[:20]:  # 限制前20个格式
                results.append({
                    'url': url,  # YouTube 使用原始URL配合format_id下载
                    'format_id': fmt['format_id'],
                    'quality': f"{fmt['ext']} {fmt['resolution']}",
                    'source': 'youtube',
                    'type': 'youtube'
                })
            return results
        else:
            # 如果无法提取格式，返回基本URL信息
            return [{
                'url': url,
                'quality': 'best',
                'source': 'youtube',
                'type': 'youtube'
            }]
    
    # 今日头条/西瓜视频处理
    if any(d in url for d in ['toutiao.com', 'ixigua.com']):
        print("🎬 检测到今日头条/西瓜视频，提取可用格式...\n")
        formats = extract_toutiao_formats(url)
        
        if formats:
            results = []
            for fmt in formats[:20]:
                results.append({
                    'url': url,
                    'format_id': fmt['format_id'],
                    'quality': f"{fmt['ext']} {fmt['resolution']}",
                    'source': 'ixigua',
                    'type': 'ixigua'
                })
            return results
        else:
            return [{
                'url': url,
                'quality': 'best',
                'source': 'ixigua',
                'type': 'ixigua'
            }]
    
    # 爱奇艺处理
    if any(d in url for d in ['iqiyi.com', 'iq.com']):
        print("🎬 检测到爱奇艺视频，提取可用格式...\n")
        formats = extract_iqiyi_formats(url)
        
        if formats:
            results = []
            for fmt in formats[:20]:
                results.append({
                    'url': url,
                    'format_id': fmt['format_id'],
                    'quality': f"{fmt['ext']} {fmt['resolution']}",
                    'source': 'iqiyi',
                    'type': 'iqiyi'
                })
            return results
        else:
            return [{
                'url': url,
                'quality': 'best',
                'source': 'iqiyi',
                'type': 'iqiyi'
            }]
    
    # 抖音处理
    if any(d in url for d in ['douyin.com', 'iesdouyin.com']):
        print("🎬 检测到抖音视频，提取可用格式...\n")
        formats = extract_douyin_formats(url)
        
        if formats:
            results = []
            for fmt in formats[:20]:
                results.append({
                    'url': url,
                    'format_id': fmt['format_id'],
                    'quality': f"{fmt['ext']} {fmt['resolution']}",
                    'source': 'douyin',
                    'type': 'douyin'
                })
            return results
        else:
            return [{
                'url': url,
                'quality': 'best',
                'source': 'douyin',
                'type': 'douyin'
            }]
    
    # 根据域名选择提取器
    if any(d in url for d in ['nnyy.in', 'nunuyy']):
        results = extract_m3u8_nnyy(url)
    else:
        content = fetch_html(url, use_cloudscraper=use_bypass)
        if not content:
            print("❌ 无法获取页面内容")
            return None
        results = extract_m3u8_generic(content)
    
    return results

def print_m3u8_results(results):
    """打印 m3u8 结果"""
    if not results:
        print("❌ 未找到视频地址")
        return
    
    print(f"\n✅ 找到 {len(results)} 个视频格式:\n")
    print("=" * 80)
    
    # 检查视频平台类型
    is_youtube = any(item.get('type') == 'youtube' for item in results)
    is_ixigua = any(item.get('type') == 'ixigua' for item in results)
    is_iqiyi = any(item.get('type') == 'iqiyi' for item in results)
    is_douyin = any(item.get('type') == 'douyin' for item in results)
    is_yt_dlp_platform = is_youtube or is_ixigua or is_iqiyi or is_douyin
    
    for i, item in enumerate(results, 1):
        if is_yt_dlp_platform:
            # yt-dlp 支持的平台格式显示
            if 'format_id' in item:
                print(f"\n{i}. 格式 {item['format_id']} - {item['quality']}")
                print(f"   下载命令: yt-dlp -f {item['format_id']} '{item['url']}'")
            else:
                print(f"\n{i}. {item['quality']}")
        else:
            # 普通 m3u8 显示
            print(f"\n{i}. {item['quality']}")
            print(f"   URL: {item['url']}")
            print(f"   来源: {item['source']}")
    
    print("\n" + "=" * 80)
    
    if is_youtube:
        print("\n💡 YouTube 视频下载方法:")
        print("   1. 下载最佳质量视频+音频:")
        print(f"      yt-dlp -f 'bestvideo+bestaudio' '{results[0]['url']}' -o video.mp4")
        print("   2. 下载特定格式 (如 22 号格式):")
        print(f"      yt-dlp -f 22 '{results[0]['url']}' -o video.mp4")
        print("   3. 只下载音频:")
        print(f"      yt-dlp -x --audio-format mp3 '{results[0]['url']}'")
    elif is_ixigua:
        print("\n💡 今日头条/西瓜视频下载方法:")
        print("   1. 下载最佳质量:")
        print(f"      yt-dlp '{results[0]['url']}' -o video.mp4")
        print("   2. 下载特定格式:")
        print(f"      yt-dlp -f <格式ID> '{results[0]['url']}' -o video.mp4")
        print("   3. 使用本工具下载:")
        print(f"      python3 media.py download '{results[0]['url']}' -o video.mp4")
    elif is_iqiyi:
        print("\n💡 爱奇艺视频下载方法:")
        print("   1. 下载最佳质量:")
        print(f"      yt-dlp '{results[0]['url']}' -o video.mp4")
        print("   2. 下载特定格式:")
        print(f"      yt-dlp -f <格式ID> '{results[0]['url']}' -o video.mp4")
        print("   3. 使用本工具下载:")
        print(f"      python3 media.py download '{results[0]['url']}' -o video.mp4")
    elif is_douyin:
        print("\n💡 抖音视频下载方法:")
        print("   1. 下载最佳质量:")
        print(f"      yt-dlp '{results[0]['url']}' -o video.mp4")
        print("   2. 下载无水印版本:")
        print(f"      yt-dlp -f 'best' '{results[0]['url']}' -o video.mp4")
        print("   3. 使用本工具下载:")
        print(f"      python3 media.py download '{results[0]['url']}' -o video.mp4")
    else:
        print("\n💡 使用 download 命令下载视频")
        print("   示例: media download \"<m3u8_url>\" -o video.mp4")

# ============== 视频下载 ==============

def get_video_formats(url):
    """获取视频所有可用格式"""
    try:
        cmd = ['yt-dlp', '-F', '--no-warnings', url]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')
            formats = []
            
            for line in lines:
                # 跳过无效行
                if not line or line.startswith('ID') or line.startswith('-') or line.startswith('['):
                    continue
                    
                parts = line.split()
                if len(parts) >= 2:
                    format_id = parts[0]
                    
                    # 过滤掉非格式ID的行（格式ID通常是数字或带+号的组合）
                    if not (format_id.isdigit() or '+' in format_id or format_id in ['best', 'worst']):
                        continue
                    
                    ext = parts[1] if len(parts) > 1 else 'unknown'
                    resolution = parts[2] if len(parts) > 2 else ''
                    fps = parts[3] if len(parts) > 3 else ''
                    filesize = ''
                    # 查找文件大小
                    if '│' in line:
                        sections = line.split('│')
                        if len(sections) > 1:
                            filesize_info = sections[1].strip().split()
                            if filesize_info:
                                filesize = filesize_info[0]
                    
                    formats.append({
                        'format_id': format_id,
                        'ext': ext,
                        'resolution': resolution,
                        'fps': fps,
                        'filesize': filesize,
                        'raw': line
                    })
            
            return formats
    except Exception as e:
        print(f"获取格式失败: {e}")
    return None

def select_format(formats, url):
    """显示格式列表并让用户选择"""
    if not formats:
        print("⚠️ 无法获取视频格式，将使用最佳质量下载")
        return 'best'
    
    print("\n" + "="*80)
    print("📊 可用视频格式")
    print("="*80)
    print("\n{:<4} {:<8} {:<12} {:<12} {:<10}".format("序号", "格式ID", "分辨率", "大小", "扩展名"))
    print("-"*80)
    
    # 只显示前30个格式，避免列表过长
    display_formats = formats[:30]
    
    for i, fmt in enumerate(display_formats, 1):
        print("{:<4} {:<8} {:<12} {:<12} {:<10}".format(
            i,
            fmt['format_id'],
            fmt['resolution'] or '-',
            fmt['filesize'] or '-',
            fmt['ext']
        ))
    
    if len(formats) > 30:
        print(f"\n... 还有 {len(formats) - 30} 个格式未显示")
    
    print("-"*80)
    print("\n💡 提示:")
    print("   • 输入数字(如 1)选择对应格式")
    print("   • 输入格式ID(如 137+140)选择特定格式")
    print("   • 输入 'best' 选择最佳质量(默认)")
    print("   • 输入 'audio' 仅下载音频")
    print("   • 直接回车使用最佳质量\n")
    
    while True:
        choice = input("请选择格式: ").strip()
        
        # 直接回车，使用最佳质量
        if not choice:
            return 'best'
        
        # 输入 'best'
        if choice.lower() == 'best':
            return 'best'
        
        # 输入 'audio'
        if choice.lower() == 'audio':
            return 'bestaudio'
        
        # 输入数字
        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(display_formats):
                selected = display_formats[idx]['format_id']
                print(f"✅ 已选择格式: {selected}")
                return selected
            else:
                print(f"❌ 无效的选择，请输入 1-{len(display_formats)} 之间的数字")
                continue
        
        # 输入格式ID
        # 验证格式ID是否存在
        valid_ids = [f['format_id'] for f in formats]
        if choice in valid_ids:
            print(f"✅ 已选择格式: {choice}")
            return choice
        else:
            print(f"⚠️ 格式ID '{choice}' 不在列表中，将尝试使用")
            return choice

def download_video(url, output=None, format_id=None, interactive=True):
    """下载视频"""
    if not output:
        output = "video.mp4"
    
    print(f"📥 正在下载: {url}")
    print(f"💾 保存到: {output}\n")
    
    # 判断是否是 yt-dlp 支持的平台
    is_yt_dlp_platform = any(d in url for d in [
        'youtube.com', 'youtu.be', 'toutiao.com', 'ixigua.com',
        'iqiyi.com', 'iq.com', 'douyin.com', 'iesdouyin.com'
    ])
    
    # 如果是 yt-dlp 平台且没有指定格式ID，显示格式选择菜单
    if is_yt_dlp_platform and not format_id and interactive:
        formats = get_video_formats(url)
        format_id = select_format(formats, url)
    elif not format_id:
        format_id = 'best'
    
    # YouTube 下载
    if any(d in url for d in ['youtube.com', 'youtu.be']):
        try:
            # 添加进度条参数
            cmd = ['yt-dlp', '--progress', '--newline', '-o', output, '-f', format_id, url]
            
            print(f"🎬 使用 yt-dlp 下载 YouTube 视频...")
            print(f"   格式: {format_id}")
            print(f"   输出: {output}")
            print(f"\n⏱️  开始下载，请稍候...\n")
            print("-" * 70)
            
            # 实时显示输出
            result = subprocess.run(cmd, timeout=600)
            print("-" * 70)
            
            if result.returncode == 0:
                print(f"\n✅ 下载完成: {output}")
                # 显示文件大小
                try:
                    import os
                    file_size = os.path.getsize(output)
                    print(f"📦 文件大小: {file_size / 1024 / 1024:.2f} MB")
                except:
                    pass
                return True
            else:
                print(f"\n❌ 下载失败")
                return False
        except subprocess.TimeoutExpired:
            print(f"\n⏱️ 下载超时 (超过10分钟)")
            return False
        except Exception as e:
            print(f"\n❌ 错误: {e}")
            return False
    
    # 今日头条/西瓜视频下载
    elif any(d in url for d in ['toutiao.com', 'ixigua.com']):
        try:
            cmd = ['yt-dlp', '--progress', '--newline', '-o', output, '-f', format_id, url]
            
            print(f"🎬 使用 yt-dlp 下载今日头条/西瓜视频...")
            print(f"   格式: {format_id}")
            print(f"   输出: {output}")
            print(f"\n⏱️  开始下载，请稍候...\n")
            print("-" * 70)
            
            result = subprocess.run(cmd, timeout=600)
            print("-" * 70)
            
            if result.returncode == 0:
                print(f"\n✅ 下载完成: {output}")
                try:
                    import os
                    file_size = os.path.getsize(output)
                    print(f"📦 文件大小: {file_size / 1024 / 1024:.2f} MB")
                except:
                    pass
                return True
            else:
                print(f"\n❌ 下载失败")
                return False
        except subprocess.TimeoutExpired:
            print(f"\n⏱️ 下载超时 (超过10分钟)")
            return False
        except Exception as e:
            print(f"\n❌ 错误: {e}")
            return False
    
    # 爱奇艺下载
    elif any(d in url for d in ['iqiyi.com', 'iq.com']):
        try:
            cmd = ['yt-dlp', '--progress', '--newline', '-o', output, '-f', format_id, url]
            
            print(f"🎬 使用 yt-dlp 下载爱奇艺视频...")
            print(f"   格式: {format_id}")
            print(f"   输出: {output}")
            print(f"\n⏱️  开始下载，请稍候...\n")
            print("-" * 70)
            
            result = subprocess.run(cmd, timeout=600)
            print("-" * 70)
            
            if result.returncode == 0:
                print(f"\n✅ 下载完成: {output}")
                try:
                    import os
                    file_size = os.path.getsize(output)
                    print(f"📦 文件大小: {file_size / 1024 / 1024:.2f} MB")
                except:
                    pass
                return True
            else:
                print(f"\n❌ 下载失败")
                return False
        except subprocess.TimeoutExpired:
            print(f"\n⏱️ 下载超时 (超过10分钟)")
            return False
        except Exception as e:
            print(f"\n❌ 错误: {e}")
            return False
    
    # 抖音下载
    elif any(d in url for d in ['douyin.com', 'iesdouyin.com']):
        try:
            cmd = ['yt-dlp', '--progress', '--newline', '-o', output, '-f', format_id, url]
            
            print(f"🎬 使用 yt-dlp 下载抖音视频...")
            print(f"   格式: {format_id}")
            print(f"   输出: {output}")
            print(f"\n⏱️  开始下载，请稍候...\n")
            print("-" * 70)
            
            result = subprocess.run(cmd, timeout=600)
            print("-" * 70)
            
            if result.returncode == 0:
                print(f"\n✅ 下载完成: {output}")
                try:
                    import os
                    file_size = os.path.getsize(output)
                    print(f"📦 文件大小: {file_size / 1024 / 1024:.2f} MB")
                except:
                    pass
                return True
            else:
                print(f"\n❌ 下载失败")
                return False
        except subprocess.TimeoutExpired:
            print(f"\n⏱️ 下载超时 (超过10分钟)")
            return False
        except Exception as e:
            print(f"\n❌ 错误: {e}")
            return False
    
    # m3u8 下载
    elif '.m3u8' in url:
        # 尝试提取 referer 域名
        parsed = urlparse(url)
        
        # 对于第三方视频源，使用 nnyy.in 作为 referer
        if any(domain in parsed.netloc for domain in ['jisuziyuanbf', 'xluuss', 'gsuus', 'ijycnd', 
                                                       'bfvvs', 'lz15uu', 'ffzy-play', 'qrssuv', 'yuglf']):
            referer = "https://nnyy.in/"
        else:
            referer = f"{parsed.scheme}://{parsed.netloc}/"
        
        # 构建带有 headers 的 ffmpeg 命令
        headers = (
            "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36\r\n"
            f"Referer: {referer}\r\n"
            "Accept: */*\r\n"
        )
        
        cmd = [
            'ffmpeg',
            '-hide_banner',
            '-loglevel', 'error',
            '-stats',
            '-headers', headers,
            '-i', url,
            '-c', 'copy',
            '-bsf:a', 'aac_adtstoasc',
            '-y', output
        ]
        
        try:
            print(f"🎬 使用 ffmpeg 下载 m3u8 视频...")
            print(f"   输出: {output}")
            print(f"   Referer: {referer}")
            print(f"\n⏱️  开始下载，请稍候...\n")
            
            # 使用 stderr 显示进度
            result = subprocess.run(cmd, timeout=600)
            print("-" * 70)
            
            if result.returncode == 0:
                # 验证文件是否有效
                try:
                    import os
                    file_size = os.path.getsize(output)
                    if file_size < 1024:
                        print(f"\n❌ 下载失败: 文件太小 ({file_size} 字节)")
                        os.remove(output)
                        return False
                    print(f"\n✅ 下载完成: {output}")
                    print(f"📦 文件大小: {file_size / 1024 / 1024:.2f} MB")
                    return True
                except Exception as e:
                    print(f"\n❌ 错误: {e}")
                    return False
            else:
                print(f"\n❌ 下载失败 (错误码: {result.returncode})")
                # 删除可能不完整的文件
                try:
                    import os
                    if os.path.exists(output):
                        os.remove(output)
                        print(f"   已删除不完整文件: {output}")
                except:
                    pass
                return False
        except subprocess.TimeoutExpired:
            print(f"\n⏱️ 下载超时 (超过5分钟)")
            # 删除可能不完整的文件
            try:
                import os
                if os.path.exists(output):
                    os.remove(output)
                    print(f"   已删除不完整文件: {output}")
            except:
                pass
            return False
        except Exception as e:
            print(f"\n❌ 错误: {e}")
            # 删除可能不完整的文件
            try:
                import os
                if os.path.exists(output):
                    os.remove(output)
                    print(f"   已删除不完整文件: {output}")
            except:
                pass
            return False
    else:
        print("❌ 不支持的 URL 格式")
        print("   支持的格式: m3u8, YouTube, 今日头条/西瓜视频, 爱奇艺, 抖音")
        return False

# ============== 主程序 ==============

def main():
    parser = argparse.ArgumentParser(
        description='Media Hunter - 全能视频媒体工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
功能模式:
  analyze    分析视频网站类型和结构
  extract    提取 m3u8 视频链接
  fetch      绕过 Cloudflare 获取页面内容
  download   下载视频

使用示例:
  # 分析网站
  python3 media.py analyze "https://www.555kdy.cc/"
  
  # 提取 m3u8（自动识别网站类型）
  python3 media.py extract "https://nnyy.in/dianying/20265556.html"
  
  # 绕过 Cloudflare 提取
  python3 media.py extract "https://www.555kdy.cc/vod/detail/id/7.html" --bypass
  
  # 获取页面内容
  python3 media.py fetch "https://www.555kdy.cc/" --output page.html
  
  # 下载视频
  python3 media.py download "https://example.com/video.m3u8" -o movie.mp4
        '''
    )
    
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # analyze 命令
    analyze_parser = subparsers.add_parser('analyze', help='分析视频网站')
    analyze_parser.add_argument('url', help='目标网站 URL')
    
    # extract 命令
    extract_parser = subparsers.add_parser('extract', help='提取 m3u8 链接')
    extract_parser.add_argument('url', help='视频页面 URL')
    extract_parser.add_argument('--bypass', action='store_true', help='使用 Cloudflare 绕过')
    extract_parser.add_argument('--json', '-j', action='store_true', help='JSON 输出')
    
    # fetch 命令
    fetch_parser = subparsers.add_parser('fetch', help='获取页面内容')
    fetch_parser.add_argument('url', help='目标 URL')
    fetch_parser.add_argument('--bypass', action='store_true', help='使用 Cloudflare 绕过')
    fetch_parser.add_argument('--output', '-o', help='保存到文件')
    fetch_parser.add_argument('--no-verify', action='store_true', help='禁用 SSL 验证')
    
    # download 命令
    download_parser = subparsers.add_parser('download', help='下载视频')
    download_parser.add_argument('url', help='视频 URL (支持 m3u8 和 YouTube)')
    download_parser.add_argument('-o', '--output', default='video.mp4', help='输出文件名')
    download_parser.add_argument('-f', '--format', dest='format_id', help='YouTube 格式 ID (如 22, 137+140)')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # 执行对应命令
    if args.command == 'analyze':
        info = analyze_site(args.url)
        print_analysis(info)
    
    elif args.command == 'extract':
        results = extract_m3u8(args.url, use_bypass=args.bypass)
        if args.json:
            print(json.dumps(results, indent=2, ensure_ascii=False) if results else '[]')
        else:
            print_m3u8_results(results)
    
    elif args.command == 'fetch':
        content = fetch_html(
            args.url, 
            use_cloudscraper=args.bypass, 
            verify_ssl=not args.no_verify
        )
        if content:
            print(f"✅ 成功获取 {len(content)} 字符")
            if args.output:
                with open(args.output, 'w', encoding='utf-8') as f:
                    f.write(content)
                print(f"💾 已保存到: {args.output}")
            else:
                print(content[:2000])  # 只显示前2000字符
        else:
            print("❌ 获取失败")
            sys.exit(1)
    
    elif args.command == 'download':
        success = download_video(args.url, args.output, getattr(args, 'format_id', None))
        sys.exit(0 if success else 1)

if __name__ == '__main__':
    main()
