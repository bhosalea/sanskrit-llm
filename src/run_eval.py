import json, time, unicodedata, re
from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()
cases = json.load(open("eval/test_cases.json", encoding="utf-8-sig"))

def norm(s):
    s = unicodedata.normalize("NFC", s).lower()
    return re.sub(r"[\s+*_`,.:;()\-=→]", "", s)
#    return unicodedata.normalize("NFC", s).lower()

results, passed = [], 0
for c in cases:
    r = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=400,
        system="You are a Sanskrit tutor. Be precise. If unsure, say so.",
        messages=[{"role": "user", "content": c["question"]}],
    )
    answer = r.content[0].text
    ok = norm(c["expected"]) in norm(answer)
    passed += ok
    results.append({"question": c["question"], "expected": c["expected"], "answer": answer, "auto_pass": ok})
    print(("PASS" if ok else "FAIL"), "-", c["question"])

out = f"eval/results_{int(time.time())}.json"
json.dump(results, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(f"\n{passed}/{len(cases)} passed (auto-check). Saved to {out}")

