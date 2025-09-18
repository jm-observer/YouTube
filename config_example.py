"""
配置示例文件
复制此文件为 config.py 并根据需要修改配置
"""

# YouTube API 配置
YOUTUBE_CONFIG = {
    'credentials_file': 'credentials.json',
    'token_file': 'token.json',
    'scopes': ['https://www.googleapis.com/auth/youtube.readonly']
}

# 默认抓取配置
CRAWL_CONFIG = {
    'default_channel': '@TheDrewBarrymoreShow',
    'max_videos': 50,
    'download_captions': True,
    'caption_formats': ['srt'],  # 支持: srt, vtt, ttml
    'preferred_languages': ['zh', 'en'],  # 优先下载的语言
}

# 输出配置
OUTPUT_CONFIG = {
    'output_dir': 'output',
    'captions_dir': 'output/captions',
    'data_dir': 'output/data',
    'save_csv': True,
    'save_json': True,
    'save_report': True
}

# 字幕处理配置
CAPTION_CONFIG = {
    'skip_auto_generated': False,  # 是否跳过自动生成的字幕
    'skip_draft': True,  # 是否跳过草稿字幕
    'extract_text': True,  # 是否提取纯文本
    'max_text_length': 10000  # 最大文本长度限制
}

# 日志配置
LOG_CONFIG = {
    'level': 'INFO',  # DEBUG, INFO, WARNING, ERROR
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'file': 'youtube_crawler.log'
}
