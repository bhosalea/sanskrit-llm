import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8-sig"))
s = d["sutras"]
print("Total sutras:", len(s))
for k in ["11001", "61088", "61077"]:
    print("\n=== ", k, " ===")
    print(json.dumps(s.get(k), ensure_ascii=False, indent=2))
