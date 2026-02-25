# Media Hunter - 全能视频媒体工具

整合功能：网站分析、m3u8提取、Cloudflare绕过、视频下载

## 功能

- 🔍 **analyze** - 分析视频网站类型（MacCMS、nnyy、YouTube等）
- 🔗 **extract** - 自动提取 m3u8 视频链接或 YouTube 格式
- 🌐 **fetch** - 绕过 Cloudflare 防护获取页面
- 📥 **download** - 下载视频（支持 m3u8 和 YouTube）

## 安装依赖

```bash
pip3 install cloudscraper
```

## 使用方法

### 1. 分析网站

```bash
# 分析视频网站
python3 scripts/media.py analyze "https://www.555kdy.cc/"

# 分析 YouTube 视频
python3 scripts/media.py analyze "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
```

**输出示例（YouTube）**:
```
📊 网站分析结果
🌐 URL: https://www.youtube.com/watch?v=dQw4w9WgXcQ
🎬 类型: YouTube
📺 播放器: YouTube Player

🎥 视频标题: Rick Astley - Never Gonna Give You Up
⏱️  时长: 3:33
👤 上传者: Rick Astley
👁️  观看次数: 1,234,567,890
📅 上传日期: 20091025
📊 可用格式: 18 种

💡 YouTube 视频下载方法:
   1. 使用 yt-dlp 直接下载:
      yt-dlp 'URL' -o 'video.mp4'
   2. 查看所有可用格式:
      yt-dlp -F 'URL'
   3. 下载最佳质量:
      yt-dlp -f 'bestvideo+bestaudio' 'URL'
```

### 2. 提取视频链接

#### 提取 m3u8（nnyy 等网站）

```bash
python3 scripts/media.py extract "https://nnyy.in/dianying/20265556.html"
```

#### 提取 YouTube 格式

```bash
# 查看所有可用格式
python3 scripts/media.py extract "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

# JSON 输出
python3 scripts/media.py extract "URL" --json
```

**输出示例**:
```
✅ 找到 18 个视频格式:

1. 格式 18 - mp4 640x360
   下载命令: yt-dlp -f 18 'URL'

2. 格式 22 - mp4 1280x720
   下载命令: yt-dlp -f 22 'URL'

3. 格式 137+140 - video 1920x1080 + audio
   下载命令: yt-dlp -f '137+140' 'URL'

💡 YouTube 视频下载方法:
   1. 下载最佳质量视频+音频:
      yt-dlp -f 'bestvideo+bestaudio' 'URL' -o video.mp4
   2. 下载特定格式 (如 22 号格式):
      yt-dlp -f 22 'URL' -o video.mp4
   3. 只下载音频:
      yt-dlp -x --audio-format mp3 'URL'
```

### 3. 获取页面内容

```bash
# 普通获取
python3 scripts/media.py fetch "https://www.555kdy.cc/"

# 绕过 Cloudflare
python3 scripts/media.py fetch "https://www.555kdy.cc/" --bypass

# 保存到文件
python3 scripts/media.py fetch "https://www.555kdy.cc/" -o page.html
```

### 4. 下载视频

#### 下载 m3u8 视频

```bash
python3 scripts/media.py download "https://example.com/video.m3u8" -o movie.mp4
```

#### 下载 YouTube 视频

```bash
# 下载（会自动显示格式选择菜单）
python3 scripts/media.py download "https://www.youtube.com/watch?v=dQw4w9WgXcQ" -o rickroll.mp4

# 下载时实时显示进度和耗时
# [download]   12.5% of ~15.23MiB at  2.56MiB/s ETA 00:45

# 直接指定格式下载（跳过选择菜单）
python3 scripts/media.py download "URL" -f 22 -o video_720p.mp4

# 只下载音频
python3 scripts/media.py download "URL" -f 'bestaudio' -o audio.m4a
```

**下载时会显示：**
- 📊 所有可用格式列表（带序号）
- ⏱️ 实时下载进度和速度
- 📦 下载完成后显示文件大小
- ✅ 下载成功/失败状态

## 支持的网站类型

| 类型 | 支持功能 | 备注 |
|------|----------|------|
| **努努影院 (nnyy.in)** | analyze, extract, download | 专用 API 接口 |
| **MacCMS 站点** | analyze, fetch, download | 通用 MacCMS 结构 |
| **YouTube** | analyze, extract, download | 使用 yt-dlp |
| **西瓜视频 (ixigua.com)** | analyze, extract, download | 使用 yt-dlp |
| **今日头条 (toutiao.com)** | analyze, download | 需要转换为西瓜视频链接 |
| **爱奇艺 (iqiyi.com)** | analyze, extract, download | 使用 yt-dlp |
| **抖音 (douyin.com)** | analyze, extract, download | 使用 yt-dlp |
| **通用网站** | extract, fetch | 正则提取 m3u8 |

## 完整工作流程示例

### 示例 1: 分析并下载 nnyy 视频

