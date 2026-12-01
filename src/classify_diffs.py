import json, os, re, unicodedata
from indic_transliteration import sanscript
from vidyut.prakriya import Data, Source
from sanskrit_tools import _BASE

SLP, DEV, IAST = sanscript.SLP1, sanscript.DEVANAGARI, sanscript.IAST
data = Data(os.path.join(_BASE, "prakriya"))
vid = {s.code: s.text for s in data.load_sutras() if s.source == Source.Ashtadhyayi}
rows = json.load(open("data/raw/ashtadhyayi/ashtadhyayi-sutras.json", encoding="utf-8-sig"))["sutras"].values()
mine = {r["Sutra_id"]: r["Sutra_text"] for r in rows}

STRIP = re.compile(r"[\s|\u0964\u0965\u093d'\u2019\u2018`\-.\d]")
def clean(s): return STRIP.sub("", unicodedata.normalize("NFC", s))
def key(c):
    try:
        return tuple(int(x) for x in c.split("."))
    except ValueError:
        return (999, c)
def collapse(s):
    for ch in "ṃṅñṇm":
        s = s.replace(ch, "n")
    return re.sub(r"(.)\1", r"\1", s)
def line(c):
    return f"{c} | vidyut: {sanscript.transliterate(vid[c], SLP, IAST)} | dataset: {sanscript.transliterate(mine[c], DEV, IAST)}"

V = {c: clean(sanscript.transliterate(t, SLP, IAST)) for c, t in vid.items()}
D = {c: clean(sanscript.transliterate(t, DEV, IAST)) for c, t in mine.items()}
common = sorted(set(V) & set(D), key=key)
cats = {"dataset text is shorter": [], "vidyut text is shorter": [],
        "spelling-like (nasals / doubled consonants)": [], "other": []}
agree = 0
for c in common:
    a, b = V[c], D[c]
    if a == b:
        agree += 1
    elif a.startswith(b):
        cats["dataset text is shorter"].append(c)
    elif b.startswith(a):
        cats["vidyut text is shorter"].append(c)
    elif collapse(a) == collapse(b):
        cats["spelling-like (nasals / doubled consonants)"].append(c)
    else:
        cats["other"].append(c)

print("compared:", len(common), "| agree after unicode normalization:", agree)
for name, items in cats.items():
    print(f"  {name}: {len(items)}")

extra = sorted(set(D) - set(V), key=key)
print("\nonly in your dataset:", extra)
for c in extra:
    print("  ", c, sanscript.transliterate(mine[c], DEV, IAST))

with open("sutra_diffs.txt", "w", encoding="utf-8") as fh:
    for name, items in cats.items():
        fh.write(f"\n## {name} ({len(items)})\n")
        for c in items:
            fh.write(line(c) + "\n")

for name in ("dataset text is shorter", "vidyut text is shorter", "other"):
    print(f"\n--- {name} (first 12) ---")
    for c in cats[name][:12]:
        print(line(c))
