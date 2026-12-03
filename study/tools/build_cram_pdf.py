#!/usr/bin/env python3
"""Pick the best lines of the cram guide and print them as a short A4 PDF.

cram-guide.md is long (about 22,000 words). This script keeps the lines that earn the most marks per printed word.
1. It reads cram-guide.md. It takes the ★ must-know lines, every decision rule, the ★ traps, and the ★ names.
2. It removes the source tags and the near-duplicate lines.
3. It shares the page space among the skills in proportion to their exam weight. A skill that needs less
   than its share gives the rest back to the others.
4. Inside a skill, it keeps the lines with the most value per word. Decision rules and traps come first.
   Then come facts with numbers, exact names, or a limit ("not", "never", "only").
5. It tries budgets until the text fits the page limit. It prints two columns, heaviest domain first.
The browser prints the PDF, so it needs Microsoft Edge or Google Chrome. There are no Python dependencies.

Example:
  python -I study/tools/build_cram_pdf.py --pages 4    writes study/cram-best-of-4p.pdf
  python -I study/tools/build_cram_pdf.py --pages 8    writes study/cram-best-of-8p.pdf (nearly the whole ★ list)
"""
import argparse
import html
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_cheatsheet_pdf import inline, print_to_pdf  # noqa: E402

STUDY = Path(__file__).resolve().parent.parent

MIN_WORDS = 45  # every skill keeps at least a line or two, whatever its weight
KIND_FACTOR = {"decision": 1.6, "trap": 1.3, "must": 1.0, "names": 1.0}
KIND_ORDER = ["must", "decision", "trap", "names"]
KIND_LABEL = {"must": "Must know", "decision": "Choose this, not that", "trap": "Traps", "names": "Exact strings"}
STOP = set("a an the of to in on for and or is are be it its with as at by that this you your if then than from into".split())

DOMAIN_RE = re.compile(r"^## Domain (\d): (.+?) — ([\d.]+)% \(≈ ([\d.]+) items\)")
SKILL_RE = re.compile(r"^### (\d\.\d) (.+?) — ([\d.]+)% \(≈ ([\d.]+) items\)")
SRC_TAG = re.compile(r"\s*`\[[^\]]+\]`\s*$")
SCREEN = re.compile(r"\s*\(S\d+[A-Z]?(?:,\s*S\d+[A-Z]?)*\)")
ALSO = re.compile(r"\s*_\(also [^)]*\)_")

CSS = """
@page { size: A4; margin: 9mm 9mm 10mm 9mm; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family: "Segoe UI", Calibri, Arial, sans-serif; font-size: 8.1pt; line-height: 1.22; color: #111; margin: 0; }
.top { border-bottom: 1.4pt solid #111; margin-bottom: 3pt; padding-bottom: 3pt; }
.top h1 { font-size: 14pt; margin: 0; }
.top p { margin: 2pt 0 0; font-size: 7.9pt; color: #333; }
.cols { column-count: 2; column-gap: 7mm; column-rule: 0.4pt solid #bbb; }
.dom { margin: 6pt 0 3pt; padding: 2pt 6pt; background: #1b3a6b; color: #fff; break-after: avoid; }
.dom h2 { margin: 0; font-size: 10.4pt; display: flex; justify-content: space-between; align-items: baseline; gap: 8pt; }
.dom .w { font-size: 8.2pt; font-weight: 600; white-space: nowrap; }
.dom p { margin: 1pt 0 0; font-size: 7.7pt; color: #e6ecf6; }
.dom code { background: rgba(255,255,255,.2); color: #fff; }
.skill { margin: 0 0 3pt; }
.skill h3 { font-size: 8.8pt; margin: 3pt 0 2pt; padding: 1pt 4pt; background: #e4e8ee; border-left: 2.5pt solid #1b3a6b;
            break-after: avoid; display: flex; justify-content: space-between; gap: 4pt; }
.skill h3 .w { font-weight: 600; color: #1b3a6b; white-space: nowrap; font-size: 7.5pt; }
.lab { font-size: 6.7pt; font-weight: 700; letter-spacing: .05em; text-transform: uppercase; color: #555; margin: 2pt 0 1pt; break-after: avoid; }
ul { margin: 0; padding-left: 9pt; }
li { margin: 0.8pt 0; break-inside: avoid; }
li::marker { font-size: 8.4pt; color: #1b3a6b; }
.rule { margin: 1.6pt 0; padding-left: 4pt; border-left: 1.6pt solid #9fb3d1; break-inside: avoid; }
.not { color: #7a1f1f; }
.why { color: #444; font-style: italic; }
code { font-family: Consolas, "Cascadia Mono", monospace; font-size: 7.4pt; background: #ececec; padding: 0 1.5pt; border-radius: 2pt; }
"""


