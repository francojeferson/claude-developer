#!/usr/bin/env python3
"""Make a print-ready A4 PDF of cheatsheet.md to read along with the audio.

The PDF shows the time where the audio covers each reflex and each section.
The times come from audio/ccdv-f-cheatsheet-pt-en.chapters.txt. Build the audio first.
The script has no Python dependencies. It needs Microsoft Edge or Google Chrome.

Example:
  python -I study/tools/build_cheatsheet_pdf.py
  python -I study/tools/build_cheatsheet_pdf.py --out study/cheatsheet-print.pdf --html keep.html
"""
import argparse
import html
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

STUDY = Path(__file__).resolve().parent.parent

# Sections of the sheet that the audio covers, with the audio chapter that starts each topic.
# The audio is the short version of every section. "partial" sections are mostly not in the audio.
SECTION_TAGS = [
    ("Loop and stream mechanics", [("loop", "Loop mechanics"), ("models", "Models")], False),
    ("Cost numbers", [("batch", "Reflex 4:"), ("cache", "Reflex 6:")], True),
    ("Config, Claude Code, MCP", [("config", "Configuration"), ("MCP", "MCP")], False),
    ("Platforms and pinning", [("platforms", "Platforms")], False),
    ("Errors, evals, security", [("errors", "Reflex 11:")], True),
    ("New in the 7 Dec blueprint", [("new topics", "New in the seven")], False),
    ("The standard wrong answers", [("", "The standard wrong answers")], False),
    ("Last 20 minutes of the exam", [("", "The last twenty minutes")], False),
]
# The two opening lines of the sheet, and the audio chapter for each.
INTRO_TAGS = [("70 items", "The exam in numbers"), ("Marks", "Where the marks are")]

CSS = """
@page { size: A4; margin: 10mm 11mm 11mm 11mm; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family: "Segoe UI", Calibri, Arial, sans-serif; font-size: 9.3pt; line-height: 1.28; color: #111; margin: 0; }
h1 { font-size: 14.5pt; margin: 0 0 3pt; padding-bottom: 3pt; border-bottom: 1.4pt solid #111; }
.legend { font-size: 8.3pt; color: #222; border: 0.6pt solid #999; background: #f1f1f1; padding: 3pt 6pt; margin: 4pt 0 5pt; }
p { margin: 2pt 0; text-wrap: pretty; }
h2 { font-size: 10.6pt; margin: 8pt 0 3pt; padding: 2pt 6pt; background: #e4e8ee; border-left: 3pt solid #1b3a6b;
     display: flex; justify-content: space-between; align-items: baseline; gap: 8pt; break-after: avoid; }
.tags { font-size: 8pt; font-weight: 600; color: #1b3a6b; white-space: nowrap; }
.tag { font-size: 8pt; font-weight: 600; color: #1b3a6b; white-space: nowrap; margin-right: 5pt; }
table { width: 100%; border-collapse: collapse; font-size: 8.7pt; margin: 2pt 0 4pt; }
th, td { border: 0.5pt solid #888; padding: 2.2pt 4.5pt; vertical-align: top; text-align: left; }
th { background: #d9dee6; font-size: 8.3pt; }
td.num { text-align: center; font-weight: 700; white-space: nowrap; }
td.pick { background: #eaf4ea; }
td.not { background: #f8ecec; }
tr { break-inside: avoid; }
ul { margin: 1pt 0 2pt; padding-left: 11pt; }
li { margin: 1.4pt 0; }
code { font-family: Consolas, "Cascadia Mono", monospace; font-size: 8.4pt; background: #ececec; padding: 0 2pt; border-radius: 2pt; }
.t { display: block; font-size: 7.4pt; font-weight: 600; color: #1b3a6b; margin-top: 1pt; }
"""


# ---------------------------------------------------------------- audio times

def read_chapters(path: Path) -> list[tuple[str, str]]:
    chapters = []
    for line in path.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^(\d\d:\d\d)\s+(.+)$", line.strip())
        if match:
            chapters.append((match.group(1), match.group(2)))
    return chapters


def time_of(chapters: list[tuple[str, str]], prefix: str) -> str:
    for stamp, title in chapters:
        if title.startswith(prefix):
            return stamp
    raise SystemExit(f"No audio chapter starts with {prefix!r}. Build the audio again.")


# ---------------------------------------------------------------- markdown subset

def inline(text: str) -> str:
    """Bold, italic, and code spans. Everything else is escaped."""
    spans: list[str] = []

    def stash(match: re.Match) -> str:
        spans.append(match.group(1))
        return f"\x00{len(spans) - 1}\x00"

    text = re.sub(r"`([^`]+)`", stash, text)
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", text)
    return re.sub(r"\x00(\d+)\x00", lambda m: "<code>" + html.escape(spans[int(m.group(1))], quote=False) + "</code>", text)


def split_row(row: str) -> list[str]:
    return [cell.strip() for cell in row.strip().strip("|").split("|")]


