import datetime
import hmac
import os
import threading
import time
from pathlib import Path

import anthropic
from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

import tutor

load_dotenv()
client = anthropic.Anthropic()
ACCESS_CODE = os.getenv("TUTOR_ACCESS_CODE", "")
DAILY_LIMIT = int(os.getenv("TUTOR_DAILY_LIMIT", "200"))
_usage = {"day": None, "n": 0}
app = FastAPI(title="Sanskrit tutor test console")
app.add_middleware(CORSMiddleware, allow_origin_regex=r"http://(localhost|127\.0\.0\.1)(:\d+)?",
                   allow_methods=["*"], allow_headers=["*"])

SYSTEM = ("You are a Sanskrit tutor for students. Be accurate and say so when unsure. "
          "Show Sanskrit in both Devanagari and IAST.")
INDEX = Path(__file__).resolve().parent.parent / "web" / "index.html"

_lock = threading.Lock()
_calls = []

_target = "_run_tool_capture" if hasattr(tutor, "_run_tool_capture") else "_run_tool"
_orig = getattr(tutor, _target)


def _logged(name, args):
    out = _orig(name, args)
    _calls.append({"tool": name, "input": args, "output": out[:1500]})
    return out


setattr(tutor, _target, _logged)


class Chat(BaseModel):
    message: str
    use_tools: bool = True


@app.get("/", response_class=HTMLResponse)
def index():
    return INDEX.read_text(encoding="utf-8-sig")


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/config")
def config():
    return {"needs_code": bool(ACCESS_CODE)}


@app.post("/chat")
def chat(req: Chat, x_access_code: str = Header(default="")):
    if ACCESS_CODE and not hmac.compare_digest(x_access_code.encode(), ACCESS_CODE.encode()):
        raise HTTPException(status_code=401, detail="Access code required")
    q = req.message.strip()[:2000]
    if not q:
        return {"reply": "", "tools_offered": [], "tool_calls": [], "seconds": 0}
    with _lock:
        today = datetime.date.today()
        if _usage["day"] != today:
            _usage["day"], _usage["n"] = today, 0
        if _usage["n"] >= DAILY_LIMIT:
            raise HTTPException(status_code=429, detail="Daily limit reached")
        _usage["n"] += 1
        _calls.clear()
        offered = [t["name"] for t in tutor._gate(q)[0]] if req.use_tools else []
        t0 = time.time()
        try:
            reply = tutor.ask(client, q, SYSTEM, use_tools=req.use_tools, max_tokens=1500)
        except Exception as ex:
            reply = "Error: " + repr(ex)[:300]
        calls = list(_calls)
    return {"reply": reply, "tools_offered": offered, "tool_calls": calls,
            "seconds": round(time.time() - t0, 1)}
