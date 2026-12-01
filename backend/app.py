import os, json, pathlib
from typing import Literal
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="AIY Hacfard V5", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:8080","http://127.0.0.1:8080"], allow_methods=["*"], allow_headers=["*"])

ROOT = pathlib.Path(os.getenv("WORKSPACE", "/workspace")).resolve()
ROOT.mkdir(parents=True, exist_ok=True)
BASE_URL = os.getenv("AI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
API_KEY = os.getenv("AI_API_KEY", "")
MODEL = os.getenv("AI_MODEL", "gpt-4o-mini")
MAX_HISTORY = int(os.getenv("MAX_HISTORY", "24"))

MODE_POLICY = {
 "fast": "Answer concisely and directly. Avoid unnecessary deliberation.",
 "thinking": "Analyze the task carefully internally. Give a clear, concise answer and do not reveal private chain-of-thought.",
 "coding": "Act as a senior software engineer. Inspect supplied context, give runnable code, explain key changes, and avoid claiming tests ran unless they did.",
 "agent": "Act as a careful task agent. Plan briefly, use only available tools, ask for approval before destructive or external actions, and report completed versus uncompleted steps honestly."
}

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=100000)
    history: list[dict] = Field(default_factory=list)
    mode: Literal["fast","thinking","coding","agent"] = "fast"
    model: str | None = None

class FileRequest(BaseModel):
    path: str
    content: str = ""

def safe_path(rel: str) -> pathlib.Path:
    p = (ROOT / rel).resolve()
    if p != ROOT and ROOT not in p.parents:
        raise HTTPException(status_code=400, detail="Path is outside workspace")
    return p

@app.get("/api/health")
def health():
    return {"ok": True, "version": app.version, "provider_configured": bool(API_KEY), "model": MODEL if API_KEY else None, "workspace": str(ROOT)}

@app.get("/api/files")
def list_files():
    out=[]
    for p in ROOT.rglob("*"):
        if p.is_file():
            try: out.append({"path": str(p.relative_to(ROOT)), "size": p.stat().st_size})
            except OSError: pass
    return {"files": sorted(out, key=lambda x:x["path"])}

@app.get("/api/files/read")
def read_file(path: str):
    p=safe_path(path)
    if not p.is_file(): raise HTTPException(404, "File not found")
    if p.stat().st_size > 2_000_000: raise HTTPException(413, "File exceeds 2 MB limit")
    try: return {"path":path, "content":p.read_text(encoding="utf-8")}
    except UnicodeDecodeError: raise HTTPException(415, "File is not UTF-8 text")

@app.put("/api/files")
def write_file(req: FileRequest):
    p=safe_path(req.path)
    if len(req.content.encode("utf-8")) > 2_000_000: raise HTTPException(413, "File exceeds 2 MB limit")
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(req.content, encoding="utf-8")
    return {"ok":True, "path":req.path}

@app.delete("/api/files")
def delete_file(path: str):
    p=safe_path(path)
    if not p.is_file(): raise HTTPException(404,"File not found")
    p.unlink()
    return {"ok":True}

def messages(req: ChatRequest):
    history=req.history[-MAX_HISTORY:]
    clean=[]
    for item in history:
        if item.get("role") in ("user","assistant") and isinstance(item.get("content"),str):
            clean.append({"role":item["role"],"content":item["content"][:100000]})
    system = "You are Hacfard AI, a helpful, capable assistant. Be accurate, admit uncertainty, and never invent tool execution or web access.\nMode: "+MODE_POLICY[req.mode]
    return [{"role":"system","content":system},*clean,{"role":"user","content":req.message}]

@app.post("/api/chat")
async def chat(req: ChatRequest):
    if not API_KEY: raise HTTPException(503, "AI provider not configured. Set AI_API_KEY and AI_BASE_URL in .env.")
    payload={"model":req.model or MODEL, "messages":messages(req), "stream":False}
    async with httpx.AsyncClient(timeout=120) as client:
        try:
            r=await client.post(BASE_URL+"/chat/completions",headers={"Authorization":"Bearer "+API_KEY},json=payload)
            r.raise_for_status()
            data=r.json()
            return {"reply":data["choices"][0]["message"]["content"],"model":data.get("model",payload["model"])}
        except httpx.HTTPStatusError as e:
            detail=e.response.text[:1000] if e.response else str(e)
            raise HTTPException(502, "Upstream AI provider error: "+detail)
        except (httpx.RequestError,ValueError,KeyError) as e:
            raise HTTPException(502, "AI provider connection/response error: "+str(e))

@app.post("/api/chat/stream")
async def chat_stream(req: ChatRequest):
    if not API_KEY: raise HTTPException(503, "AI provider not configured. Set AI_API_KEY and AI_BASE_URL in .env.")
    payload={"model":req.model or MODEL, "messages":messages(req), "stream":True}
    async def events():
        async with httpx.AsyncClient(timeout=120) as client:
            try:
                async with client.stream("POST",BASE_URL+"/chat/completions",headers={"Authorization":"Bearer "+API_KEY},json=payload) as r:
                    if r.status_code >=400:
                        yield "event: error\ndata: "+json.dumps({"error":(await r.aread()).decode()[:1000]})+"\n\n"; return
                    async for line in r.aiter_lines():
                        if line.startswith("data: "):
                            raw=line[6:]
                            if raw=="[DONE]": yield "event: done\ndata: {}\n\n"; break
                            try:
                                chunk=json.loads(raw)
                                delta=chunk.get("choices",[{}])[0].get("delta",{}).get("content","")
                                if delta: yield "event: token\ndata: "+json.dumps({"text":delta})+"\n\n"
                            except json.JSONDecodeError: continue
            except httpx.RequestError as e:
                yield "event: error\ndata: "+json.dumps({"error":str(e)})+"\n\n"
    return StreamingResponse(events(),media_type="text/event-stream",headers={"Cache-Control":"no-cache","X-Accel-Buffering":"no"})
