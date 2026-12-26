import json
import re
from pathlib import Path

PROCESSED = Path("data/processed")
OUT = Path("data/chunks.json")
MAX_CHARS = 600

TABS = ["Details", "Benefits", "Eligibility", "Application Process", "Documents Required"]
JUNK = {
    "Was this helpful?", "Back", "Share", "Check Eligibility", "|", "®",
    "Sources And References", "Guidelines", "Official Website", "Handbook",
    "News and Updates", "No new news and updates available", "Powered by",
    "Digital India Corporation(DIC)", "Ministry of Electronics & IT (MeitY)",
    "Government of India", "Connect on Social Media", "Quick Links",
    "About Us", "Contact Us", "Screen Reader", "Accessibility Statement",
    "Internship", "Stipend", "Student", "Youth Productivity",
    "Ministry Of Chemicals And Fertilizers",
    "Frequently Asked Questions", "Disclaimer", "Useful Links", "Get in touch",
}
JUNK_PATTERNS = [
    r"^\d{1,2}/\d{1,2}/\d{2,4}, \d{1,2}:\d{2} [AP]M$",  # print date and time
    r"^https?://",                                       # page URL
    r"^\d+/\d+$",                                        # page numbers like 1/3
    r"^©",                                               # copyright line
]

def is_junk(line):
    return line in JUNK or any(re.match(p, line) for p in JUNK_PATTERNS)

def base_name(stem):
    # "ICRO Amrit Internship Programme Eligibility" -> "ICRO Amrit Internship Programme"
    for t in TABS:
        if stem.endswith(" " + t):
            return stem[: -len(t) - 1]
    return stem

def clean(lines, base):
    # remove the tab-menu block at the top of the page
    for i in range(len(lines) - len(TABS) + 1):
        if lines[i:i + len(TABS)] == TABS:
            del lines[i:i + len(TABS)]
            break
    # cut off the website footer
    for i, l in enumerate(lines):
        if l == "Frequently Asked Questions":
            lines = lines[:i]
            break
    # remove junk, and repeated scheme titles (the file name is added to each chunk anyway)
    return [l for l in lines if not is_junk(l) and l != base]

chunks = []
for txt in sorted(PROCESSED.glob("*.txt")):
    lines = [l.strip() for l in txt.read_text(encoding="utf-8").splitlines() if l.strip()]
    lines = clean(lines, base_name(txt.stem))
    current, part = "", 0
    for line in lines:
        if current and len(current) + len(line) + 1 > MAX_CHARS:
            chunks.append({"source": txt.stem, "chunk_id": f"{txt.stem}_{part}", "text": f"{txt.stem}\n{current}"})
            part += 1
            current = line
        else:
            current = f"{current}\n{line}" if current else line
    if current:
        chunks.append({"source": txt.stem, "chunk_id": f"{txt.stem}_{part}", "text": f"{txt.stem}\n{current}"})

OUT.write_text(json.dumps(chunks, ensure_ascii=False, indent=2), encoding="utf-8")
print(len(chunks), "chunks saved to", OUT)