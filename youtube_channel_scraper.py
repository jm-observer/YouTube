"""
YouTube 频道视频清单抓取模块
用于获取指定频道的视频信息和字幕
"""

import os
import json
import csv
from datetime import datetime
from typing import List, Dict, Optional
from youtube_api_config import YouTubeAPIClient

class YouTubeChannelScraper:
    """YouTube 频道视频抓取器"""
    
    def __init__(self, api_key):
        """
        初始化抓取器
        
        Args:
            api_key (str): API 密钥
        """
        self.api_client = YouTubeAPIClient(api_key)
        self.service = self.api_client.get_service()
    
    def get_channel_info(self, channel_handle: str) -> Optional[Dict]:
        """
        根据频道句柄获取频道信息
        
        Args:
            channel_handle (str): 频道句柄，如 @TheDrewBarrymoreShow
            
        Returns:
            Dict: 频道信息字典
        """
        try:
            # 通过频道句柄搜索频道
            search_response = self.service.search().list(
                part='snippet',
                q=channel_handle,
                type='channel',
                maxResults=1
            ).execute()
            
            if not search_response['items']:
                print(f"未找到频道: {channel_handle}")
                return None
            
            channel_id = search_response['items'][0]['snippet']['channelId']
            
            # 获取详细频道信息
            channel_response = self.service.channels().list(
                part='snippet,statistics,contentDetails',
                id=channel_id
            ).execute()
            
            if not channel_response['items']:
                return None
            
            channel_info = channel_response['items'][0]
            return {
                'channel_id': channel_id,
                'title': channel_info.get('snippet', {}).get('title', ''),
                'description': channel_info.get('snippet', {}).get('description', ''),
                'subscriber_count': channel_info.get('statistics', {}).get('subscriberCount', '0'),
                'video_count': channel_info.get('statistics', {}).get('videoCount', '0'),
                'view_count': channel_info.get('statistics', {}).get('viewCount', '0'),
                'upload_playlist_id': channel_info.get('contentDetails', {}).get('relatedPlaylists', {}).get('uploads', '')
            }
            
        except Exception as e:
            print(f"获取频道信息时出错: {e}")
            return None
    
    def get_channel_videos(self, channel_handle: str, max_results: int = 50) -> List[Dict]:
        """
        获取频道视频清单
        
        Args:
            channel_handle (str): 频道句柄
            max_results (int): 最大结果数量
            
        Returns:
            List[Dict]: 视频信息列表
        """
        # 首先获取频道信息
        channel_info = self.get_channel_info(channel_handle)
        if not channel_info:
            return []
        
        print(f"正在获取频道 '{channel_info['title']}' 的视频清单...")
        
        try:
            # 获取上传播放列表中的视频
            playlist_response = self.service.playlistItems().list(
                part='snippet',
                playlistId=channel_info['upload_playlist_id'],
                maxResults=max_results
            ).execute()
            
            videos = []
            for item in playlist_response['items']:
                video_id = item['snippet']['resourceId']['videoId']
                video_info = self._get_video_details(video_id)
                if video_info:
                    videos.append(video_info)
            
            print(f"成功获取 {len(videos)} 个视频信息")
            return videos
            
        except Exception as e:
            print(f"获取视频清单时出错: {e}")
            return []
    
    def _get_video_details(self, video_id: str) -> Optional[Dict]:
        """
        获取视频详细信息
        
        Args:
            video_id (str): 视频ID
            
        Returns:
            Dict: 视频详细信息
        """
        try:
            response = self.service.videos().list(
                part='snippet,statistics,contentDetails',
                id=video_id
            ).execute()
            
            if not response['items']:
                return None
            
            video = response['items'][0]
            snippet = video['snippet']
            statistics = video['statistics']
            content_details = video['contentDetails']
            
            return {
                'video_id': video_id,
                'title': snippet.get('title', ''),
                'description': snippet.get('description', ''),
                'published_at': snippet.get('publishedAt', ''),
                'channel_title': snippet.get('channelTitle', ''),
                'duration': content_details.get('duration', ''),
                'view_count': statistics.get('viewCount', '0'),
                'like_count': statistics.get('likeCount', '0'),
                'comment_count': statistics.get('commentCount', '0'),
                'url': f"https://www.youtube.com/watch?v={video_id}",
                'thumbnail_url': snippet.get('thumbnails', {}).get('high', {}).get('url', '')
            }
            
        except Exception as e:
            print(f"获取视频 {video_id} 详情时出错: {e}")
            return None
    
    def get_video_captions(self, video_id: str) -> List[Dict]:
        """
        获取视频字幕信息
        
        Args:
            video_id (str): 视频ID
            
        Returns:
            List[Dict]: 字幕信息列表
        """
        try:
            response = self.service.captions().list(
                part='snippet',
                videoId=video_id
            ).execute()
            
            captions = []
            for caption in response['items']:
                captions.append({
                    'caption_id': caption['id'],
                    'language': caption['snippet']['language'],
                    'name': caption['snippet']['name'],
                    'track_kind': caption['snippet']['trackKind'],
                    'is_auto_generated': caption['snippet']['isAutoGenerated'],
                    'is_cc': caption['snippet']['isCC'],
                    'is_draft': caption['snippet']['isDraft'],
                    'is_easy_reader': caption['snippet']['isEasyReader'],
                    'is_large': caption['snippet']['isLarge']
                })
            
            return captions
            
        except Exception as e:
            print(f"获取视频 {video_id} 字幕信息时出错: {e}")
            return []
    
    def download_caption(self, caption_id: str, output_path: str, format: str = 'srt') -> bool:
        """
        下载字幕文件
        
        Args:
            caption_id (str): 字幕ID
            output_path (str): 输出文件路径
            format (str): 字幕格式 (srt, vtt, ttml)
            
        Returns:
            bool: 是否下载成功
        """
        try:
            response = self.service.captions().download(
                id=caption_id,
                tfmt=format
            ).execute()
            
            with open(output_path, 'wb') as f:
                f.write(response)
            
            print(f"字幕已下载到: {output_path}")
            return True
            
        except Exception as e:
            print(f"下载字幕时出错: {e}")
            return False
    
    def save_videos_to_csv(self, videos: List[Dict], filename: str = None) -> str:
        """
        将视频信息保存到CSV文件
        
        Args:
            videos (List[Dict]): 视频信息列表
            filename (str): 输出文件名
            
        Returns:
            str: 保存的文件路径
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"youtube_videos_{timestamp}.csv"
        
        if not videos:
            print("没有视频数据可保存")
            return ""
        
        # 获取所有字段名
        fieldnames = list(videos[0].keys())
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(videos)
        
        print(f"视频信息已保存到: {filename}")
        return filename
    
    def save_videos_to_json(self, videos: List[Dict], filename: str = None) -> str:
        """
        将视频信息保存到JSON文件
        
        Args:
            videos (List[Dict]): 视频信息列表
            filename (str): 输出文件名
            
        Returns:
            str: 保存的文件路径
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"youtube_videos_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(videos, f, indent=2, ensure_ascii=False)
        
        print(f"视频信息已保存到: {filename}")
        return filename

if __name__ == "__main__":
    # 测试代码
    scraper = YouTubeChannelScraper()
    
    # 获取频道信息
    channel_info = scraper.get_channel_info("@TheDrewBarrymoreShow")
    if channel_info:
        print(f"频道标题: {channel_info['title']}")
        print(f"订阅者数量: {channel_info['subscriber_count']}")
        print(f"视频数量: {channel_info['video_count']}")
    
    # 获取视频清单
    videos = scraper.get_channel_videos("@TheDrewBarrymoreShow", max_results=10)
    if videos:
        print(f"\n获取到 {len(videos)} 个视频:")
        for i, video in enumerate(videos[:5], 1):
            print(f"{i}. {video['title']} ({video['published_at'][:10]})")
        
        # 保存到文件
        scraper.save_videos_to_csv(videos)
        scraper.save_videos_to_json(videos)
