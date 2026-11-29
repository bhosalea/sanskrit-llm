import json, re, sys, time, unicodedata
from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()
path = sys.argv[1] if len(sys.argv) > 1 else "eval/test_cases.json"
cases = json.load(open(path, encoding="utf-8-sig"))

def norm(s):
    s = unicodedata.normalize("NFC", s).lower()
    return re.sub(r"[\s+*_`,.:;()\-=→]", "", s)

def extract(text):
    m = re.findall(r"Answer:\s*(.+)", text)
    return m[-1].strip() if m else ""

SYSTEM = ("You are a Sanskrit tutor. Be precise. If unsure, say so. "
          "Your final line must be exactly 'Answer: <answer>' containing only the answer, in IAST.")

results, passed = [], 0
for c in cases:
    r = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=600,
        system=SYSTEM,
        messages=[{"role": "user", "content": c["question"]}],
    )
    answer = r.content[0].text
    ok = norm(extract(answer)) == norm(c["expected"]) or (c.get("match") == "contains" and norm(c["expected"]) in norm(extract(answer)))
    passed += ok
    results.append({"question": c["question"], "expected": c["expected"], "answer": answer, "auto_pass": ok})
    print(("PASS" if ok else "FAIL"), "-", c["question"])

out = f"eval/results_{int(time.time())}.json"
json.dump(results, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(f"\n{passed}/{len(cases)} passed. Saved to {out}")

