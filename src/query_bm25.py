import re, sys, math
from collections import Counter
from dotenv import load_dotenv
import anthropic

load_dotenv()
question = " ".join(sys.argv[1:]) or "Explain the first verse word by word"

text = open("data/raw/gita.txt", encoding="utf-8").read()
lines = [l.strip() for l in text.splitlines() if l.strip()]
chunks, buf = [], []
for l in lines:
    buf.append(l)
    if re.search(r"(\|\||//)\s*$", l) or len(buf) >= 4:
        chunks.append(" ".join(buf)); buf = []
if buf:
    chunks.append(" ".join(buf))

def tok(s):
    return [t for t in re.split(r"[\s|/.,;:!?()\[\]\-]+", s.lower()) if t]

docs = [tok(c) for c in chunks]
N = len(docs)
avgdl = sum(len(d) for d in docs) / N
df = Counter(t for d in docs for t in set(d))

def score(q, d, k1=1.5, b=0.75):
    tf = Counter(d)
    s = 0.0
    for t in q:
        if t in tf:
            idf = math.log((N - df[t] + 0.5) / (df[t] + 0.5) + 1)
            s += idf * tf[t] * (k1 + 1) / (tf[t] + k1 * (1 - b + b * len(d) / avgdl))
    return s

q = tok(question)
top = sorted(range(N), key=lambda i: score(q, docs[i]), reverse=True)[:3]
context = "\n\n".join(chunks[i] for i in top)

client = anthropic.Anthropic()
r = client.messages.create(
    model="claude-sonnet-4-6",
    max_tokens=600,
    system="You are a Sanskrit tutor. Use the provided passages. If they don't contain the answer, say so instead of guessing.",
    messages=[{"role": "user", "content": f"Passages:\n{context}\n\nQuestion: {question}"}],
)
print("--- Retrieved ---\n" + context + "\n\n--- Answer ---\n" + r.content[0].text)
