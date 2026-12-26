import json
import chromadb
from sentence_transformers import SentenceTransformer
from config import MODEL_NAME, PASSAGE_PREFIX

with open("data/chunks.json", encoding="utf-8") as f:
    chunks = json.load(f)

model = SentenceTransformer(MODEL_NAME)
embeddings = model.encode([PASSAGE_PREFIX + c["text"] for c in chunks], show_progress_bar=True)

client = chromadb.PersistentClient(path="data/chroma")
try:
    client.delete_collection("schemes")  # rebuild fresh each run
except Exception:
    pass
col = client.create_collection("schemes", metadata={"hnsw:space": "cosine"})
col.add(
    ids=[c["chunk_id"] for c in chunks],
    documents=[c["text"] for c in chunks],
    embeddings=embeddings.tolist(),
    metadatas=[{"source": c["source"]} for c in chunks],
)
print(len(chunks), "chunks indexed with", MODEL_NAME)