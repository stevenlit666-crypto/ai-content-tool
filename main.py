"""
AI 内容工作台 - API 服务
功能：
- A: 写作润色 + 文章总结
- C: PDF 提取
- D: 社交媒体文案生成
"""

from fastapi import FastAPI, HTTPException, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests
import PyPDF2
import io
import os
import json

app = FastAPI(title="AI 内容工作台")

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# OpenRouter API 配置
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

# 免费模型列表
FREE_MODELS = [
    "minimax/minimax-text-01",
    "google/gemma-3-27b-it",
    "meta-llama/llama-3-8b-instruct"
]

def call_ai(prompt: str, model: str = "minimax/minimax-text-01") -> str:
    """调用 AI API"""
    if not OPENROUTER_API_KEY:
        # 如果没有 API Key，返回模拟响应
        return "⚠️ 请配置 OPENROUTER_API_KEY 环境变量以启用 AI 功能"
    
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 1000
    }
    
    try:
        response = requests.post(OPENROUTER_URL, headers=headers, json=data, timeout=30)
        result = response.json()
        return result["choices"][0]["message"]["content"]
    except Exception as e:
        return f"AI 调用失败: {str(e)}"


# ========== 功能 A: 写作相关 ==========

class WritingRequest(BaseModel):
    text: str
    mode: str  # "polish" (润色) / "summarize" (总结)


@app.post("/api/writing")
def writing_tool(request: WritingRequest):
    """写作润色 + 文章总结"""
    
    if request.mode == "polish":
        prompt = f"请润色以下文本，使其更流畅、专业：\n\n{request.text}"
    elif request.mode == "summarize":
        prompt = f"请用50字总结以下内容：\n\n{request.text}"
    else:
        raise HTTPException(status_code=400, detail="无效的模式")
    
    result = call_ai(prompt)
    return {"result": result, "mode": request.mode}


# ========== 功能 C: PDF 处理 ==========

@app.post("/api/pdf/extract")
async def extract_pdf(file: UploadFile = File(...)):
    """从 PDF 提取文本"""
    
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="仅支持 PDF 文件")
    
    try:
        contents = await file.read()
        pdf_file = io.BytesIO(contents)
        
        reader = PyPDF2.PdfReader(pdf_file)
        text = ""
        
        for page in reader.pages:
            text += page.extract_text() + "\n"
        
        # 限制输出长度
        if len(text) > 10000:
            text = text[:10000] + "\n... (内容已截断)"
        
        return {
            "text": text,
            "pages": len(reader.pages),
            "chars": len(text)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF 处理失败: {str(e)}")


# ========== 功能 D: 社交媒体文案 ==========

class SocialMediaRequest(BaseModel):
    product: str
    platform: str  # "twitter", "instagram", "linkedin"
    tone: str      # "professional", "casual", "humor"


@app.post("/api/social")
def social_media_tool(request: SocialMediaRequest):
    """生成社交媒体文案"""
    
    tone_instructions = {
        "professional": "专业、正式、有说服力",
        "casual": "轻松、亲切、口语化",
        "humor": "幽默、有趣、引人发笑"
    }
    
    platform_hints = {
        "twitter": "推文限制280字符",
        "instagram": "适合配图，视觉感强",
        "linkedin": "专业形象，商业价值"
    }
    
    prompt = f"""请为以下产品生成一条{request.platform}平台的推广文案：
    
产品：{request.product}
风格：{tone_instructions.get(request.tone, '专业')}
平台特点：{platform_hints.get(request.platform, '')}

要求：吸引人、有吸引力、能够引发互动"""
    
    result = call_ai(prompt)
    return {"content": result, "platform": request.platform}


# ========== 健康检查 ==========

@app.get("/health")
def health_check():
    return {"status": "ok", "features": ["writing", "pdf_extract", "social_media"]}


# ========== 定价信息 ==========

@app.get("/api/pricing")
def get_pricing():
    return {
        "writing": {"polish": "$0.01/次", "summarize": "$0.01/次"},
        "pdf": {"extract": "$0.05/次"},
        "social": {"generate": "$0.02/次"},
        "currency": "USD"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)