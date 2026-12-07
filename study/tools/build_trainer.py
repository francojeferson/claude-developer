#!/usr/bin/env python3
"""Inject the question bank and blueprint into trainer.template.html -> study/trainer.html."""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from blueprint import DOMAINS, EXAM_ITEMS, EXAM_MINUTES, SCORED_ITEMS, SKILLS  # noqa: E402

KEEP = ["id", "skill", "type", "select", "stem", "options", "answer", "why", "why_not", "source", "trap", "evidence", "basis"]


def safe(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/").replace("<!--", "<\\!--")


def main() -> int:
    root = sys.argv[1]
    bank = []
    for path in sorted(glob.glob(os.path.join(root, "study", "questions", "*.json"))):
        with open(path, encoding="utf-8") as fh:
            for q in json.load(fh):
                bank.append({k: q[k] for k in KEEP if k in q})
    bp = {
        "domains": {str(d): [n, w] for d, (n, w) in DOMAINS.items()},
        "skills": {s: [n, w] for s, (n, w) in SKILLS.items()},
        "exam": {"items": EXAM_ITEMS, "scored": SCORED_ITEMS, "minutes": EXAM_MINUTES},
    }
    with open(os.path.join(HERE, "trainer.template.html"), encoding="utf-8") as fh:
        html = fh.read()
    html = html.replace("__BANK_JSON__", safe(bank)).replace("__BP_JSON__", safe(bp))
    out = os.path.join(root, "study", "trainer.html")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(html)
    print(f"wrote {out}: {len(bank)} questions, {len(html) // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
