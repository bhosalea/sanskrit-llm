"""Deterministic Sanskrit helpers: verb forms (Vidyut) and sandhi joining (Vidyut rule table).
Sanskrit input and output are IAST; SLP1 is used internally."""
import csv
import os
import re

from indic_transliteration import sanscript
from vidyut.prakriya import Data, Vyakarana, Pada, Prayoga, Lakara, Purusha, Vacana, DhatuPada, Source

_BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "raw", "vidyut-latest")
_VY = Vyakarana(log_steps=False)
_ENTRIES = None
_RULES = None

_LAKARA = {"present": "Lat", "perfect": "Lit", "aorist": "Lun", "simple future": "Lrt",
           "periphrastic future": "Lut", "imperfect": "Lan", "imperative": "Lot",
           "potential": "VidhiLin", "benedictive": "AshirLin", "conditional": "Lrn"}
_PERSON = {1: "Uttama", 2: "Madhyama", 3: "Prathama"}
_NUMBER = {"singular": "Eka", "dual": "Dvi", "plural": "Bahu"}
_VOICE_ARG = {"active": "Kartari", "passive": "Karmani", "impersonal": "Bhave"}


def _slp(text):
    text = text.strip()
    if re.search(r"[\u0900-\u097F]", text):
        return sanscript.transliterate(text, sanscript.DEVANAGARI, sanscript.SLP1)
    return sanscript.transliterate(text, sanscript.IAST, sanscript.SLP1)


def _iast(text):
    return sanscript.transliterate(text, sanscript.SLP1, sanscript.IAST)


def _entries():
    global _ENTRIES
    if _ENTRIES is None:
        _ENTRIES = Data(os.path.join(_BASE, "prakriya")).load_dhatu_entries()
    return _ENTRIES


def _name_variants(aupadeshika):
    s = re.sub(r"[\\^~]", "", aupadeshika)
    out = {s}
    for pre in ("qu", "wu"):
        if s.startswith(pre) and len(s) > len(pre) + 1:
            out.add(s[len(pre):])
    for v in list(out):
        if len(v) > 2 and v[-1] in "YRNxX":
            out.add(v[:-1])
        if v.endswith("ir") and len(v) > 3:
            out.add(v[:-2])
    return out


def _row(e, exact):
    return {"code": e.code, "root": e.dhatu.aupadeshika, "gana": str(e.dhatu.gana),
            "meaning": _iast(e.artha), "exact": exact}


def _norm_code(q):
    m = re.fullmatch(r"(\d{1,2})\.(\d{1,4})", q.strip())
    return f"{int(m.group(1)):02d}.{int(m.group(2)):04d}" if m else None


def find_roots(query, limit=8):
    """Candidate Dhatupatha entries for a root name (IAST/Devanagari/SLP1) or a code like '01.0001'."""
    q = query.strip()
    code = _norm_code(q)
    if code:
        return [_row(e, True) for e in _entries() if e.code == code]
    qs = q if re.search(r"[A-Z\\^~]", q) else _slp(q)
    exact, near = [], []
    for e in _entries():
        vs = _name_variants(e.dhatu.aupadeshika)
        if qs in vs:
            exact.append(e)
        elif any(v.startswith(qs) and len(v) <= len(qs) + 2 for v in vs):
            near.append(e)
    rows = [_row(e, True) for e in exact]
    rows += [_row(e, False) for e in near[: max(0, limit - len(rows))]]
    return rows


def _dedupe(forms):
    return [f for f in forms if not (f.endswith("d") and (f[:-1] + "t") in forms)]


def _derive_texts(entry, key, person, number, voice, pada_enum=None):
    kwargs = dict(dhatu=entry.dhatu, prayoga=getattr(Prayoga, _VOICE_ARG[voice]),
                  lakara=getattr(Lakara, _LAKARA[key]), purusha=getattr(Purusha, _PERSON[person]),
                  vacana=getattr(Vacana, _NUMBER[number]))
    if pada_enum is not None:
        kwargs["dhatu_pada"] = pada_enum
    return {_iast(p.text) for p in _VY.derive(Pada.Tinanta(**kwargs))}


_VY_LOG = Vyakarana(log_steps=True)
_SKIP_RULES = {"1.3.1", "1.3.2", "1.3.3", "1.3.8", "1.3.9", "1.3.78", "1.4.13", "1.4.14", "3.4.113", "3.4.114", "8.4.68"}
_SUTRA_TEXT = None


def _sutra_texts():
    global _SUTRA_TEXT
    if _SUTRA_TEXT is None:
        _SUTRA_TEXT = {x.code: _iast(x.text) for x in Data(os.path.join(_BASE, "prakriya")).load_sutras()
                       if x.source == Source.Ashtadhyayi}
    return _SUTRA_TEXT


def _fmt(parts):
    return " + ".join(_iast(x) for x in parts if x)


