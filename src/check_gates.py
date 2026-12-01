from tutor import _gate
qs = [
 ("Give the aorist 3rd person singular of gam.", "verb"),
 ("What is the potential 3rd person singular of bhū?", "verb"),
 ("How do I say 'he will do' in Sanskrit?", "none"),
 ("Conjugate kṛ in the present tense, 3rd person plural.", "verb"),
 ("Join vāk and īśa with sandhi.", "sandhi"),
 ("What happens when tat meets ca?", "sandhi"),
 ("Give the present 3rd person singular of upa-gam.", "verb"),
 ("Which sutra says iko yaṇaci?", "sutra"),
 ("Split the sandhi in: tadapi", "none"),
 ("Name the lakāra (tense/mood) of akurvata, using the Sanskrit term.", "none"),
 ("What is the verbal root of the form akurvata?", "none"),
 ("Identify case and number of yuyutsavaḥ (from yuyutsu). Answer in English.", "none"),
 ("Join with sandhi: tat + śrutvā", "sandhi"),
 ("Which Aṣṭādhyāyī sūtra number is 'vṛddhir eci'?", "sutra"),
]
for q, exp in qs:
    names = [t["name"] for t in _gate(q)[0]]
    print(names or "[]", "| expected", exp, "|", q)
