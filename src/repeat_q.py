import sys, re
from dotenv import load_dotenv
import anthropic
from tutor import ask, is_sutra_question

load_dotenv()
client = anthropic.Anthropic()
q, n = sys.argv[1], int(sys.argv[2])
print("sutra question?", is_sutra_question(q))
BASE = ("You are a Sanskrit tutor. Be precise. If unsure, say so. "
        "Your final line must be exactly 'Answer: <answer>' containing only the answer, in IAST.")

def last(a):
    m = re.findall(r"Answer:\s*(.+)", a)
    return m[-1].strip() if m else "(no Answer line)"

for tools in (False, True):
    outs = [last(ask(client, q, BASE, use_tools=tools)) for _ in range(n)]
    print("tools on: " if tools else "tools off:", outs)