def _derivation(entry, key, person, number, voice, pada_enum, target):
    kwargs = dict(dhatu=entry.dhatu, prayoga=getattr(Prayoga, _VOICE_ARG[voice]),
                  lakara=getattr(Lakara, _LAKARA[key]), purusha=getattr(Purusha, _PERSON[person]),
                  vacana=getattr(Vacana, _NUMBER[number]), dhatu_pada=pada_enum)
    for pr in _VY_LOG.derive(Pada.Tinanta(**kwargs)):
        if _iast(pr.text) != target:
            continue
        steps = []
        for st in pr.history:
            if str(st.source) != str(Source.Ashtadhyayi) or st.code in _SKIP_RULES:
                continue
            steps.append({"rule": st.code, "text": _sutra_texts().get(st.code, ""), "result": _fmt(st.result)})
        return steps[:20]
    return None


def verb_form(root, tense, person=3, number="singular", voice="active", explain=False):
    key = tense.lower().strip()
    if key not in _LAKARA:
        return {"status": "error", "message": "unknown tense; use one of " + ", ".join(sorted(_LAKARA))}
    if person not in _PERSON or number not in _NUMBER or voice not in _VOICE_ARG:
        return {"status": "error", "message": "person must be 1-3, number singular/dual/plural, voice active/passive/impersonal"}
    cands = find_roots(root, limit=10)
    exact = [c for c in cands if c["exact"]]
    if not exact:
        return {"status": "not_found", "candidates": cands,
                "note": "No exact match. If a candidate is the intended root, call again with its code."}
    if len(exact) > 1:
        return {"status": "ambiguous", "candidates": exact,
                "note": "Several roots share this name. Call again with the code of the intended entry as root."}
    entry = next(e for e in _entries() if e.code == exact[0]["code"])
    try:
        everything = _derive_texts(entry, key, person, number, voice)
    except Exception as ex:
        return {"status": "error", "message": repr(ex)[:200], "entry": exact[0]}
    by_pada = {}
    for label, enum in (("parasmaipada", DhatuPada.Parasmaipada), ("atmanepada", DhatuPada.Atmanepada)):
        try:
            got = _derive_texts(entry, key, person, number, voice, enum) & everything
        except Exception:
            got = set()
        if got:
            by_pada[label] = _dedupe(sorted(got))
    all_forms = _dedupe(sorted(everything))
    labelled = {f for fs in by_pada.values() for f in fs}
    rest = [f for f in all_forms if f not in labelled]
    result = {"status": "ok" if all_forms else "no_forms", "entry": exact[0], "request": {"tense": key, "person": person, "number": number, "voice": voice}, "forms": all_forms}
    if by_pada:
        result["by_pada"] = by_pada
    if rest:
        result["unlabelled"] = rest
    if explain and by_pada:
        deriv = {}
        for label, enum in (("parasmaipada", DhatuPada.Parasmaipada), ("atmanepada", DhatuPada.Atmanepada)):
            fs = by_pada.get(label)
            if fs:
                steps = _derivation(entry, key, person, number, voice, enum, fs[0])
                if steps is not None:
                    deriv[label] = {"form": fs[0], "steps": steps}
        if deriv:
            result["derivation"] = deriv
            result["derivation_note"] = ("Steps come from a Paninian rule engine and are simplified: routine marker and definition rules are omitted. "
                                         "Result strings contain technical marker letters such as ~ that are not part of the final word. "
                                         "Only rules listed here may be cited by number.")
    return result


_V = "aAiIuUfFxXeEoO"
_VOICE = {"k": "g", "w": "q", "p": "b"}


def _rules():
    global _RULES
    if _RULES is None:
        with open(os.path.join(_BASE, "sandhi", "rules.csv"), encoding="utf-8") as fh:
            _RULES = [r for r in csv.DictReader(fh) if r["first"] and r["second"]]
    return _RULES


def join_sandhi(first, second):
    a, b = _slp(first), _slp(second)
    if not a or not b:
        return {"status": "error", "message": "both words are required"}
    if a in ("nis", "dus") and b[0] in "kKpP":
        return {"status": "ok", "results": [_iast(a[:-1] + "z" + b)],
                "source": "hand-written exception: nis/dus before k, kh, p, ph (unverified)"}
    best, best_w = [], -1
    for r in _rules():
        f, s, res = r["first"], r["second"], r["result"]
        if a.endswith(f) and b.startswith(s):
            w = len(f) + len(s)
            cand = a[: len(a) - len(f)] + res.replace(" ", "") + b[len(s):]
            if w > best_w:
                best, best_w = [cand], w
            elif w == best_w and cand not in best:
                best.append(cand)
    if best:
        return {"status": "ok", "results": [_iast(x) for x in best], "source": "Vidyut sandhi rule table"}
    if a[-1] in _VOICE and b[0] in _V:
        return {"status": "ok", "results": [_iast(a[:-1] + _VOICE[a[-1]] + b)],
                "source": "hand-written rule: final k/ṭ/p voiced before a vowel (unverified)"}
    return {"status": "not_covered",
            "message": "No rule for this combination in the table. This does NOT mean the words join unchanged."}
