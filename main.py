import hmac
import os
import threading
import time
from collections import defaultdict, deque

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

import agent

load_dotenv()
app = FastAPI(title="Arann Tech Agent")
origins = [item.strip() for item in os.getenv("ALLOWED_ORIGINS", "https://aranntech.com,https://www.aranntech.com").split(",") if item.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

_rate_lock = threading.Lock()
_rate_windows: dict[str, deque[float]] = defaultdict(deque)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    session_id: str | None = None
    timezone: str = "UTC"


def require_api_key(x_api_key: str | None = Header(default=None)) -> None:
    configured = os.getenv("SERVICE_API_KEY")
    if not configured:
        raise HTTPException(status_code=503, detail="Service authentication is not configured")
    if not x_api_key or not hmac.compare_digest(x_api_key, configured):
        raise HTTPException(status_code=401, detail="Invalid API key")


def enforce_rate_limit(request: Request) -> None:
    visitor = request.headers.get("X-Visitor-IP") or request.headers.get("X-Forwarded-For", "").split(",")[0].strip() or (request.client.host if request.client else "unknown")
    limit = max(1, int(os.getenv("RATE_LIMIT_PER_MIN", "20")))
    now = time.monotonic()
    with _rate_lock:
        window = _rate_windows[visitor]
        while window and now - window[0] >= 60:
            window.popleft()
        if len(window) >= limit:
            raise HTTPException(status_code=429, detail="Rate limit exceeded")
        window.append(now)


@app.exception_handler(Exception)
async def safe_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "kb_chunks": len(agent.knowledge_base._chunks)}


@app.post("/chat", dependencies=[Depends(require_api_key), Depends(enforce_rate_limit)])
def chat(body: ChatRequest) -> dict:
    return agent.chat(body.message, body.session_id, body.timezone)


@app.post("/knowledge/reload", dependencies=[Depends(require_api_key)])
def reload_knowledge() -> dict:
    return {"status": "reloaded", "kb_chunks": agent.reload_knowledge()}
