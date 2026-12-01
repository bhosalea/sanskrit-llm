import threading
import time
from pathlib import Path

import anthropic
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

import tutor

load_dotenv()
client = anthropic.Anthropic()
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


@app.post("/chat")
def chat(req: Chat):
    q = req.message.strip()[:2000]
    if not q:
        return {"reply": "", "tools_offered": [], "tool_calls": [], "seconds": 0}
    with _lock:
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
