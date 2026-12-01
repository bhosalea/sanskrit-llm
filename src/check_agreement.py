import json, os, re
from indic_transliteration import sanscript
from vidyut.prakriya import Data, Source
from sanskrit_tools import _BASE

data = Data(os.path.join(_BASE, "prakriya"))
vid = {s.code: s.text for s in data.load_sutras() if s.source == Source.Ashtadhyayi}
rows = json.load(open("data/raw/ashtadhyayi/ashtadhyayi-sutras.json", encoding="utf-8-sig"))["sutras"].values()
mine = {r["Sutra_id"]: r["Sutra_text"] for r in rows}

STRIP = re.compile(r"[\s|\u0964\u0965\u093d'\u2019\u2018`\-.\d]")
def n_dev(s): return STRIP.sub("", s)
def n_vid(s): return n_dev(sanscript.transliterate(s, sanscript.SLP1, sanscript.DEVANAGARI))
def key(c):
    try:
        return tuple(int(x) for x in c.split("."))
    except ValueError:
        return (999, c)

common = sorted(set(vid) & set(mine), key=key)
bad = [c for c in common if n_vid(vid[c]) != n_dev(mine[c])]
print("Vidyut Ashtadhyayi sutras:", len(vid), "| in your dataset:", len(mine), "| compared:", len(common))
print("only in Vidyut:", len(set(vid) - set(mine)), "| only in dataset:", len(set(mine) - set(vid)))
print("agree:", len(common) - len(bad), "| differ:", len(bad))
for c in bad[:20]:
    print(c, "| vidyut:", sanscript.transliterate(vid[c], sanscript.SLP1, sanscript.IAST),
          "| dataset:", sanscript.transliterate(mine[c], sanscript.DEVANAGARI, sanscript.IAST))
