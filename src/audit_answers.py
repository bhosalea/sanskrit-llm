import json, glob, re
files = sorted(glob.glob("eval/results_*.json"))[-5:]
CHECKS = {
    "self-correction": r"\bwait\b|actually|let me be more precise|more precisely|let me reconsider|hmm",
    "internal wording": r"my guidelines|my instructions|system prompt",
}
SUTRA_NUM = re.compile(r"\b\d{1,2}\.\d\.\d{1,3}\b")
ASKS_SUTRA = re.compile(r"sutra|s\u016btra|ashtadhyayi|a\u1e63\u1e6d\u0101dhy\u0101y\u012b", re.I)
total = flagged = 0
for f in files:
    for r in json.load(open(f, encoding="utf-8")):
        runs = r.get("runs") or [{"answer": r["answer"]}]
        for i, run in enumerate(runs):
            total += 1
            text = run["answer"]
            hits = [k for k, pat in CHECKS.items() if re.search(pat, text, re.I)]
            if SUTRA_NUM.search(text) and not ASKS_SUTRA.search(r["question"]):
                hits.append("sutra number in a non-sutra question")
            if hits:
                flagged += 1
                print(f"{f[-18:]} | {r['question'][:55]} | run {i+1} | {hits}")
print(f"\n{flagged} of {total} answers flagged")
