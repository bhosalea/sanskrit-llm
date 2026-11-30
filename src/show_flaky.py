import json, glob
f = sorted(glob.glob("eval/results_*.json"))[-1]
for r in json.load(open(f, encoding="utf-8")):
    k, n = r["pass_rate"].split("/")
    if k != n:
        print("\n" + r["question"], r["pass_rate"], "| expected:", r["expected"])
        for x in r["runs"]:
            lines = [l for l in x["answer"].splitlines() if l.strip()]
            print("  ", "PASS" if x["pass"] else "FAIL", "|", lines[-1] if lines else "(empty)")
