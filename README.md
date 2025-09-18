# YouTube 频道视频和字幕抓取工具

这是一个专门用于抓取 YouTube 频道视频清单和字幕的 Python 脚本，特别针对 @TheDrewBarrymoreShow 频道进行了优化。

## 功能特性

- 🎯 **频道视频抓取**: 获取指定频道的所有视频信息
- 📝 **字幕下载**: 自动下载视频的多种语言字幕
- 📊 **数据分析**: 提供详细的视频统计和字幕分析
- 💾 **多格式导出**: 支持 CSV、JSON 格式的数据导出
- 🔧 **灵活配置**: 支持自定义抓取参数和输出格式

## 安装要求

### 系统要求
- Python 3.7 或更高版本
- Windows 10/11 (已测试)
- 稳定的网络连接

### 安装方式

#### 方式一：直接安装 (推荐用于开发)
```bash
pip install -r requirements.txt
```

#### 方式二：Docker 容器 (推荐用于生产环境)
- Docker Desktop for Windows
- 稳定的网络连接

## 快速开始

### 1. 设置 Google API 凭据

#### 步骤 1: 创建 Google Cloud 项目
1. 访问 [Google Cloud Console](https://console.cloud.google.com/)
2. 创建新项目或选择现有项目
3. 启用 YouTube Data API v3

#### 步骤 2: 选择认证方式

##### 方式一: 使用 API 密钥 (推荐，更简单)
1. 转到 "凭据" 页面
2. 点击 "创建凭据" > "API 密钥"
3. 复制生成的 API 密钥

##### 方式二: 使用 OAuth2 (功能更完整)
1. 转到 "凭据" 页面
2. 点击 "创建凭据" > "OAuth 客户端 ID"
3. 选择 "桌面应用程序"
4. 下载凭据文件

#### 步骤 3: 配置 API 密钥
```bash
# 设置环境变量
set YOUTUBE_API_KEY=YOUR_API_KEY_HERE
```

### 2. 运行脚本

#### 方式一：直接运行 Python 脚本

##### 基本用法
```bash
# 设置环境变量 API 密钥
set YOUTUBE_API_KEY=YOUR_API_KEY
python main.py

# 指定频道和视频数量
python main.py --channel @TheDrewBarrymoreShow --max-videos 10

# 只抓取视频信息，不下载字幕
python main.py --no-captions
```

##### 高级用法
```bash
# 分析特定视频的字幕内容
python main.py --analyze VIDEO_ID

# 抓取其他频道
python main.py --channel @其他频道名 --max-videos 20

# 使用不同的 API 密钥
# 重新设置环境变量: set YOUTUBE_API_KEY=NEW_API_KEY
```

#### 方式二：使用 Docker 容器

##### 构建 Docker 镜像
```cmd
docker build -t youtube-crawler .
```

##### 运行 Docker 容器
```cmd
# 使用环境变量传递 API 密钥 (推荐)
docker run --rm -v "%cd%\output:/app/output" -e YOUTUBE_API_KEY=your_api_key youtube-crawler python main.py

# 使用环境变量传递 API 密钥
docker run --rm -v "%cd%\output:/app/output" -e YOUTUBE_API_KEY=YOUR_API_KEY youtube-crawler python main.py

# 使用环境变量传递 API 密钥
docker run --rm -v "%cd%\output:/app/output" -e YOUTUBE_API_KEY=your_api_key youtube-crawler python main.py

# 指定参数运行
docker run --rm -v "%cd%\output:/app/output" -e YOUTUBE_API_KEY=your_api_key youtube-crawler python main.py --channel @TheDrewBarrymoreShow --max-videos 10

# 交互式运行 (用于调试)
docker run --rm -it -v "%cd%\output:/app/output" -e YOUTUBE_API_KEY=your_api_key youtube-crawler bash
```

## 输出文件结构

```
output/
├── data/                    # 视频数据文件
│   ├── videos_20231201_143022.csv
│   └── videos_20231201_143022.json
├── captions/               # 字幕文件
│   ├── 视频标题_VIDEO_ID_zh_manual.srt
│   ├── 视频标题_VIDEO_ID_en_auto.srt
│   └── caption_info_VIDEO_ID.json
└── crawl_report_20231201_143022.json  # 爬取报告
```

## 文件说明

### 核心模块

- **`main.py`**: 主脚本，整合所有功能
- **`youtube_api_config.py`**: YouTube API 配置和认证
- **`youtube_channel_scraper.py`**: 频道视频信息抓取
- **`youtube_caption_downloader.py`**: 字幕下载和处理

### 配置文件

- **`credentials.json`**: Google OAuth2 凭据文件
- **`requirements.txt`**: Python 依赖包列表

## 使用示例

### 示例 1: 基本抓取
```python
from main import YouTubeChannelCrawler

# 初始化爬虫
crawler = YouTubeChannelCrawler()

# 抓取频道数据
report = crawler.crawl_channel(
    channel_handle="@TheDrewBarrymoreShow",
    max_videos=20,
    download_captions=True
)

print(f"抓取了 {report['summary']['total_videos']} 个视频")
print(f"下载了 {report['summary']['total_captions_downloaded']} 个字幕文件")
```

### 示例 2: 字幕分析
```python
# 分析字幕内容
analysis = crawler.analyze_captions()

for filename, data in analysis.items():
    print(f"文件: {filename}")
    print(f"字幕条数: {data['subtitle_count']}")
    print(f"文本长度: {data['text_length']} 字符")
```

## 命令行参数

| 参数 | 简写 | 说明 | 默认值 |
|------|------|------|--------|
| `--channel` | `-c` | 频道句柄 | `@TheDrewBarrymoreShow` |
| `--max-videos` | `-m` | 最大视频数量 | `5` |
| `--no-captions` | - | 不下载字幕 | `False` |
| `--analyze` | `-a` | 分析指定视频字幕 | - |

## 数据格式

### 视频信息 (CSV/JSON)
```json
{
  "video_id": "dQw4w9WgXcQ",
  "title": "视频标题",
  "description": "视频描述",
  "published_at": "2023-12-01T14:30:22Z",
  "channel_title": "The Drew Barrymore Show",
  "duration": "PT10M30S",
  "view_count": "1234567",
  "like_count": "12345",
  "comment_count": "1234",
  "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
  "thumbnail_url": "https://..."
}
```

### 字幕信息
```json
{
  "caption_id": "caption_id_123",
  "language": "zh",
  "name": "中文",
  "is_auto_generated": false,
  "is_cc": true
}
```

## 常见问题

### Q: 如何获取 YouTube API 密钥？
A: 按照上述"设置 Google API 凭据"步骤操作。推荐使用 API 密钥，更简单易用。如果需要完整功能，可以使用 OAuth2 客户端凭据。

### Q: 为什么有些视频没有字幕？
A: 不是所有视频都有字幕，特别是较老的视频。脚本会自动跳过没有字幕的视频。

### Q: 可以抓取其他频道吗？
A: 可以，使用 `--channel` 参数指定任何频道的句柄。

### Q: 如何提高抓取速度？
A: 减少 `--max-videos` 参数值（默认已设为5），或使用 `--no-captions` 跳过字幕下载。

### Q: 字幕文件是什么格式？
A: 默认下载 SRT 格式，这是最通用的字幕格式，可以用任何文本编辑器打开。

### Q: Docker 容器无法启动怎么办？
A: 请检查：
1. Docker Desktop 是否正确安装和运行
2. 环境变量 `YOUTUBE_API_KEY` 是否已设置
3. 网络连接是否正常
4. 运行 `docker build -t youtube-crawler .` 重新构建镜像

### Q: 如何在 Docker 容器中调试？
A: 使用交互式模式：
```cmd
docker run --rm -it -v "%cd%\output:/app/output" -e YOUTUBE_API_KEY=your_api_key youtube-crawler bash
```

### Q: Docker 容器中的文件如何访问？
A: 输出文件会自动挂载到主机的 `output/` 目录，可以直接访问。

### Q: 如何清理 Docker 资源？
A: 使用以下命令：
```cmd
# 删除镜像
docker rmi youtube-crawler

# 清理未使用的资源
docker system prune -a
```

## 注意事项

1. **API 配额限制**: YouTube API 有每日配额限制，大量抓取时请注意
2. **网络连接**: 确保网络连接稳定，避免抓取中断
3. **存储空间**: 字幕文件可能占用较多存储空间
4. **版权问题**: 请遵守 YouTube 服务条款和相关法律法规

## 技术支持

如果遇到问题，请检查：
1. Python 版本是否符合要求
2. 依赖包是否正确安装
3. 凭据文件是否正确配置
4. 网络连接是否正常

## 更新日志

- **v1.0.0**: 初始版本，支持基本的视频和字幕抓取功能
- 支持 @TheDrewBarrymoreShow 频道优化
- 提供完整的命令行界面
- 支持多种输出格式
- 支持 API 密钥和 OAuth2 两种认证方式
- 支持 Docker 容器化部署

## 许可证

本项目仅供学习和研究使用，请遵守相关法律法规和 YouTube 服务条款。
