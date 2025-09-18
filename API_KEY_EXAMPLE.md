# API 密钥使用示例

本指南展示如何使用 API 密钥来运行 YouTube 频道抓取工具。

## 🔑 获取 API 密钥

### 步骤 1: 创建 Google Cloud 项目
1. 访问 [Google Cloud Console](https://console.cloud.google.com/)
2. 创建新项目或选择现有项目
3. 启用 YouTube Data API v3

### 步骤 2: 创建 API 密钥
1. 转到 "凭据" 页面
2. 点击 "创建凭据" > "API 密钥"
3. 复制生成的 API 密钥
4. (可选) 限制 API 密钥的使用范围以提高安全性

## 📝 配置 API 密钥

### 使用环境变量

```bash
# 设置环境变量
set YOUTUBE_API_KEY=YOUR_API_KEY_HERE
python main.py

# 使用 Docker
docker run --rm -v "%cd%\output:/app/output" -e YOUTUBE_API_KEY=YOUR_API_KEY_HERE youtube-crawler python main.py
```


## 🚀 使用示例

### 基本用法

```bash
# 使用环境变量 API 密钥抓取 @TheDrewBarrymoreShow 频道
set YOUTUBE_API_KEY=YOUR_API_KEY
python main.py

# 指定视频数量 (默认5个)
python main.py --max-videos 10

# 只抓取视频信息，不下载字幕
python main.py --no-captions
```

### Docker 用法

```bash
# 使用环境变量传递 API 密钥
docker run --rm -v "%cd%\output:/app/output" -e YOUTUBE_API_KEY=YOUR_API_KEY youtube-crawler python main.py --channel @TheDrewBarrymoreShow --max-videos 10
```

### 分析字幕

```bash
# 分析特定视频的字幕
python main.py --analyze VIDEO_ID
```

## 🔒 安全建议

### API 密钥限制
1. **IP 地址限制**: 限制 API 密钥只能从特定 IP 地址使用
2. **API 限制**: 限制 API 密钥只能访问 YouTube Data API v3
3. **配额限制**: 设置每日配额限制

### 环境变量安全
1. 不要在代码中硬编码 API 密钥
2. 使用环境变量传递敏感信息
3. 定期轮换 API 密钥

## 📊 API 配额说明

### 默认配额
- 每日配额: 10,000 单位
- 每次搜索请求: 100 单位
- 每次视频详情请求: 1 单位
- 每次字幕请求: 1 单位

### 配额计算示例
- 搜索频道: 100 单位
- 获取 5 个视频详情: 5 单位
- 获取 5 个视频的字幕: 5 单位
- 总计: 约 110 单位

### 配额管理
```bash
# 分批处理大量视频
python main.py --max-videos 20
python main.py --max-videos 20  # 再次运行
```

## 🐛 常见问题

### Q: API 密钥无效怎么办？
A: 检查：
1. API 密钥是否正确复制
2. YouTube Data API v3 是否已启用
3. API 密钥是否有访问权限

### Q: 配额超限怎么办？
A: 可以：
1. 等待配额重置 (每日 00:00 UTC)
2. 申请配额增加
3. 分批处理数据

### Q: 如何检查配额使用情况？
A: 在 Google Cloud Console 的 "配额" 页面查看使用情况。

## 📈 性能优化

### 批量处理
```bash
# 使用较小的批次避免配额限制
for i in {1..5}; do
    python main.py --max-videos 5
    sleep 60  # 等待 1 分钟
done
```

### 缓存策略
- 视频信息可以缓存，避免重复请求
- 字幕文件可以本地存储，避免重复下载

## 🔄 从 OAuth2 迁移到 API 密钥

如果您之前使用 OAuth2，可以轻松迁移到 API 密钥：

1. 创建 API 密钥
2. 设置环境变量
3. 删除或重命名 `credentials.json` 文件
4. 运行脚本，系统会自动使用 API 密钥

```bash
# 迁移步骤
mv credentials.json credentials.json.backup
set YOUTUBE_API_KEY=YOUR_API_KEY_HERE
python main.py  # 现在使用 API 密钥
```
