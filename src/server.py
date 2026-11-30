from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
import anthropic
from tutor import ask, TOOL_RULES

load_dotenv()
client = anthropic.Anthropic()
app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

SYSTEM = ("You are a Sanskrit tutor for students. Be accurate and say so when unsure. "
          "Show Sanskrit in both Devanagari and IAST.")
pass

class Chat(BaseModel):
    message: str
    use_tools: bool = True

@app.post("/chat")
def chat(req: Chat):
    return {"reply": ask(client, req.message, SYSTEM, use_tools=req.use_tools, max_tokens=1000)}

@app.get("/health")
def health():
    return {"ok": True}
