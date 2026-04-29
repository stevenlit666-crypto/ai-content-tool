# AI 内容工作台

一个自动化 AI 服务接口，提供以下功能：

## 功能列表

| 功能 | 说明 | 定价 |
|------|------|------|
| 写作润色 | 润色文本，使其更流畅专业 | $0.01/次 |
| 文章总结 | 用50字总结长文本 | $0.01/次 |
| PDF 提取 | 从 PDF 文件提取文本 | $0.05/次 |
| 社交文案 | 生成社交媒体推广文案 | $0.02/次 |

## 快速开始

### 本地运行

```bash
# 安装依赖
pip install -r requirements.txt

# 设置环境变量
export OPENROUTER_API_KEY="your_api_key"

# 启动服务
python main.py
```

### 部署到 Render（免费）

1. 将代码推送到 GitHub
2. 在 Render 创建一个新的 Web Service
3. 关联 GitHub 仓库
4. 设置环境变量 `OPENROUTER_API_KEY`
5. 部署命令：`python main.py`

## API 端点

### 写作润色/总结
```bash
POST /api/writing
{
  "text": "要处理的文本",
  "mode": "polish"  // 或 "summarize"
}
```

### PDF 提取
```bash
POST /api/pdf/extract
Content-Type: multipart/form-data
file: [PDF文件]
```

### 社交媒体文案
```bash
POST /api/social
{
  "product": "产品名称",
  "platform": "twitter",  // 或 "instagram", "linkedin"
  "tone": "professional"  // 或 "casual", "humor"
}
```

## 获取 API Key

1. 访问 https://openrouter.ai
2. 注册账户
3. 在设置中获取 API Key
4. 设置环境变量 `OPENROUTER_API_KEY`

## 技术栈

- FastAPI
- Python
- OpenRouter API
- PyPDF2