def render_table(rows: list[str], chapters: list[tuple[str, str]]) -> str:
    header = split_row(rows[0])
    body = [split_row(r) for r in rows[2:]]  # rows[1] is the --- line
    roles = ["num" if h == "#" else "pick" if h == "Pick this" else "not" if h == "Not this" else "" for h in header]
    out = ["<table><tr>" + "".join(f"<th>{inline(h)}</th>" for h in header) + "</tr>"]
    for cells in body:
        html_cells = []
        skip = 0
        for index, cell in enumerate(cells):
            if skip:
                skip -= 1
                continue
            role = roles[index] if index < len(roles) else ""
            content = inline(cell)
            span = ""
            if role == "num" and re.fullmatch(r"\d+b?", cell):
                number = int(re.match(r"\d+", cell).group())
                content += '<span class="t">&#9654;&nbsp;%s</span>' % time_of(chapters, "Reflex %d:" % number)
            if index == 1 and len(cells) == 4 and not cells[2] and not cells[3]:
                span, skip = ' colspan="3"', 2  # a note row: let the text use the full width
            html_cells.append(f'<td class="{role}"{span}>{content}</td>' if role else f"<td{span}>{content}</td>")
        out.append("<tr>" + "".join(html_cells) + "</tr>")
    return "\n".join(out) + "</table>"


def tag(stamp: str, label: str = "") -> str:
    return f"&#9654;&nbsp;{stamp}" + (f"&nbsp;{html.escape(label)}" if label else "")


def render_heading(text: str, chapters: list[tuple[str, str]]) -> str:
    tags = ""
    for start, items, partial in SECTION_TAGS:
        if text.startswith(start):
            parts = [tag(time_of(chapters, prefix), label) for label, prefix in items]
            if partial:
                parts.append("the rest is not in the audio: read it yourself")
            tags = " &middot; ".join(parts)
    return f"<h2><span>{inline(text)}</span><span class=\"tags\">{tags}</span></h2>"


def render(md: str, chapters: list[tuple[str, str]], audio_name: str) -> str:
    lines = md.splitlines()
    out: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
        elif line.startswith("# "):
            out.append(f"<h1>{inline(line[2:].strip())}</h1>")
            out.append('<div class="legend"><strong>&#9654;&nbsp;mm:ss</strong> is where the audio covers the topic '
                       f"(<code>{html.escape(audio_name)}</code>). The audio is the short version, so this sheet has more. "
                       "Study sheet only: do not take it to the exam desk.</div>")
            i += 1
        elif line.startswith("## "):
            out.append(render_heading(line[3:].strip(), chapters))
            i += 1
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(lines[i])
                i += 1
            out.append(render_table(rows, chapters))
        elif line.startswith("- "):
            items: list[str] = []
            while i < len(lines) and (lines[i].startswith("- ") or (lines[i].startswith("  ") and items and lines[i].strip())):
                if lines[i].startswith("- "):
                    items.append(lines[i][2:].strip())
                else:
                    items[-1] += "\n" + lines[i].strip()
                i += 1
            out.append("<ul>" + "".join("<li>" + "<br>".join(inline(x) for x in item.split("\n")) + "</li>" for item in items) + "</ul>")
        else:
            para = []
            while i < len(lines) and lines[i].strip() and not lines[i].startswith(("#", "|", "- ")):
                text = inline(lines[i].strip())
                for start, chapter in INTRO_TAGS:
                    if lines[i].startswith(start):
                        text = f'<span class="tag">{tag(time_of(chapters, chapter))}</span>' + text
                para.append(text)
                i += 1
            out.append("<p>" + "<br>".join(para) + "</p>")
    return "\n".join(out)


# ---------------------------------------------------------------- printing

def find_browser() -> str:
    candidates = [
        shutil.which("msedge"), shutil.which("chrome"),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        "/usr/bin/google-chrome", "/usr/bin/chromium",
    ]
    for candidate in candidates:
        if candidate and Path(candidate).exists():
            return candidate
    raise SystemExit("Install Microsoft Edge or Google Chrome. The script prints the PDF with it.")


def wait_for_file(path: Path, seconds: float = 30.0) -> None:
    """The browser can exit before the PDF is complete. Wait until the file stops growing."""
    deadline = time.time() + seconds
    last = -1
    while time.time() < deadline:
        size = path.stat().st_size if path.exists() else 0
        if size > 0 and size == last:
            return
        last = size
        time.sleep(0.5)


def print_to_pdf(page: str, out: Path, keep_html: Path | None = None) -> None:
    """Print an HTML page to a PDF with the browser. Other tools in this folder use it too."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as work:
        html_path = keep_html or Path(work) / "page.html"
        html_path.write_text(page, encoding="utf-8")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.unlink(missing_ok=True)
        subprocess.run(
            [find_browser(), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
             f"--user-data-dir={Path(work) / 'profile'}", f"--print-to-pdf={out.resolve()}", html_path.resolve().as_uri()],
            check=True, capture_output=True, timeout=120,
        )
        wait_for_file(out)
    if not out.exists():
        raise SystemExit("The browser did not write the PDF.")


def main() -> int:
    ap = argparse.ArgumentParser(description="Print cheatsheet.md as an A4 PDF with the audio times.")
    ap.add_argument("--sheet", type=Path, default=STUDY / "cheatsheet.md")
    ap.add_argument("--chapters", type=Path, default=STUDY / "audio" / "ccdv-f-cheatsheet-pt-en.chapters.txt")
    ap.add_argument("--out", type=Path, default=STUDY / "cheatsheet-print.pdf")
    ap.add_argument("--html", type=Path, help="also keep the HTML here")
    args = ap.parse_args()

    chapters = read_chapters(args.chapters)
    if not chapters:
        raise SystemExit(f"No chapters found in {args.chapters}")
    body = render(args.sheet.read_text(encoding="utf-8"), chapters, args.chapters.name.replace(".chapters.txt", ".mp3"))
    page = f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>CCDV-F cheat sheet</title><style>{CSS}</style></head><body>{body}</body></html>'

    print_to_pdf(page, args.out, args.html)
    print(f"wrote {args.out} ({args.out.stat().st_size / 1e3:.0f} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
