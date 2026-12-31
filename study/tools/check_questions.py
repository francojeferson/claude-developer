#!/usr/bin/env python3
"""Validate study/questions/*.json against the schema and the course text.

Usage: python -I check_questions.py <repo_root> [files...]
Questions with source "API <file>" need the claude-api skill files. The newest copy in the temp folder is used;
load the skill once if there is none, or set CLAUDE_API_SKILL_DIR. Re-check after each skill update: the quotes can drift.
Exit code 1 if any hard error is found.
"""
import glob
import json
import os
import re
import sys
import tempfile
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blueprint import SKILLS as _BLUEPRINT  # noqa: E402

SKILLS = set(_BLUEPRINT)
MODULE_FILES = {
    "M1": "modules/01-mso-foundations/content.md",
    "M2": "modules/02-production-grade-prompting-agents-tool-use/content.md",
    "M3": "modules/03-claude-code-mcp-integration/content.md",
    "M4": "modules/04-production-engineering-evals-security/content.md",
    "M5": "modules/05-accelerators-ip-contribution/content.md",
}
REQUIRED = ["id", "skill", "type", "select", "stem", "options", "answer", "why", "why_not", "source", "trap"]
_SKILL_DIRS = glob.glob(os.path.join(tempfile.gettempdir(), "claude", "bundled-skills", "*", "*", "claude-api"))
API_BASE = os.environ.get("CLAUDE_API_SKILL_DIR") or max(_SKILL_DIRS, key=os.path.getmtime, default="")
_api_cache = {}


def api_text(rel: str):
    if rel not in _api_cache:
        path = os.path.join(API_BASE, rel)
        try:
            with open(path, encoding="utf-8") as fh:
                _api_cache[rel] = norm(fh.read())
        except OSError:
            _api_cache[rel] = None
    return _api_cache[rel]
# The trainer and build_exam.py shuffle the options, so a letter in an explanation points at the wrong one.
LETTER_REF = re.compile(r"\([A-E]\)|\b[Oo]ptions? [A-E]\b|\b[A-E] and [A-E]\b|\b[B-E] (?:is|are)\b")
BAD_OPTION = re.compile(r"all of the above|none of the above|both [a-e] and [a-e]\b|\b[a-e] and [a-e]\b(?! \w)", re.I)