@dataclass
class Item:
    skill: str
    kind: str  # must | decision | trap | names
    text: str = ""
    cells: list = field(default_factory=list)  # decision rules: signal, choose, avoid, why
    order: int = 0
    words: int = 0
    value: float = 0.0
    density: float = 0.0

    def plain(self) -> str:
        return " ".join(self.cells[:3]) if self.kind == "decision" else self.text


# ---------------------------------------------------------------- reading the guide

def clean(text: str) -> str:
    text = ALSO.sub("", SCREEN.sub("", SRC_TAG.sub("", text)))
    return re.sub(r"\s{2,}", " ", text.replace("★", "")).strip()


def is_matrix(text: str) -> bool:
    """A table row with several Yes or No cells. Its column headers are lost, so it means nothing on paper."""
    return sum(cell.strip().lower() in ("yes", "no") for cell in text.split(" → ")) >= 3


def heading_kind(line: str) -> str:
    title = line.strip("*").strip().lower()
    for start, kind in (("★ must", "must"), ("decision", "decision"), ("traps", "trap"), ("names", "names")):
        if title.startswith(start):
            return kind
    return "other"  # "Also know", checkpoints, hedged claims: not part of the best-of


def parse(path: Path):
    domains: dict[str, dict] = {}
    skills: dict[str, dict] = {}
    items: list[Item] = []
    dom = skill = kind = None
    for line in path.read_text(encoding="utf-8").splitlines():
        match = DOMAIN_RE.match(line)
        if match:
            dom, skill, kind = match.group(1), None, None
            domains[dom] = {"name": match.group(2), "weight": float(match.group(3)), "exam": float(match.group(4)),
                            "breath": "", "skills": []}
            continue
        if line.startswith("**In one breath:**") and dom:
            domains[dom]["breath"] = line[len("**In one breath:**"):].strip()
            continue
        match = SKILL_RE.match(line)
        if match:
            skill, kind = match.group(1), None
            skills[skill] = {"name": match.group(2), "weight": float(match.group(3)), "exam": float(match.group(4)), "domain": dom}
            domains[dom]["skills"].append(skill)
            continue
        if line.startswith("## "):
            skill = kind = None  # the appendix and anything after it
            continue
        if skill is None:
            continue
        if line.startswith("**") and line.endswith("**"):
            kind = heading_kind(line)
        elif kind == "decision" and line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if set("".join(cells)) <= set("-: ") or cells[0] == "Scenario signal":
                continue
            items.append(Item(skill, "decision", cells=[clean(c) for c in cells[:4]]))
        elif line.startswith("- "):
            text = line[2:].strip()
            if kind == "must":
                if not is_matrix(clean(text)):
                    items.append(Item(skill, "must", text=clean(text)))
            elif kind in ("trap", "names") and text.startswith("★"):
                items.append(Item(skill, kind, text=clean(text)))
    for number, item in enumerate(items):
        item.order = number
    return domains, skills, items


# ---------------------------------------------------------------- choosing the best lines

def tokens(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9_]+(?:\.[0-9]+)?", text.lower()) if w not in STOP and len(w) > 1}


