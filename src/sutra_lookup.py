import json, os, re, sys
from indic_transliteration import sanscript

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "raw", "ashtadhyayi", "ashtadhyayi-sutras.json")
STRIP = re.compile(r"[\s|।॥ऽ'’‘`\-.]")
_rows = None

def _norm(s):
    s = STRIP.sub("", s)
    if re.search(r"[\u0900-\u097F]", s):
        return s
    return sanscript.transliterate(s, sanscript.IAST, sanscript.DEVANAGARI)

def _load():
    global _rows
    if _rows is None:
        data = json.load(open(DATA, encoding="utf-8-sig"))["sutras"]
        _rows = []
        for v in data.values():
            text = v["Sutra_text"].replace("|", "").strip()
            _rows.append({"id": v["Sutra_id"], "text": text, "key": STRIP.sub("", text)})
    return _rows

def search(query, limit=5):
    rows = _load()
    q = query.strip()
    if re.fullmatch(r"\d+\.\d+\.\d+", q):
        return [{"id": r["id"], "text": r["text"]} for r in rows if r["id"] == q]
    nq = _norm(q)
    exact = [r for r in rows if r["key"] == nq]
    if exact:
        return [{"id": r["id"], "text": r["text"]} for r in exact[:limit]]
    part = [r for r in rows if len(nq) >= 4 and (nq in r["key"] or r["key"] in nq)]
    part.sort(key=lambda r: abs(len(r["key"]) - len(nq)))
    return [{"id": r["id"], "text": r["text"]} for r in part[:limit]]

def lookup_sutra(query):
    res = search(query)
    if not res:
        return "No match found in the table."
    return json.dumps(res, ensure_ascii=False)

if __name__ == "__main__":
    for q in sys.argv[1:]:
        print(q, "->", lookup_sutra(q))
