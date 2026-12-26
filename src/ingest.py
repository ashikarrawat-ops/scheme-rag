import pymupdf
from pathlib import Path

RAW = Path("data/raw")
OUT = Path("data/processed")
OUT.mkdir(parents=True, exist_ok=True)

for pdf in RAW.glob("*.pdf"):
    doc = pymupdf.open(pdf)
    pages = [page.get_text() for page in doc]
    text = "\n\n".join(pages)
    (OUT / f"{pdf.stem}.txt").write_text(text, encoding="utf-8")
    print(f"{pdf.name}: {len(doc)} pages, {len(text)} chars")