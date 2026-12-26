# scheme-rag

A search tool for Indian government schemes, built so that someone can ask a plain question like *"Who is eligible for this internship?"* and get pointed to the exact passage in the official document that answers it.

This is a work in progress, and I'm building it in the open. This README explains what works today, what doesn't yet, and what I learned along the way.

## Why I'm building this

Government schemes (scholarships, internships, grants) are published as long pages and PDFs. The rules about who can apply, how much you get and which documents to carry are spread over several tabs, and they're written in formal language. Plenty of people never find out they qualify for something.

I wanted a tool that takes a normal question and finds the right part of the right document. The long-term goal is a scholarship finder for students, in English, Hindi and Marathi, where every answer points back to its official source.

## Where things stand

**Working now**
- Reads scheme PDFs, cleans out website junk, and splits them into searchable chunks
- Finds the most relevant chunks for a question using multilingual embeddings
- A small evaluation script that scores the search, so I can tell whether a change actually helped

**Not built yet**
- The step where an LLM writes an answer from the retrieved text
- A user interface
- Hindi and Marathi testing (the embedding model supports them, but I haven't measured it yet)
- Filtering by state or eligibility rules

## How it works

```
PDF  ->  text  ->  cleaned chunks  ->  embeddings  ->  ChromaDB
                                                          |
question  ->  embedding  ->  closest chunks  <-----------+
```

1. **`ingest.py`** pulls the text out of each PDF with PyMuPDF.
2. **`chunk.py`** removes menus, footers and page numbers, then splits the text into chunks of up to 600 characters. The scheme name is added to the top of every chunk, so a chunk never loses track of which scheme it came from.
3. **`index.py`** turns each chunk into a vector with `intfloat/multilingual-e5-small` and stores it in ChromaDB (cosine distance).
4. **`ask.py`** takes a question, embeds it the same way, and prints the three closest chunks with their source.
5. **`eval.py`** runs every question in `eval/questions.csv` and reports top-1 and top-3 accuracy, plus the rank of the right document for each question.

## Results so far

I wrote 8 test questions about one scheme (the ICRO Amrit Internship Programme) and checked whether the right document shows up in the top results. The index has 9 PDFs in total, including a few unrelated schemes that act as noise.

| Run | What changed | Chunks | Top-1 | Top-3 |
|---|---|---|---|---|
| 1 | Baseline: `paraphrase-multilingual-MiniLM-L12-v2` | 21 | 75% | 75% |
| 2 | Stronger cleaning (footers, tag lines, repeated titles) | 16 | 62% | 75% |
| 3 | Switched to `multilingual-e5-small` | 16 | 75% | 100% |

**What I took from this**

- **Cleaning the text did not fix the problem.** I expected it to. The two failing questions were both about eligibility, and cleaner chunks didn't move them.
- **The model was the real issue.** The first model is trained to match sentences with similar meaning, not to match a short question to a passage that answers it. A model built for question-to-passage search fixed both failures.
- **A good score on a small test proves little.** With only 16 chunks, "top 3" covers a big slice of the whole index, and all 8 questions come from one scheme. I expect the numbers to drop as I add more documents.

## Things that went wrong (and what they taught me)

- **Some scheme pages hold almost nothing.** One scholarship page I tried only had a single paragraph. Every tab (Benefits, Eligibility, Documents) repeated it. A search tool can't answer "how much money do I get?" from a page that doesn't say. Checking the data before indexing it matters as much as the model.
- **"The answer isn't in my data" and "my search missed it" are different failures.** For a while the eligibility rules weren't in the index at all, because I had only saved the Details tab. Tuning the model wouldn't have fixed that.
- **Copy-and-paste mistakes cost real time.** Wrong folder, wrong Python, a nested duplicate project folder. Boring, but it's part of the work.

## Limitations

- Tiny corpus: 9 PDFs covering about 5 schemes, and only the ICRO scheme has all its tabs.
- Small evaluation set, all questions about one scheme, written by me after reading the documents.
- No answer generation yet, so it returns passages, not sentences.
- No handling of state or eligibility. A Himachal Pradesh scheme can currently show up for a question that has nothing to do with Himachal.
- The documents are snapshots from myScheme and will go out of date.

## What's next

1. Add 15 to 20 scholarship schemes, checking that each page actually has content in every tab
2. Grow the question set to 40 to 50, including Hindi and Marathi questions, and report the English vs Marathi gap
3. Split chunks by section (Eligibility, Benefits, Documents) instead of by length
4. Try hybrid search (keywords plus embeddings) and measure it against the same questions
5. Add an LLM step that answers only from retrieved text, cites its source, and says "not sure" when the documents don't cover the question
6. Pull structured facts (income limit, category, age, state) out of each scheme, so eligibility is checked with logic and not guessed
7. A simple Streamlit or Telegram interface, and then real users

## Running it yourself

These steps are for Windows and PowerShell, which is what I use.

```powershell
git clone https://github.com/ashikarrawat-ops/scheme-rag.git
cd scheme-rag
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

python src\ingest.py
python src\chunk.py
python src\index.py
python src\ask.py "Who is eligible for the internship programme?"
python src\eval.py
```

The first run of `index.py` downloads the embedding model (roughly 470 MB), so give it a few minutes.

**Adding your own documents.** Save scheme pages from [myscheme.gov.in](https://www.myscheme.gov.in) as PDFs into `data/raw`, named `<scheme name> <tab name>.pdf` (for example `ICRO Amrit Internship Programme Eligibility.pdf`). The tab name at the end must be one of: Details, Benefits, Eligibility, Application Process, Documents Required. After adding files, rerun `ingest.py`, `chunk.py` and `index.py`.

**Changing the model.** The model name and its query/passage prefixes live in `src/config.py`. After changing it, rebuild the index with `index.py` and rerun `eval.py` to compare.

## Project layout

```
scheme-rag/
├── data/raw/          scheme PDFs (public pages from myScheme)
├── eval/questions.csv test questions with the expected source document
├── src/
│   ├── config.py      model name and prefixes
│   ├── ingest.py      PDF to text
│   ├── chunk.py       cleaning and chunking
│   ├── index.py       embeddings and ChromaDB
│   ├── ask.py         search from the command line
│   └── eval.py        top-1 / top-3 scoring
└── requirements.txt
```

The folders `data/processed`, `data/chroma` and `data/chunks.json` are generated by the scripts and are not committed.

## A note on accuracy

This is a learning project and not an official source. Scheme rules change, and a retrieved passage may be out of date. Always confirm eligibility and deadlines on the official scheme website or with the relevant office before you apply.

## Tech

Python, PyMuPDF, sentence-transformers, ChromaDB, pandas.
