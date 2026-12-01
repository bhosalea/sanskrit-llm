from indic_transliteration import sanscript
import sutra_lookup as sl

rows = sl._load()
print("sutras loaded:", len(rows))
miss, multi = [], 0
for r in rows:
    q = sanscript.transliterate(r["slp"], sanscript.SLP1, sanscript.IAST)
    ids = [x["id"] for x in sl.search(q, limit=20)]
    if r["id"] not in ids:
        miss.append((r["id"], q, ids[:3], r["key"], sl._letters(sl._to_iast(q))))
    elif len(ids) > 1:
        multi += 1
print("not found by own text:", len(miss), "| sharing wording with other sutras:", multi)
for m in miss[:10]:
    print("  ", m)

tests = [("vṛddhir eci", "6.1.88"), ("vṛddhirādaic", "1.1.1"), ("iko yaṇaci", "6.1.77"),
         ("ād guṇaḥ", "6.1.87"), ("eco'yavāyāvaḥ", "6.1.78"), ("stoḥ ścunā ścuḥ", "8.4.40"),
         ("akaḥ savarṇe dīrghaḥ", "6.1.101"), ("iko guṇavṛddhī", "1.1.3"), ("ato guṇe", "6.1.97"),
         ("ekaḥ pūrvaparayoḥ", "6.1.84"), ("tasya lopaḥ", "1.3.9"), ("halantyam", "1.3.3"),
         ("sasajuṣo ruḥ", "8.2.66"), ("jhalāṃ jaśo'nte", "8.2.39"), ("vā'vasāne", "8.4.56"),
         ("vā''mi", "1.4.5"), ("इको यणचि", "6.1.77"), ("iko yanaci", "6.1.77"),
         ("iko yaNaci", "6.1.77"), ("6.1.88", "6.1.88")]
ok = 0
for q, exp in tests:
    res = sl.search(q)
    hit = bool(res) and res[0]["id"] == exp
    ok += hit
    print("OK  " if hit else "DIFF", q, "->", [(x["id"], x["match"]) for x in res[:3]], "| expected", exp)
print(ok, "/", len(tests))

for q in ["rāmaḥ vanaṃ gacchati", "the quick brown fox", "namaste", "dharmakṣetre kurukṣetre samavetā yuyutsavaḥ"]:
    print("nonsense:", q, "->", sl.lookup_sutra(q))
print("devatādvandve ca ->", [(x["id"], x["match"]) for x in sl.search("devatādvandve ca")])
