"""
YouTube API 配置和认证模块
用于管理 YouTube Data API v3 的 API 密钥认证
"""

import os
from googleapiclient.discovery import build

# YouTube API 配置
API_SERVICE_NAME = 'youtube'
API_VERSION = 'v3'

class YouTubeAPIClient:
    """YouTube API 客户端类"""
    
    def __init__(self, api_key):
        """
        初始化 YouTube API 客户端
        
        Args:
            api_key (str): API 密钥
        """
        self.api_key = api_key
        self.service = None
        self._authenticate()
    
    def _authenticate(self):
        """使用 API 密钥进行认证"""
        try:
            # 构建 YouTube API 服务
            self.service = build(API_SERVICE_NAME, API_VERSION, developerKey=self.api_key)
            print("YouTube API 密钥认证成功！")
        except Exception as e:
            raise Exception(f"API 密钥认证失败: {e}")
    
    def get_service(self):
        """获取 YouTube API 服务对象"""
        return self.service

