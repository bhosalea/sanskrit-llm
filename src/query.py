import sys
import chromadb
import anthropic
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

load_dotenv()
question = " ".join(sys.argv[1:]) or "What does the first verse say?"

model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
col = chromadb.PersistentClient(path="data/processed/chroma").get_collection("gita")
res = col.query(query_embeddings=model.encode([question]).tolist(), n_results=3)
context = "\n\n".join(res["documents"][0])

client = anthropic.Anthropic()
r = client.messages.create(
    model="claude-sonnet-4-6",
    max_tokens=600,
    system="You are a Sanskrit tutor. Use the provided passages. If they don't contain the answer, say so instead of guessing.",
    messages=[{"role": "user", "content": f"Passages:\n{context}\n\nQuestion: {question}"}],
)
print("--- Retrieved ---\n" + context + "\n\n--- Answer ---\n" + r.content[0].text)
