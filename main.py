#!/usr/bin/env python3
"""
YouTube 频道视频和字幕抓取主脚本
专门用于抓取 @TheDrewBarrymoreShow 频道的视频清单和字幕
"""

import os
import sys
import argparse
import json
from datetime import datetime
from typing import List, Dict

from youtube_channel_scraper import YouTubeChannelScraper
from youtube_caption_downloader import YouTubeCaptionDownloader

class YouTubeChannelCrawler:
    """YouTube 频道爬虫主类"""
    
    def __init__(self, api_key):
        """
        初始化爬虫
        
        Args:
            api_key (str): API 密钥
        """
        self.api_key = api_key
        self.scraper = YouTubeChannelScraper(api_key)
        self.downloader = YouTubeCaptionDownloader(api_key)
        
        # 创建输出目录
        self.output_dir = "output"
        self.captions_dir = os.path.join(self.output_dir, "captions")
        self.data_dir = os.path.join(self.output_dir, "data")
        
        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(self.captions_dir, exist_ok=True)
        os.makedirs(self.data_dir, exist_ok=True)
    
    def crawl_channel(self, channel_handle: str, max_videos: int = 50, download_captions: bool = True) -> Dict:
        """
        爬取频道数据
        
        Args:
            channel_handle (str): 频道句柄
            max_videos (int): 最大视频数量
            download_captions (bool): 是否下载字幕
            
        Returns:
            Dict: 爬取结果
        """
        print(f"开始爬取频道: {channel_handle}")
        print(f"最大视频数量: {max_videos}")
        print(f"下载字幕: {'是' if download_captions else '否'}")
        print("-" * 50)
        
        # 获取频道信息
        print("1. 获取频道信息...")
        channel_info = self.scraper.get_channel_info(channel_handle)
        if not channel_info:
            print("❌ 无法获取频道信息")
            return {}
        
        print(f"✅ 频道标题: {channel_info['title']}")
        print(f"✅ 订阅者数量: {channel_info['subscriber_count']}")
        print(f"✅ 视频数量: {channel_info['video_count']}")
        
        # 获取视频清单
        print("\n2. 获取视频清单...")
        videos = self.scraper.get_channel_videos(channel_handle, max_videos)
        if not videos:
            print("❌ 无法获取视频清单")
            return {}
        
        print(f"✅ 成功获取 {len(videos)} 个视频")
        
        # 保存视频数据
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        csv_file = os.path.join(self.data_dir, f"videos_{timestamp}.csv")
        json_file = os.path.join(self.data_dir, f"videos_{timestamp}.json")
        
        self.scraper.save_videos_to_csv(videos, csv_file)
        self.scraper.save_videos_to_json(videos, json_file)
        
        # 下载字幕
        caption_results = {}
        if download_captions:
            print("\n3. 下载视频字幕...")
            caption_results = self.downloader.batch_download_captions(videos, self.captions_dir)
            
            total_captions = sum(len(files) for files in caption_results.values())
            print(f"✅ 总共下载了 {total_captions} 个字幕文件")
        
        # 生成报告
        report = self._generate_report(channel_info, videos, caption_results)
        report_file = os.path.join(self.output_dir, f"crawl_report_{timestamp}.json")
        
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        print(f"\n✅ 爬取完成！报告已保存到: {report_file}")
        return report
    
    def _generate_report(self, channel_info: Dict, videos: List[Dict], caption_results: Dict) -> Dict:
        """生成爬取报告"""
        total_views = sum(int(video.get('view_count', 0)) for video in videos)
        total_likes = sum(int(video.get('like_count', 0)) for video in videos)
        total_captions = sum(len(files) for files in caption_results.values())
        
        return {
            'crawl_time': datetime.now().isoformat(),
            'channel_info': channel_info,
            'summary': {
                'total_videos': len(videos),
                'total_views': total_views,
                'total_likes': total_likes,
                'total_captions_downloaded': total_captions,
                'average_views': total_views // len(videos) if videos else 0,
                'average_likes': total_likes // len(videos) if videos else 0
            },
            'videos': videos,
            'caption_results': caption_results
        }
    
    def analyze_captions(self, video_id: str = None) -> Dict:
        """分析字幕内容"""
        print("开始分析字幕内容...")
        
        analysis_results = {}
        
        if video_id:
            caption_files = [f for f in os.listdir(self.captions_dir) 
                           if f.endswith('.srt') and video_id in f]
        else:
            caption_files = [f for f in os.listdir(self.captions_dir) if f.endswith('.srt')]
        
        for caption_file in caption_files:
            file_path = os.path.join(self.captions_dir, caption_file)
            
            subtitles = self.downloader.parse_srt_content(file_path)
            text = self.downloader.extract_text_from_srt(file_path)
            
            analysis_results[caption_file] = {
                'subtitle_count': len(subtitles),
                'text_length': len(text),
                'word_count': len(text.split()),
                'preview': text[:200] + "..." if len(text) > 200 else text
            }
        
        return analysis_results

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='YouTube 频道视频和字幕抓取工具')
    parser.add_argument('--channel', '-c', default='@TheDrewBarrymoreShow',
                       help='频道句柄 (默认: @TheDrewBarrymoreShow)')
    parser.add_argument('--max-videos', '-m', type=int, default=5,
                       help='最大视频数量 (默认: 5)')
    parser.add_argument('--no-captions', action='store_true',
                       help='不下载字幕')
    parser.add_argument('--analyze', '-a', type=str, metavar='VIDEO_ID',
                       help='分析指定视频的字幕内容')
    
    args = parser.parse_args()
    
    # 获取 API 密钥
    api_key = os.getenv('YOUTUBE_API_KEY')
    
    if not api_key:
        print("❌ 未找到 API 密钥")
        print("请设置环境变量: set YOUTUBE_API_KEY=your_api_key")
        sys.exit(1)
    
    print("🔑 使用环境变量中的 API 密钥")
    
    # 初始化爬虫
    try:
        crawler = YouTubeChannelCrawler(api_key)
    except Exception as e:
        print(f"❌ 初始化失败: {e}")
        print("请检查 API 密钥是否正确配置")
        sys.exit(1)
    
    # 分析字幕
    if args.analyze:
        results = crawler.analyze_captions(args.analyze)
        print("\n字幕分析结果:")
        for filename, data in results.items():
            print(f"\n文件: {filename}")
            print(f"  字幕条数: {data['subtitle_count']}")
            print(f"  文本长度: {data['text_length']} 字符")
            print(f"  单词数量: {data['word_count']}")
            print(f"  预览: {data['preview']}")
        return
    
    # 爬取频道
    try:
        report = crawler.crawl_channel(
            channel_handle=args.channel,
            max_videos=args.max_videos,
            download_captions=not args.no_captions
        )
        
        if report:
            print("\n📊 爬取统计:")
            summary = report['summary']
            print(f"  视频总数: {summary['total_videos']}")
            print(f"  总观看次数: {summary['total_views']:,}")
            print(f"  总点赞数: {summary['total_likes']:,}")
            print(f"  平均观看次数: {summary['average_views']:,}")
            print(f"  下载字幕数: {summary['total_captions_downloaded']}")
        
    except KeyboardInterrupt:
        print("\n⏹️  用户中断操作")
    except Exception as e:
        print(f"❌ 爬取过程中出错: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
