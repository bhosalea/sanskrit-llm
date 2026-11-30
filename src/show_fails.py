import json, glob
files = sorted(glob.glob("eval/results_*.json"))[-8:]
for f in files:
    rows = json.load(open(f, encoding="utf-8"))
    fails = [r for r in rows if not r["auto_pass"]]
    print(f"\n{f} | tools={rows[0]['tools']} | {len(rows)-len(fails)}/{len(rows)}")
    for r in fails:
        last = [l for l in r["answer"].splitlines() if l.strip()][-1]
        print("  FAIL:", r["question"])
        print("    expected:", r["expected"])
        print("    last line:", last)
