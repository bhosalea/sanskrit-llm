import re
import chromadb
from sentence_transformers import SentenceTransformer

text = open("data/raw/gita.txt", encoding="utf-8").read()
lines = [l.strip() for l in text.splitlines() if l.strip()]

# Group lines into verse-sized chunks: close a chunk at a verse-end marker, else every 4 lines
chunks, buf = [], []
for l in lines:
    buf.append(l)
    if re.search(r"(\|\||//)\s*$", l) or len(buf) >= 4:
        chunks.append(" ".join(buf))
        buf = []
if buf:
    chunks.append(" ".join(buf))

print("Chunks:", len(chunks))
model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
embeddings = model.encode(chunks, show_progress_bar=True).tolist()

client = chromadb.PersistentClient(path="data/processed/chroma")
try:
    client.delete_collection("gita")
except Exception:
    pass
col = client.create_collection("gita")
col.add(ids=[str(i) for i in range(len(chunks))], documents=chunks, embeddings=embeddings)
print("Indexed.")
