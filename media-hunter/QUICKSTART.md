# Media Hunter - 快速使用指南

## 🎬 交互式菜单（最简单）

直接在终端输入：

```bash
video
```

或更短的：

```bash
v
```

然后会显示交互式菜单：
```
======================================================================
🎬 Media Hunter - 全能视频媒体工具
======================================================================

📋 主菜单:
----------------------------------------------------------------------
  1️⃣  分析视频 - 识别网站类型和视频信息
  2️⃣  提取链接 - 获取视频下载地址
  3️⃣  下载视频 - 下载视频到本地
  4️⃣  获取网页 - 绕过防护获取页面内容
  5️⃣  批量下载 - 下载多个视频
  0️⃣  退出
----------------------------------------------------------------------

请选择功能 (0-5):
```

按数字选择即可！

## ⚡ 快速模式（一键下载）

### 直接输入链接

```bash
# 下载 YouTube
videodl "https://www.youtube.com/watch?v=xxx"

# 下载抖音
videodl "https://www.douyin.com/video/xxx"

# 下载爱奇艺
videodl "https://www.iqiyi.com/v_xxx.html"
```

### 快捷命令

```bash
# 分析视频
video a "https://www.youtube.com/watch?v=xxx"
video 分析 "https://www.youtube.com/watch?v=xxx"

# 提取链接
video e "https://nnyy.in/dianying/12345.html"
video 提取 "https://nnyy.in/dianying/12345.html"

# 下载视频
video d "https://www.douyin.com/video/xxx" video.mp4
video 下载 "https://www.douyin.com/video/xxx" video.mp4

# 快速下载模式
video q
video 快速
```

## 📱 使用示例

### 场景 1：看到想下载的 YouTube 视频

```bash
# 方式 1: 交互式
$ video
> 选择 3 (下载视频)
> 输入链接: https://www.youtube.com/watch?v=dQw4w9WgXcQ
> 输入文件名: rickroll.mp4

# 方式 2: 直接下载
$ videodl "https://www.youtube.com/watch?v=dQw4w9WgXcQ" rickroll.mp4

# 方式 3: 快捷命令
$ video d "https://www.youtube.com/watch?v=dQw4w9WgXcQ" rickroll.mp4
```

### 场景 2：下载多个视频

```bash
$ video
> 选择 5 (批量下载)
> 输入链接，每行一个:
https://www.douyin.com/video/123
https://www.douyin.com/video/456
https://www.douyin.com/video/789

> (空行结束)
> 开始批量下载...
```

### 场景 3：分析视频信息

```bash
$ video
> 选择 1 (分析视频)
> 输入链接: https://www.iqiyi.com/v_19rul4l3d4.html

显示:
📊 网站分析结果
🌐 URL: https://www.iqiyi.com/v_19rul4l3d4.html
🎬 类型: 爱奇艺 (iQIYI)
🎥 视频标题: xxx
⏱️  时长: 45:30
...
```

## 🎯 命令对比

| 你的操作 | 传统方式 | 现在的方式 |
|---------|---------|-----------|
| 打开工具 | `python3 .../media.py` | `video` 或 `v` |
| 分析视频 | 输入 `analyze <URL>` | 按 `1` 粘贴链接 |
| 下载视频 | 输入 `download <URL> -o xxx` | 按 `3` 粘贴链接 |
| 快速下载 | 长命令 | `videodl <链接>` |

## 💡 提示

1. **最常用**: 直接输入 `video` 进入菜单
2. **最快**: `videodl <链接>` 一键下载
3. **最简**: `v` 等同于 `video`
4. 支持所有平台：YouTube、抖音、爱奇艺、西瓜视频、nnyy等

## 🔧 加载配置

如果是新终端，先执行：
```bash
source ~/.bashrc
```

之后就可以直接使用 `video` 命令了！
