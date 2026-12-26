import csv
import chromadb
from sentence_transformers import SentenceTransformer
from config import MODEL_NAME, QUERY_PREFIX

model = SentenceTransformer(MODEL_NAME)
col = chromadb.PersistentClient(path="data/chroma").get_collection("schemes")
total = col.count()

with open("eval/questions.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

top1 = top3 = 0
for r in rows:
    res = col.query(query_embeddings=model.encode([QUERY_PREFIX + r["question"]]).tolist(), n_results=total)
    sources = [m["source"] for m in res["metadatas"][0]]
    rank = sources.index(r["expected_source"]) + 1 if r["expected_source"] in sources else None
    top1 += rank == 1
    top3 += rank is not None and rank <= 3
    status = "PASS" if rank is not None and rank <= 3 else "FAIL"
    print(f"{status} | rank {rank} | {r['question']}")

n = len(rows)
print(f"\nModel: {MODEL_NAME}")
print(f"Top-1 accuracy: {top1}/{n} = {top1 / n:.0%}")
print(f"Top-3 accuracy: {top3}/{n} = {top3 / n:.0%}")