```bash
# 步骤1: 分析网站
python3 scripts/media.py analyze "https://nnyy.in/dianying/20265556.html"

# 步骤2: 提取 m3u8
python3 scripts/media.py extract "https://nnyy.in/dianying/20265556.html"

# 步骤3: 下载视频
python3 scripts/media.py download "<提取到的m3u8_url>" -o "庇护之地.mp4"
```

### 示例 2: 分析并下载 YouTube 视频

```bash
# 步骤1: 分析视频
python3 scripts/media.py analyze "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

# 步骤2: 查看可用格式
python3 scripts/media.py extract "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

# 步骤3: 下载（自动选择最佳质量）
python3 scripts/media.py download "https://www.youtube.com/watch?v=dQw4w9WgXcQ" \
  -o "video.mp4"

# 或下载特定格式
python3 scripts/media.py download "https://www.youtube.com/watch?v=dQw4w9WgXcQ" \
  -f 22 -o "video_720p.mp4"
```

### 示例 3: 处理 Cloudflare 保护的网站

```bash
# 获取带 CF 保护的页面
python3 scripts/media.py fetch "https://www.555kdy.cc/vod/detail/id/7.html" \
  --bypass --no-verify

# 提取 m3u8（需要页面中有直接链接）
python3 scripts/media.py extract "https://www.555kdy.cc/vod/detail/id/7.html" \
  --bypass
```

### 示例 4: 分析今日头条/西瓜视频

**注意**: 今日头条 (toutiao.com) 有反爬虫保护，建议使用西瓜视频 (ixigua.com) 链接

```bash
# 方法 1: 直接分析今日头条链接（部分功能受限）
python3 scripts/media.py analyze "https://www.toutiao.com/video/7488585737861198371/"

# 方法 2: 转换为西瓜视频链接（推荐）
# 今日头条视频 ID 和西瓜视频 ID 通常是相同的
# 如果头条链接失效，尝试在西瓜视频中搜索相同视频

# 分析西瓜视频（可以获取完整格式信息）
python3 scripts/media.py analyze "https://www.ixigua.com/7488585737861198371"

# 提取格式
python3 scripts/media.py extract "https://www.ixigua.com/7488585737861198371"

# 下载视频
python3 scripts/media.py download "https://www.ixigua.com/7488585737861198371" \
  -o toutiao_video.mp4
```

### 示例 5: 分析爱奇艺视频

```bash
# 分析爱奇艺视频
python3 scripts/media.py analyze "https://www.iqiyi.com/v_19rul4l3d4.html"

# 提取可用格式
python3 scripts/media.py extract "https://www.iqiyi.com/v_19rul4l3d4.html"

# 下载视频
python3 scripts/media.py download "https://www.iqiyi.com/v_19rul4l3d4.html" \
  -o iqiyi_video.mp4

# 下载特定清晰度（如 720p）
python3 scripts/media.py download "https://www.iqiyi.com/v_19rul4l3d4.html" \
  -f "best[height<=720]" -o iqiyi_720p.mp4
```

### 示例 6: 分析抖音视频

```bash
# 分析抖音视频
python3 scripts/media.py analyze "https://www.douyin.com/video/1234567890"

# 提取可用格式
python3 scripts/media.py extract "https://www.douyin.com/video/1234567890"

# 下载视频（自动获取无水印版本）
python3 scripts/media.py download "https://www.douyin.com/video/1234567890" \
  -o douyin_video.mp4

# 也可以使用分享链接
python3 scripts/media.py analyze "https://v.douyin.com/xxxxx"
```

## YouTube 常用格式 ID 参考

| 格式 ID | 质量 | 类型 |
|---------|------|------|
| 18 | 360p | 视频+音频 |
| 22 | 720p | 视频+音频 |
| 37 | 1080p | 视频+音频 |
| 137 | 1080p | 仅视频 (需配合音频) |
| 140 | - | 仅音频 (128k) |
| 251 | - | 仅音频 (160k, opus) |
| bestvideo+bestaudio | 最佳 | 自动组合 |
| bestaudio | 最佳音频 | 仅音频 |

## 故障排除

### SSL 错误
添加 `--no-verify` 参数禁用 SSL 验证

### Cloudflare 绕过失败
确保已安装 cloudscraper：`pip3 install cloudscraper`

### YouTube 下载失败
确保已安装 yt-dlp：`pip3 install yt-dlp`

## 在 OpenClaw 中使用

```bash
# 分析
openclaw skill media-hunter analyze "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

# 提取格式
openclaw skill media-hunter extract "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

# 下载
openclaw skill media-hunter download "https://www.youtube.com/watch?v=dQw4w9WgXcQ" \
  -o video.mp4
```

## 更新日志

### v1.0.0
- ✅ 整合 m3u8-extractor、video-site-analyzer、cloudflare-bypass、video-downloader
- ✅ 支持 YouTube 视频分析和下载
- ✅ 统一的命令行接口
- ✅ 支持多种视频平台
