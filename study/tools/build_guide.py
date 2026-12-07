#!/usr/bin/env python3
"""Assemble the cram guides from study/digests/*.md, grouped by blueprint skill.

Writes:
  study/cram-guide.md        full guide (every tagged line)
  study/cram-guide-stars.md  fast path (star lines, all decision rules, starred traps and names)

Each digest bullet or table row carries a skill tag such as [2.3] and optionally a star.
Domains are written in descending exam weight. Untagged lines go to an appendix of the full guide.
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blueprint import DOMAINS, SCORED_ITEMS, SKILLS, domain_of  # noqa: E402

K = SCORED_ITEMS / 100  # expected scored items = weight * K

TAG = re.compile(r"\[(\d\.\d)\]")
SECTION_KIND = [
    ("must", "must-know"),
    ("decision", "decision"),
    ("trap", "trap"),
    ("names", "names"),
    ("checkpoint", "checkpoint"),
    ("hedged", "hedged"),
    ("model-dependent", "hedged"),
]

BREATH = {
    2: "A fifth of the exam. Know the Messages API loop, `stop_reason`, streaming events (`message_delta` carries the stop reason, "
       "`message_stop` ends the message), caching, batch vs real time, API error classes and which ones to retry, the Files API, "
       "config layers (CLAUDE.md, settings.json), version pinning, and how first-party, Bedrock and Vertex differ.",
    5: "Tokens, context window, sampling, thinking and effort. Choose the tier by eval, and plan for behavior change across releases. "
       "Caching is the main cost lever: read the `usage` block to find the dominant cost, then place the breakpoints.",
    1: "Workflow when the path is known; agent when the model must choose the path. Subagents isolate context. "
       "Hooks give deterministic control. Know the loop, memory scope, human-in-the-loop, and managed vs self-hosted.",
    6: "Fix format with examples and schemas, not more words. Keep context lean: prune tool output, compact, isolate. "
       "Ground answers in supplied documents, cite them, and allow \"not found\". "
       "Treat model output as untrusted: validate, parse defensively, check `stop_reason`.",
    8: "Tool descriptions are the selection mechanism. Shape each result to the minimum the model needs and return structured errors. "
       "Pick the lightest mechanism: built-in, custom tool, Skill, or MCP server (reuse across apps). Know stdio vs HTTP transport and MCP scope.",
    7: "Prompt wording is not a control. Enforce with removed capability, scoped credentials, hooks, and human sign-off. "
       "Untrusted content stays apart from instructions. Keys stay server-side, one per environment and workspace, and get rotated.",
    3: "8% of the exam, up from 3%. Know the permission modes, the CLAUDE.md hierarchy and precedence, settings.json scopes, headless mode, "
       "and which mechanism fits a team workflow: Skill, plugin, Rules file, hook, subagent, or slash command.",
    4: "10% of the exam, up from 3%. Write the eval before the feature: golden set, code checks, a judge calibrated on human labels, "
       "regression tests. Name the failure mode from a trace, then find where it starts: integration layer or model output.",
}


def kind_of(heading: str) -> str:
    h = heading.lower()
    for key, kind in SECTION_KIND:
        if key in h:
            return kind
    return "other"


FORCE_MUST = {"swe-foundations.md", "api-facts.md"}


def parse_digest(path: str):
    items = []
    section = ""
    table_header = None
    buf = None
    base = os.path.basename(path)
    for raw in open(path, encoding="utf-8").read().splitlines():
        line = raw.rstrip()
        if line.startswith("## "):
            section = kind_of(line[3:])
            if section == "other" and base in FORCE_MUST:
                section = "must-know"
            buf = None
            table_header = None
            continue
        if line.startswith("# "):
            continue
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if set("".join(cells)) <= set("-: "):
                continue
            if table_header is None:
                table_header = cells
                continue
            is_dec = section == "decision"
            text = " | ".join(cells) if is_dec else " → ".join(c for c in cells if c)
            items.append({"kind": section, "tags": TAG.findall(text), "text": text, "cells": cells,
                          "star": "★" in text, "file": base, "row": is_dec})
            continue
        table_header = None
        if line.startswith("- "):
            buf = {"kind": section, "text": line[2:].strip(), "file": os.path.basename(path), "row": False}
            items.append(buf)
        elif line.startswith("  ") and buf is not None and line.strip():
            buf["text"] += " " + line.strip()
        elif not line.strip():
            buf = None
    for it in items:
        if "tags" not in it:
            it["tags"] = TAG.findall(it["text"])
            it["star"] = "★" in it["text"]
    return items


def clean(text: str) -> str:
    text = TAG.sub("", text).replace("★", "").strip()
    text = re.sub(r"^\s*[:\-–]\s*", "", text)
    return re.sub(r"\s{2,}", " ", text)


def render(by_skill, untagged, stars_only: bool) -> list:
    out = []
    if stars_only:
        out.append("# CCDV-F fast path (★ lines only, heaviest domains first)\n")
        out.append("This is the short version of `cram-guide.md`. It keeps every ★ rule, every decision rule, and the "
                   "starred traps and names. Read it top to bottom once. Then drill with `trainer.html`.\n")
    else:
        out.append("# CCDV-F cram guide (grouped by exam skill, heaviest domains first)\n")
        out.append("Generated from the digests in `study/digests/`. ★ = very likely to be tested. "
                   "Course screen IDs (S12) and digest file names point to the source. "
                   "If time is short, read `cram-guide-stars.md` instead.\n")
    out.append("| Domain | Weight | ≈ scored items (of %d) |\n| --- | ---: | ---: |" % SCORED_ITEMS)
    for d in sorted(DOMAINS, key=lambda k: (-DOMAINS[k][1], k)):
        out.append(f"| {d}. {DOMAINS[d][0]} | {DOMAINS[d][1]:g}% | {DOMAINS[d][1] * K:.1f} |")
    out.append("")
    out.append("Source: Anthropic Exam Guide v1.1, effective 7 Dec 2026. The guide publishes domain weights only. "
               "Each skill below shows an equal share of its domain weight, as an estimate.\n")

    for d in sorted(DOMAINS, key=lambda k: (-DOMAINS[k][1], k)):
        name, w = DOMAINS[d]
        out.append(f"\n---\n\n## Domain {d}: {name} — {w:g}% (≈ {w * K:.1f} items)\n")
        out.append(f"**In one breath:** {BREATH.get(d, '')}\n")
        for s in sorted(k for k in SKILLS if domain_of(k) == d):
            sname, sw = SKILLS[s]
            items = by_skill[s]
            must = [i for i in items if i["kind"] == "must-know" and i["star"]]
            also = [i for i in items if i["kind"] == "must-know" and not i["star"]]
            dec = [i for i in items if i["kind"] == "decision"]
            trap = [i for i in items if i["kind"] == "trap"]
            names = [i for i in items if i["kind"] == "names"]
            other = [i for i in items if i["kind"] in ("checkpoint", "hedged", "other")]
            if stars_only:
                also, other = [], []
                trap = [i for i in trap if i["star"]]
                names = [i for i in names if i["star"]]
            if not (must or also or dec or trap or names or other):
                if not stars_only:
                    out.append(f"\n### {s} {sname} — {sw:g}% (≈ {sw * K:.1f} items)\n")
                    out.append("_No digest lines are tagged to this skill._\n")
                continue
            out.append(f"\n### {s} {sname} — {sw:g}% (≈ {sw * K:.1f} items)\n")

            def bullets(title, group, show_star=False):
                if not group:
                    return
                out.append(f"**{title}**\n")
                for i in group:
                    extra = f" _(also {', '.join(i['also'])})_" if i.get("also") else ""
                    mark = "★ " if (show_star and i["star"]) else ""
                    out.append(f"- {mark}{clean(i['text'])}{extra} `[{i['file'][:-3]}]`")
                out.append("")

            bullets("★ Must know", must)
            bullets("Also know", also)
            if dec:
                out.append("**Decision rules (scenario → choice)**\n")
                out.append("| Scenario signal | Choose | Do NOT choose | Why | Src |")
                out.append("| --- | --- | --- | --- | --- |")
                for i in dec:
                    cells = [clean(c) for c in i["cells"]]
                    cells = (cells + ["", "", "", ""])[:4]
                    out.append("| " + " | ".join(c.replace("|", "/") for c in cells) + f" | `{i['file'][:-3]}` |")
                out.append("")
            bullets("Traps", trap, show_star=not stars_only)
            bullets("Names, numbers, exact strings", names, show_star=not stars_only)
            bullets("Course checkpoints and hedged claims", other)

    if untagged and not stars_only:
        out.append("\n---\n\n## Appendix: lines without a skill tag\n")
        cur = None
        for i in untagged:
            key = (i["file"], i["kind"])
            if key != cur:
                out.append(f"\n**{i['file'][:-3]} · {i['kind']}**\n")
                cur = key
            out.append(f"- {clean(i['text'])}")
    return out


def main() -> int:
    root = sys.argv[1]
    files = sorted(glob.glob(os.path.join(root, "study", "digests", "*.md")))
    allitems = []
    for f in files:
        allitems.extend(parse_digest(f))

    by_skill = {s: [] for s in SKILLS}
    untagged = []
    for it in allitems:
        tags = [t for t in it["tags"] if t in SKILLS]
        if tags:
            it["also"] = tags[1:]
            by_skill[tags[0]].append(it)
        else:
            untagged.append(it)

    for name, stars in (("cram-guide.md", False), ("cram-guide-stars.md", True)):
        lines = render(by_skill, untagged, stars)
        path = os.path.join(root, "study", name)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
        words = sum(len(x.split()) for x in lines)
        print(f"wrote {path}: ~{words} words")
    print("digests:", [os.path.basename(f) for f in files])
    print("tagged lines per skill:", {k: len(v) for k, v in sorted(by_skill.items(), key=lambda kv: tuple(int(x) for x in kv[0].split('.')))})
    print("untagged lines:", len(untagged))
    return 0


if __name__ == "__main__":
    sys.exit(main())
