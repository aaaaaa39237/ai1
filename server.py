"""Local chat app API for BENAI1, backed by an Ollama model."""
import json
import os
import time
from collections import defaultdict, deque
from typing import Literal

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

MODEL_URL = os.getenv("MODEL_URL", "http://localhost:11434/v1").rstrip("/")
MODEL_NAME = os.getenv("MODEL_NAME", "llama3.2:1b")
MODEL_KEY = os.getenv("MODEL_KEY", "")
AI_NAME = os.getenv("AI_NAME", "BENAI1")
SYSTEM_PROMPT = os.getenv(
    "SYSTEM_PROMPT",
    f"You are {AI_NAME}, a friendly assistant. Keep answers short and clear.",
)
RATE_LIMIT = max(1, int(os.getenv("RATE_LIMIT", "20")))
MAX_TURNS = 20

app = FastAPI(title=AI_NAME)
hits: dict[str, deque[float]] = defaultdict(deque)


class Msg(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=4000)


class ChatIn(BaseModel):
    messages: list[Msg] = Field(max_length=MAX_TURNS * 2)


def check_rate(ip: str) -> None:
    now = time.time()
    queue = hits[ip]
    while queue and now - queue[0] > 60:
        queue.popleft()
    if len(queue) >= RATE_LIMIT:
        raise HTTPException(429, "Too many messages. Wait a minute and try again.")
    queue.append(now)


@app.get("/api/config")
def config():
    return {"name": AI_NAME}


@app.post("/api/chat")
async def chat(body: ChatIn, request: Request):
    check_rate(request.client.host if request.client else "unknown")
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(message.model_dump() for message in body.messages[-MAX_TURNS:])
    payload = {"model": MODEL_NAME, "messages": messages, "stream": True}
    headers = {"Authorization": f"Bearer {MODEL_KEY}"} if MODEL_KEY else {}

    async def stream():
        try:
            async with httpx.AsyncClient(timeout=120) as client:
                async with client.stream(
                    "POST",
                    f"{MODEL_URL}/chat/completions",
                    json=payload,
                    headers=headers,
                ) as response:
                    if response.status_code != 200:
                        yield "The model server returned an error. Check that Ollama is running and the model is downloaded."
                        return
                    async for line in response.aiter_lines():
                        if not line.startswith("data: "):
                            continue
                        data = line[6:]
                        if data == "[DONE]":
                            break
                        try:
                            delta = json.loads(data)["choices"][0]["delta"].get("content")
                        except (ValueError, KeyError, IndexError, TypeError):
                            continue
                        if delta:
                            yield delta
        except httpx.HTTPError:
            yield "Can't reach Ollama. Make sure Ollama is running and the model is downloaded."

    return StreamingResponse(stream(), media_type="text/plain; charset=utf-8")


app.mount("/", StaticFiles(directory="static", html=True), name="static")
