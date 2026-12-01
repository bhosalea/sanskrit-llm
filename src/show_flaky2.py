import json
for r in json.load(open("eval/results_1796112950.json", encoding="utf-8")):
    if r["pass_rate"].split("/")[0] != r["pass_rate"].split("/")[1]:
        print(r["question"], r["pass_rate"], "| expected:", r["expected"])
        for x in r["runs"]:
            lines = [l for l in x["answer"].splitlines() if l.strip()]
            print("   ", "PASS" if x["pass"] else "FAIL", "|", lines[-1] if lines else "(empty)")
