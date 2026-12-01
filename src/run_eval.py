import json, re, sys, time, unicodedata
from dotenv import load_dotenv
import anthropic
from tutor import ask

load_dotenv()
client = anthropic.Anthropic()
args = [a for a in sys.argv[1:] if not a.startswith("--")]
use_tools = "--tools" in sys.argv
repeat = 1
for a in sys.argv[1:]:
    if a.startswith("--repeat="):
        repeat = int(a.split("=")[1])
path = args[0] if args else "eval/test_cases.json"
cases = json.load(open(path, encoding="utf-8-sig"))

def norm(s):
    s = unicodedata.normalize("NFC", s).lower()
    return re.sub(r"[\s+*_`,.:;()\-=\u2192\u221a]", "", s)

def extract(text):
    m = re.findall(r"Answer:\s*(.+)", text)
    return m[-1].strip() if m else ""

SYSTEM = ("You are a Sanskrit tutor. Be precise. If unsure, say so. "
          "Your final line must be exactly 'Answer: <answer>' containing only the answer, in IAST.")

results, total_pass, total_runs = [], 0, 0
for c in cases:
    runs = []
    for _ in range(repeat):
        answer = ask(client, c["question"], SYSTEM, use_tools=use_tools)
        got = norm(extract(answer))
        exps = [norm(x) for x in (c["expected"] if isinstance(c["expected"], list) else [c["expected"]])]
        ok = any(got == e or (c.get("match") == "contains" and e in got) for e in exps)
        runs.append({"answer": answer, "pass": ok})
    k = sum(r["pass"] for r in runs)
    total_pass += k
    total_runs += repeat
    failing = [r for r in runs if not r["pass"]]
    shown = (failing[0] if failing else runs[-1])["answer"]
    results.append({"question": c["question"], "expected": c["expected"], "answer": shown,
                    "auto_pass": k == repeat, "pass_rate": f"{k}/{repeat}", "tools": use_tools, "runs": runs})
    status = "PASS" if k == repeat else ("FAIL" if k == 0 else "FLAKY")
    print(status, f"({k}/{repeat})", "-", c["question"])

out = f"eval/results_{int(time.time())}.json"
json.dump(results, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(f"\n{total_pass}/{total_runs} runs passed (tools={'on' if use_tools else 'off'}, repeat={repeat}). Saved to {out}")
