import os
from vidyut.prakriya import (Vyakarana, Data, Pada, Prayoga, Lakara, Purusha, Vacana, DhatuPada)
from sanskrit_tools import _entries, _BASE, _iast
from sutra_lookup import search

data = Data(os.path.join(_BASE, "prakriya"))
text_of = {(str(s.source), s.code): s.text for s in data.load_sutras()}
print("sutras loaded from Vidyut:", len(text_of))
v = Vyakarana(log_steps=True)

def show(code, lakara, label):
    entry = next(e for e in _entries() if e.code == code)
    pada = Pada.Tinanta(dhatu=entry.dhatu, prayoga=Prayoga.Kartari, lakara=getattr(Lakara, lakara),
                        purusha=Purusha.Prathama, vacana=Vacana.Eka, dhatu_pada=DhatuPada.Parasmaipada)
    for p in list(v.derive(pada))[:2]:
        print("\n=====", label, "->", _iast(p.text), "=====")
        for st in p.history:
            src = str(st.source)
            vid = _iast(text_of.get((src, st.code), ""))
            mine = ""
            if "shtadhyayi" in src:
                hit = search(st.code)
                mine = hit[0]["text"] if hit else "(not in my table)"
            print(f"  {src} {st.code} | vidyut: {vid} | my table: {mine} | result: {st.result}")

show("01.0001", "Lun", "bhū aorist 3sg")
show("01.1137", "Lat", "gam present 3sg")
show("01.1137", "Lun", "gam aorist 3sg")
