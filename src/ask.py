import sys
import chromadb
from sentence_transformers import SentenceTransformer
from config import MODEL_NAME, QUERY_PREFIX

query = " ".join(sys.argv[1:]) or input("Question: ")

model = SentenceTransformer(MODEL_NAME)
col = chromadb.PersistentClient(path="data/chroma").get_collection("schemes")

res = col.query(query_embeddings=model.encode([QUERY_PREFIX + query]).tolist(), n_results=3)

for doc, meta, dist in zip(res["documents"][0], res["metadatas"][0], res["distances"][0]):
    print(f"\n--- {meta['source']}  (distance: {dist:.2f}) ---")
    print(doc)