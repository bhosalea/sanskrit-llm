import csv, os
from sanskrit_tools import find_roots, verb_form, join_sandhi, _entries, _BASE

print("=== root candidates ===")
for name in ("bhū", "gam", "kṛ"):
    print("\n", name)
    for c in find_roots(name, limit=12):
        print("  ", "EXACT" if c["exact"] else "near ", c["code"], c["root"], c["gana"], "|", c["meaning"])

def code_for(name, meaning_start):
    for c in find_roots(name, limit=40):
        if c["exact"] and c["meaning"].lower().startswith(meaning_start):
            return c["code"]

bhu, gam, kr = code_for("bhū", "sattāyām"), code_for("gam", "gatau"), code_for("kṛ", "karaṇe")
print("\ncodes chosen:", bhu, gam, kr)

print("\n=== ambiguity check ===")
r = verb_form("bhū", "present")
print("verb_form('bhū','present') ->", r["status"], "| candidates:", len(r.get("candidates", [])))

V = [(bhu, "present", 3, "singular", "active", "bhavati"),
     (bhu, "perfect", 3, "singular", "active", "babhūva"),
     (bhu, "aorist", 3, "singular", "active", "abhūt"),
     (bhu, "simple future", 3, "singular", "active", "bhaviṣyati"),
     (bhu, "potential", 3, "singular", "active", "bhavet"),
     (bhu, "benedictive", 3, "singular", "active", "bhūyāt"),
     (bhu, "present", 3, "dual", "active", "bhavataḥ"),
     (gam, "present", 3, "singular", "active", "gacchati"),
     (gam, "perfect", 3, "singular", "active", "jagāma"),
     (gam, "aorist", 3, "singular", "active", "agamat"),
     (kr, "present", 3, "singular", "active", "karoti"),
     (kr, "perfect", 3, "singular", "active", "cakāra"),
     (kr, "aorist", 3, "singular", "active", "akārṣīt"),
     (kr, "periphrastic future", 3, "singular", "active", "kartā"),
     (kr, "present", 3, "singular", "passive", "kriyate")]
print("\n=== verb forms ===")
ok = 0
for code, t, p, n, v, exp in V:
    r = verb_form(code, t, p, n, v)
    hit = exp in r.get("forms", [])
    ok += hit
    print("OK  " if hit else "DIFF", t, p, n, v, "->", r.get("forms") or r, "| expected", exp)
print(ok, "/", len(V))

S = [("mahā","ṛṣi","maharṣi"), ("vāk","īśa","vāgīśa"), ("nis","phala","niṣphala"), ("dus","kara","duṣkara"),
     ("jagat","nātha","jagannātha"), ("tat","śrutvā","tacchrutvā"), ("deva","indra","devendra"),
     ("sat","jana","sajjana"), ("tat","ca","tacca"), ("tat","hi","taddhi"), ("manas","hara","manohara"),
     ("punar","api","punarapi"), ("sat","cit","saccit"), ("tat","api","tadapi"), ("ṣaṭ","eva","ṣaḍeva"),
     ("vidyā","ālaya","vidyālaya"), ("iti","ādi","ityādi"), ("su","āgata","svāgata"), ("rāma","iti","rāmeti")]
print("\n=== sandhi ===")
ok = 0
for a, b, exp in S:
    r = join_sandhi(a, b)
    hit = exp in r.get("results", [])
    ok += hit
    print("OK  " if hit else "DIFF", a, "+", b, "->", r.get("results") or r["status"], "| expected", exp, "|", r.get("source", ""))
print(ok, "/", len(S))

print("\n=== dhatupatha rows vs loaded entries ===")
path = os.path.join(_BASE, "prakriya", "dhatupatha.tsv")
rows = list(csv.reader(open(path, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))[1:]
loaded = {e.code for e in _entries()}
missing = [r for r in rows if r and r[0] not in loaded]
print(len(rows), "rows;", len(loaded), "loaded;", len(missing), "not loaded. First few:", missing[:6])
