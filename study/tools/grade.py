#!/usr/bin/env python3
"""Grade an answer string against an exam key and report weighted readiness.

Example:
  python -I grade.py --key diagnostic-1.key.json --answers "1B 2AC 3D 4BE" [--json report.json]
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blueprint import DOMAINS, SKILLS  # noqa: E402


def parse_answers(text: str) -> dict:
    parts = re.split(r"(\d+)", text.replace(",", " ").replace(";", " "))
    out = {}
    for i in range(1, len(parts) - 1, 2):
        n = int(parts[i])
        letters = sorted(set(re.findall(r"[A-Ea-e]", parts[i + 1])))
        out[n] = [x.upper() for x in letters]
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--key", required=True)
    ap.add_argument("--answers", required=True)
    ap.add_argument("--json", default="")
    ap.add_argument("--no-explain", action="store_true")
    args = ap.parse_args()

    with open(args.key, encoding="utf-8") as fh:
        key = json.load(fh)
    given = parse_answers(args.answers)

    rows, dom, skill = [], {}, {}
    strict_total = partial_total = 0.0
    for item in key["items"]:
        n = item["n"]
        mine = given.get(n, [])
        right = item["answer"]
        ok = mine == right
        if item["type"] == "multi":
            good = len(set(mine) & set(right))
            bad = len(set(mine) - set(right))
            part = max(0.0, (good - bad) / len(right))
        else:
            part = 1.0 if ok else 0.0
        strict_total += 1.0 if ok else 0.0
        partial_total += part
        d = dom.setdefault(item["domain"], [0, 0])
        d[0] += 1 if ok else 0
        d[1] += 1
        s = skill.setdefault(item["skill"], [0, 0])
        s[0] += 1 if ok else 0
        s[1] += 1
        rows.append((item, mine, ok))

    n_items = len(key["items"])
    print(f"# Result: {key['name']}")
    print()
    print(f"Raw (strict, no partial credit): {int(strict_total)}/{n_items} = {100 * strict_total / n_items:.0f}%")
    print(f"Answered: {len([n for n in given if 1 <= n <= n_items])}/{n_items}")
    print()
    print("| Domain | Exam weight | Items | Correct | Accuracy |")
    print("| --- | ---: | ---: | ---: | ---: |")
    wsum = 0.0
    wacc = 0.0
    for d in sorted(DOMAINS):
        name, w = DOMAINS[d]
        c, t = dom.get(d, [0, 0])
        acc = (100 * c / t) if t else None
        if t:
            wsum += w
            wacc += w * c / t
        print(f"| {d}. {name} | {w}% | {t} | {c} | {'-' if acc is None else f'{acc:.0f}%'} |")
    weighted = 100 * wacc / wsum if wsum else 0.0
    print()
    print(f"**Exam-weighted accuracy** (domains sampled, weighted by official weights): **{weighted:.0f}%**")
    band = ("GREEN: on track" if weighted >= 80 else "AMBER: borderline, fix gaps" if weighted >= 70
            else "RED: at risk, study the weak domains first")
    print(f"Readiness band: **{band}** (rule of thumb only; the real cut is a scaled 720/1000, not a fixed percent)")
    print()
    print("| Skill | Weight | Correct/Items |")
    print("| --- | ---: | ---: |")
    for s in sorted(skill, key=lambda k: tuple(int(x) for x in k.split("."))):
        c, t = skill[s]
        print(f"| {s} {SKILLS[s][0]} | {SKILLS[s][1]}% | {c}/{t} |")
    if not args.no_explain:
        print()
        print("## Misses")
        for item, mine, ok in rows:
            if ok:
                continue
            print()
            print(f"**{item['n']}.** [{item['skill']} {SKILLS[item['skill']][0]}] you: {''.join(mine) or '—'}; "
                  f"correct: {''.join(item['answer'])}  (id {item['id']}, {item['source']})")
            print(f"- Why: {item['why']}")
            for letter in mine:
                if letter in item["why_not"]:
                    print(f"- Why {letter} is wrong: {item['why_not'][letter]}")
            if item.get("trap"):
                print(f"- Trap: {item['trap']}")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump({
                "name": key["name"], "strict": strict_total, "n": n_items, "weighted": weighted,
                "domains": {str(k): v for k, v in dom.items()}, "skills": skill,
                "misses": [it["id"] for it, _, ok in rows if not ok],
            }, fh, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