def drop_duplicates(items: list[Item]) -> tuple[list[Item], int]:
    """Inside one skill, drop a line that repeats a better line (same words, shared at least half)."""
    kept: list[Item] = []
    seen: dict[str, list[set[str]]] = {}
    dropped = 0
    for item in sorted(items, key=lambda i: (KIND_ORDER.index(i.kind) if i.kind != "must" else 9, i.order)):
        words = tokens(item.plain())
        pool = seen.setdefault(item.skill, [])
        if len(words) >= 4 and any(len(other) >= 4 and len(words & other) / len(words | other) >= 0.5 for other in pool):
            dropped += 1
            continue
        pool.append(words)
        kept.append(item)
    return sorted(kept, key=lambda i: i.order), dropped


def feature_factor(text: str) -> float:
    factor = 1.0
    if re.search(r"\d|`", text):
        factor += 0.15  # numbers and exact names are easy to test
    if re.search(r"\b(not|never|no|only|cannot|rejects?|must|without|instead|always)\b", text, re.I):
        factor += 0.15  # a limit or a contrast is what an exam item turns on
    return factor


def score(items: list[Item]) -> None:
    """Set the size of each line and its value per word. Only lines of one skill are compared with each other."""
    for item in items:
        item.words = len(item.plain().split()) + (len(item.cells[3].split()) if item.kind == "decision" and len(item.cells) > 3 else 0)
        item.value = KIND_FACTOR[item.kind] * feature_factor(item.plain())
        item.density = item.value / (item.words + 5)


def allocate(needed: dict[str, int], weight: dict[str, float], budget: float) -> dict[str, float]:
    """Share the word budget among the skills by exam weight. A skill that needs less gives the rest back."""
    share: dict[str, float] = {}
    open_skills = set(needed)
    left = float(budget)
    while open_skills:
        total = sum(weight[s] for s in open_skills)
        small = [s for s in open_skills if needed[s] <= left * weight[s] / total]
        if not small:
            share.update({s: left * weight[s] / total for s in open_skills})
            break
        for s in small:
            share[s] = needed[s]
            left -= needed[s]
            open_skills.discard(s)
    return share


def select(items: list[Item], skills: dict[str, dict], budget: float) -> list[Item]:
    by_skill: dict[str, list[Item]] = {}
    for item in items:
        by_skill.setdefault(item.skill, []).append(item)
    share = allocate({s: sum(i.words for i in lst) for s, lst in by_skill.items()},
                     {s: skills[s]["weight"] for s in by_skill}, budget)
    chosen: list[Item] = []
    for skill, lines in by_skill.items():
        room = max(share[skill], MIN_WORDS)  # no skill disappears from the sheet
        for item in sorted(lines, key=lambda i: -i.density):
            if item.words <= room:
                chosen.append(item)
                room -= item.words
    return chosen


# ---------------------------------------------------------------- the page

def rule_html(cells: list[str]) -> str:
    signal, choose, avoid, why = (cells + ["", "", "", ""])[:4]
    out = f'<p class="rule">{inline(signal)} &rarr; <strong>{inline(choose)}</strong>'
    if avoid:
        out += f' <span class="not">&#10007;&nbsp;{inline(avoid)}</span>'
    if why:
        out += f' <span class="why">&mdash; {inline(why)}</span>'
    return out + "</p>"


