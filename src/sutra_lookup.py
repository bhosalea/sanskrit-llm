"""Sutra lookup backed by Vidyut's Ashtadhyayi sutra table."""
import difflib
import json
import os
import re
import sys
import unicodedata

from indic_transliteration import sanscript
from vidyut.prakriya import Data, Source

from sanskrit_tools import _BASE

_ROWS = None


def _letters(iast):
    s = unicodedata.normalize("NFC", iast).lower()
    return "".join(ch for ch in s if ch.isalpha())


def _to_iast(q):
    q = q.strip()
    if re.search(r"[\u0900-\u097F]", q):
        return sanscript.transliterate(q, sanscript.DEVANAGARI, sanscript.IAST)
    if re.fullmatch(r"[A-Za-z' ]+", q) and re.search(r"[A-Z]", q[1:]):
        return sanscript.transliterate(q, sanscript.SLP1, sanscript.IAST)
    return q


def _load():
    global _ROWS
    if _ROWS is None:
        data = Data(os.path.join(_BASE, "prakriya"))
        rows = []
        for s in data.load_sutras():
            if s.source != Source.Ashtadhyayi:
                continue
            iast = sanscript.transliterate(s.text, sanscript.SLP1, sanscript.IAST)
            rows.append({"id": s.code, "slp": s.text, "key": _letters(iast)})
        _ROWS = rows
    return _ROWS


def _out(r, how):
    return {"id": r["id"],
            "text": sanscript.transliterate(r["slp"], sanscript.SLP1, sanscript.DEVANAGARI),
            "iast": sanscript.transliterate(r["slp"], sanscript.SLP1, sanscript.IAST),
            "match": how}


def search(query, limit=8):
    rows = _load()
    q = query.strip()
    if re.fullmatch(r"\d+\.\d+\.\d+", q):
        return [_out(r, "number") for r in rows if r["id"] == q]
    nq = _letters(_to_iast(q))
    if not nq:
        return []
    exact = [r for r in rows if r["key"] == nq]
    if exact:
        return [_out(r, "exact") for r in exact[:limit]]
    part = []
    for r in rows:
        k = r["key"]
        if len(nq) >= 6 and nq in k:
            part.append(r)
        elif len(k) >= 6 and k in nq and len(k) >= 0.6 * len(nq):
            part.append(r)
    part.sort(key=lambda r: abs(len(r["key"]) - len(nq)))
    if part:
        return [_out(r, "partial") for r in part[:limit]]
    by_key = {}
    for r in rows:
        by_key.setdefault(r["key"], []).append(r)
    close = difflib.get_close_matches(nq, list(by_key), n=limit, cutoff=0.85)
    return [_out(r, "close") for k in close for r in by_key[k]][:limit]


def lookup_sutra(query):
    res = search(query)
    if not res:
        return "No match found in the table."
    return json.dumps(res, ensure_ascii=False)


if __name__ == "__main__":
    for q in sys.argv[1:]:
        print(q, "->", lookup_sutra(q))