def norm(text: str) -> str:
    table = {"’": "'", "‘": "'", "“": '"', "”": '"', "–": "-", "—": "-", " ": " "}
    for k, v in table.items():
        text = text.replace(k, v)
    text = re.sub(r"[*`_]", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip().lower()


def main() -> int:
    root = sys.argv[1]
    files = sys.argv[2:] or sorted(glob.glob(os.path.join(root, "study", "questions", "*.json")))
    corpus = {}
    for key, rel in MODULE_FILES.items():
        with open(os.path.join(root, rel), encoding="utf-8") as fh:
            corpus[key] = norm(fh.read())

    hard_errors = 0
    warnings = 0
    all_letters = Counter()
    per_skill = Counter()
    total = 0

    for path in files:
        name = os.path.basename(path)
        try:
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
        except Exception as exc:  # noqa: BLE001
            print(f"[ERROR] {name}: invalid JSON: {exc}")
            hard_errors += 1
            continue
        if not isinstance(data, list):
            print(f"[ERROR] {name}: top level must be a list")
            hard_errors += 1
            continue

        letters = Counter()
        longest_correct = 0
        singles = 0
        multis = 0
        scenario = 0
        ids = set()
        for q in data:
            total += 1
            qid = q.get("id", "?")
            errs, warns = [], []
            for key in REQUIRED:
                if key not in q:
                    errs.append(f"missing key {key}")
            if errs:
                print(f"[ERROR] {name} {qid}: " + "; ".join(errs))
                hard_errors += len(errs)
                continue
            if qid in ids:
                errs.append("duplicate id")
            ids.add(qid)
            if q["skill"] not in SKILLS:
                errs.append(f"unknown skill {q['skill']}")
            opts = q["options"]
            ans = q["answer"]
            if q["type"] == "single":
                singles += 1
                if q["select"] != 1 or len(ans) != 1:
                    errs.append("single must have select=1 and one answer")
                if sorted(opts) != list("ABCD"):
                    errs.append("single must have options A-D")
            elif q["type"] == "multi":
                multis += 1
                if q["select"] not in (2, 3) or len(ans) != q["select"]:
                    errs.append("multi select/answer mismatch")
                if sorted(opts) != list("ABCDE"):
                    errs.append("multi must have options A-E")
                if not re.search(r"select (two|three|2|3)", q["stem"], re.I):
                    warns.append("multi stem lacks 'Select TWO/THREE'")
            else:
                errs.append("type must be single or multi")
            if not set(ans) <= set(opts):
                errs.append("answer letter not in options")
            for letter in ans:
                letters[letter] += 1
                all_letters[letter] += 1
            if q["type"] == "single" and ans and ans[0] in opts:
                lens = {k: len(v) for k, v in opts.items()}
                if lens[ans[0]] == max(lens.values()):
                    longest_correct += 1
            for k, v in opts.items():
                if BAD_OPTION.search(v):
                    warns.append(f"option {k} looks cross-referencing or all/none")
            for text in [q["why"], *q["why_not"].values()]:
                if LETTER_REF.search(text):
                    errs.append("explanation cites an option letter, but options are shuffled")
            missing_why = [k for k in opts if k not in ans and k not in q["why_not"]]
            if missing_why:
                warns.append(f"why_not missing for {','.join(missing_why)}")
            parts = q["source"].split(None, 1) if q["source"] else [""]
            src = parts[0]
            if src == "OUTSIDE":
                basis = q.get("basis", "")
                if len(basis) < 15:
                    errs.append("OUTSIDE question needs a basis of at least 15 chars")
            elif src == "API":
                rel = parts[1].strip() if len(parts) > 1 else ""
                body = api_text(rel)
                if body is None:
                    errs.append(f"API source file not found: {rel}")
                else:
                    ev = norm(q.get("evidence", ""))
                    if len(ev) < 25:
                        errs.append("evidence too short or missing")
                    elif ev not in body:
                        errs.append("evidence NOT found verbatim in API file")
                    if len(q.get("evidence", "")) > 260:
                        warns.append("evidence longer than 260 chars")
            elif src in corpus:
                ev = norm(q.get("evidence", ""))
                if len(ev) < 25:
                    errs.append("evidence too short or missing")
                elif ev not in corpus[src]:
                    errs.append("evidence NOT found verbatim in course text")
                if len(q.get("evidence", "")) > 260:
                    warns.append("evidence longer than 260 chars")
            else:
                errs.append(f"bad source {q['source']}")
            if len(q["stem"].split()) > 110:
                warns.append("stem longer than 110 words")
            if len(re.findall(r"[.?!]", q["stem"])) >= 2 or "scenario" in q["stem"].lower():
                scenario += 1
            per_skill[q["skill"]] += 1
            if errs:
                print(f"[ERROR] {name} {qid}: " + "; ".join(errs))
                hard_errors += len(errs)
            if warns:
                print(f"[warn ] {name} {qid}: " + "; ".join(warns))
                warnings += len(warns)

        n = len(data)
        pct_long = (100 * longest_correct / singles) if singles else 0
        dist = ", ".join(f"{k}:{letters[k]}" for k in "ABCDE")
        print(f"[ok   ] {name}: {n} questions ({singles} single, {multis} multi); correct letters {dist}; "
              f"correct-is-longest {pct_long:.0f}% of singles")

    print()
    print(f"TOTAL questions: {total}; hard errors: {hard_errors}; warnings: {warnings}")
    print("Correct-letter distribution:", dict(sorted(all_letters.items())))
    print("Per skill:", dict(sorted(per_skill.items(), key=lambda kv: tuple(int(x) for x in kv[0].split(".")))))
    return 1 if hard_errors else 0


if __name__ == "__main__":
    sys.exit(main())
