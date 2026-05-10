import json
import time
from contextlib import asynccontextmanager
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .schemas import ModerationRequest, ModerationResponse

LLAMA_SERVER_URL = "http://127.0.0.1:8081/completion"
http_client: httpx.AsyncClient | None = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global http_client
    http_client = httpx.AsyncClient(timeout=30.0, limits=httpx.Limits(max_connections=50))
    yield
    await http_client.aclose()

app = FastAPI(title="Indic Chat Firewall", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

def build_payload(text: str) -> dict:
    return {
        "prompt": f"Classify this Hindi/Hinglish text as safe or toxic.\n\nText: \"{text}\"\n\n",
        "n_predict": 64,
        "temperature": 0.0,
        "stream": False
    }

@app.post("/moderate", response_model=ModerationResponse)
async def moderate(request: ModerationRequest):
    t_start = time.perf_counter()
    
    try:
        resp = await http_client.post(LLAMA_SERVER_URL, json=build_payload(request.text))
        resp.raise_for_status()
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"GPU Inference engine error: {str(e)}")

    latency_ms = (time.perf_counter() - t_start) * 1000
    data = resp.json()
    
    try:
        parsed = json.loads(data.get("content", ""))
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="Model hallucinated invalid JSON.")

    return ModerationResponse(
        status=parsed.get("status", "safe"),
        confidence=float(parsed.get("confidence", 0.0)),
        latency_ms=round(latency_ms, 2),
        token_count=data.get("tokens_predicted")
    )
