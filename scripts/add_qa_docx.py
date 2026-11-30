#!/usr/bin/env python3
"""Append the Q&A pairs of a Knowledge Vault Q&A .docx to frontend-src/kb.json (idempotent: rerunning replaces that file's entries).
Document format: 'Question-N: ...', 'Answer: ...', 'Tag: ...' blocks; plain heading lines may sit between them.
Usage: python3 scripts/add_qa_docx.py <file.docx>"""
import json, pathlib, re, subprocess, sys
KB = pathlib.Path(__file__).resolve().parent.parent / "frontend-src" / "kb.json"
SRC = "SOP Business Process & User Guidelines (C-Portal, CRM) Q&A"
# question-number ranges -> (department id, category)
SECTIONS = [(1, 68, "ops", "Business Process SOP: End-to-End Service Provisioning"),
            (69, 96, "it", "C-Portal (Client Portal) User Guidelines"),
            (97, 999, "it", "CRM User Guidelines (KAM system)")]
def main(path):
    txt = subprocess.run(["pandoc", path, "-t", "plain", "--wrap=none"], capture_output=True, text=True, check=True).stdout
    blocks = re.findall(r"Question-(\d+):\s*(.+?)\n\s*\nAnswer:\s*(.+?)\n\s*\nTag:\s*(.+?)\n", txt + "\n", flags=re.S)
    if not blocks: sys.exit("no Question/Answer/Tag blocks found")
    nums = [int(b[0]) for b in blocks]
    assert nums == list(range(1, len(nums) + 1)), "question numbers are not 1..N in order"
    kb = [e for e in json.load(open(KB)) if e.get("src") != SRC]
    nxt = max(int(e["id"][1:]) for e in kb) + 1
    for n, q, a, tag in blocks:
        n = int(n); d, c = next((d, c) for lo, hi, d, c in SECTIONS if lo <= n <= hi)
        one = lambda s: re.sub(r"\s+", " ", s).strip()
        kb.append({"id": f"S{nxt:03d}", "d": d, "c": c, "s": one(tag), "k": "qa", "t": one(q), "b": one(a), "src": SRC, "r": f"Q{n}"}); nxt += 1
    json.dump(kb, open(KB, "w"), ensure_ascii=False); print(len(blocks), "entries; kb now", len(kb))
if __name__ == "__main__": main(sys.argv[1]) if len(sys.argv) > 1 else sys.exit(__doc__)