def render(domains, skills, chosen: list[Item], totals: dict[str, int], pages: int) -> str:
    by_skill: dict[str, list[Item]] = {}
    for item in chosen:
        by_skill.setdefault(item.skill, []).append(item)
    kept = {k: sum(1 for i in chosen if i.kind == k) for k in KIND_ORDER}
    body = ['<div class="top"><h1>CCDV-F best-of cram sheet</h1>',
            "<p>The best lines of <code>cram-guide.md</code>: ★ must-know facts, decision rules, and ★ traps. "
            "Heaviest exam domain first. Each skill gets space in proportion to its exam weight. "
            f"Inside a skill, the best lines come first. The text is cut to fit {pages} pages. "
            "<strong>&#10007;</strong> = do not choose. "
            f"Kept {kept['decision']} of {totals['decision']} decision rules, {kept['must']} of {totals['must']} must-know lines, "
            f"{kept['trap']} of {totals['trap']} traps. Study sheet only: do not take it to the exam desk.</p></div>"]
    for dom, info in domains.items():
        blocks = []
        for skill in info["skills"]:
            group = sorted(by_skill.get(skill, []), key=lambda i: i.order)
            if not group:
                continue
            sk = skills[skill]
            parts = [f'<section class="skill"><h3><span>{skill} {html.escape(sk["name"])}</span>'
                     f'<span class="w">{sk["weight"]:g}% &middot; &asymp;{sk["exam"]:g} items</span></h3>']
            for kind in KIND_ORDER:
                lines = [i for i in group if i.kind == kind]
                if not lines:
                    continue
                parts.append(f'<div class="lab">{KIND_LABEL[kind]}</div>')
                if kind == "decision":
                    parts.extend(rule_html(i.cells) for i in lines)
                else:
                    parts.append("<ul>" + "".join(f"<li>{inline(i.text)}</li>" for i in lines) + "</ul>")
            blocks.append("".join(parts) + "</section>")
        if blocks:
            body.append(f'<div class="dom"><h2><span>Domain {dom} &middot; {html.escape(info["name"])}</span>'
                        f'<span class="w">{info["weight"]:g}% &middot; &asymp;{info["exam"]:g} exam items</span></h2>'
                        f'<p>{inline(info["breath"])}</p></div>')
            body.append('<div class="cols">' + "".join(blocks) + "</div>")
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>CCDV-F best-of cram sheet</title><style>{CSS}</style></head><body>{"".join(body)}</body></html>'


def count_pages(pdf: Path) -> int:
    return len(re.findall(rb"/Type\s*/Page\b", pdf.read_bytes()))


def main() -> int:
    ap = argparse.ArgumentParser(description="Print the best lines of the cram guide as a short A4 PDF.")
    ap.add_argument("--guide", type=Path, default=STUDY / "cram-guide.md")
    ap.add_argument("--out", type=Path, help="PDF to write (default: study/cram-best-of-<pages>p.pdf)")
    ap.add_argument("--pages", type=int, default=4, help="page limit (default 4)")
    ap.add_argument("--html", type=Path, help="also keep the HTML of the final page here")
    args = ap.parse_args()
    args.out = args.out or STUDY / f"cram-best-of-{args.pages}p.pdf"

    domains, skills, items = parse(args.guide)
    items, dropped = drop_duplicates(items)
    score(items)
    totals = {k: sum(1 for i in items if i.kind == k) for k in KIND_ORDER}
    everything = sum(i.words for i in items)
    print(f"candidates: {len(items)} lines ({totals}); {dropped} near-duplicates dropped; {everything} words in all")

    results: dict[int, int] = {}

    def pages_for(budget: int) -> int:
        if budget not in results:
            page = render(domains, skills, select(items, skills, budget), totals, args.pages)
            print_to_pdf(page, args.out)
            results[budget] = count_pages(args.out)
            print(f"  budget {budget:5d} words -> {results[budget]} pages")
        return results[budget]

    budget = everything
    if pages_for(budget) > args.pages:
        low, high = 0, everything  # a budget of low fits, a budget of high does not
        while high - low > 30:
            middle = (low + high) // 2
            low, high = (middle, high) if pages_for(middle) <= args.pages else (low, middle)
        budget = low
    chosen = select(items, skills, budget)
    print_to_pdf(render(domains, skills, chosen, totals, args.pages), args.out, args.html)
    print(f"kept {len(chosen)} of {len(items)} lines, {sum(i.words for i in chosen)} words, {count_pages(args.out)} pages "
          f"(budget {budget} words)")
    for skill, info in skills.items():
        mine = [i for i in items if i.skill == skill]
        got = [i for i in chosen if i.skill == skill]
        print(f"  {skill:4s} {info['weight']:5.1f}%  kept {len(got):3d} of {len(mine):3d}  {info['name']}")
    print(f"wrote {args.out} ({args.out.stat().st_size / 1e3:.0f} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
