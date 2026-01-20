"""
FastAPI Server for AI Agent
"""

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from agent import Agent


import glob

# Global agent instance
agent: Agent = None

# Base directory (where server.py is located)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def find_model():
    """Find GGUF model file in various locations"""
    # 1. Check environment variable
    env_path = os.environ.get("MODEL_PATH")
    if env_path and os.path.exists(env_path):
        return env_path
    
    # 2. Search in project directory and models folder
    search_paths = [
        os.path.join(BASE_DIR, "*.gguf"),
        os.path.join(BASE_DIR, "models", "*.gguf"),
    ]
    
    for pattern in search_paths:
        matches = glob.glob(pattern)
        if matches:
            return matches[0]
    
    return None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize agent on startup"""
    global agent
    
    model_path = find_model()
    
    if not model_path:
        print("=" * 60)
        print("HATA: Model dosyası bulunamadı!")
        print("")
        print("Çözüm seçenekleri:")
        print("1. GGUF dosyasını proje dizinine koyun")
        print("2. 'models' klasörü oluşturup içine koyun")
        print("3. MODEL_PATH ortam değişkenini ayarlayın:")
        print('   set MODEL_PATH="C:\\path\\to\\model.gguf"')
        print("=" * 60)
        raise RuntimeError("Model dosyası bulunamadı!")
    
    print(f"Model bulundu: {model_path}")
    agent = Agent(model_path)
    yield
    # Cleanup
    agent = None


app = FastAPI(title="Damn ToolBox Agent", lifespan=lifespan)


# Pydantic models
class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    response: str
    tool_calls: list


class StatusResponse(BaseModel):
    status: str
    model_loaded: bool


# API Routes
@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Send a message to the agent"""
    if not agent:
        raise HTTPException(status_code=503, detail="Agent henüz yüklenmedi")
    
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Mesaj boş olamaz")
    
    result = agent.chat(request.message)
    return ChatResponse(**result)


@app.get("/api/status", response_model=StatusResponse)
async def status():
    """Get agent status"""
    return StatusResponse(
        status="ready" if agent else "loading",
        model_loaded=agent is not None
    )


@app.post("/api/clear")
async def clear():
    """Clear conversation history"""
    if agent:
        agent.clear_history()
    return {"message": "Konuşma geçmişi temizlendi"}


# Serve static files
@app.get("/")
async def root():
    return FileResponse(os.path.join(os.path.dirname(__file__), "index.html"))


@app.get("/{filename}")
async def static_file(filename: str):
    file_path = os.path.join(os.path.dirname(__file__), filename)
    if os.path.exists(file_path) and filename in ["style.css", "app.js"]:
        return FileResponse(file_path)
    raise HTTPException(status_code=404, detail="Dosya bulunamadı")


if __name__ == "__main__":
    import uvicorn
    print("\n🚀 Damn ToolBox Agent başlatılıyor...")
    print("📍 http://localhost:8000\n")
    uvicorn.run(app, host="127.0.0.1", port=8000)
