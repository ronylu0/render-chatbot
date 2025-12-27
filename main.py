from fastapi import FastAPI
from pydantic import BaseModel
import os
import httpx

app = FastAPI()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

# Pick a free model. You can change this anytime.
# Example from OpenRouter free variant docs:
DEFAULT_MODEL = os.getenv("OPENROUTER_MODEL", "meta-llama/llama-3.2-3b-instruct:free")

class ChatIn(BaseModel):
    message: str

@app.get("/")
def home():
    return {"ok": True, "message": "FastAPI chatbot is running. POST /chat"}

@app.post("/chat")
async def chat(payload: ChatIn):
    if not OPENROUTER_API_KEY:
        return {"error": "Missing OPENROUTER_API_KEY env var"}

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        # Optional but recommended by OpenRouter:
        "HTTP-Referer": "http://localhost",
        "X-Title": "Render FastAPI Chatbot",
    }

    body = {
        "model": DEFAULT_MODEL,
        "messages": [
            {"role": "system", "content": "You are a helpful chatbot. Keep answers clear and short."},
            {"role": "user", "content": payload.message},
        ],
        "temperature": 0.7,
        "max_tokens": 300,
    }

    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json=body
        )
        data = r.json()

    reply = (
        data.get("choices", [{}])[0]
        .get("message", {})
        .get("content")
    )

    if not reply:
        return {"error": "No reply", "raw": data}

    return {"reply": reply, "model": DEFAULT_MODEL}

