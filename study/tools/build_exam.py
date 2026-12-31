#!/usr/bin/env python3
"""Build a blueprint-weighted practice exam from study/questions/*.json.

Writes two files:
  <out-dir>/<name>.md        questions only (what the learner reads)
  <key-dir>/<name>.key.json  answer key with explanations (keep it away from the learner)

Example:
  python -I build_exam.py --root <repo> --out-dir <repo>/study/exams --key-dir <scratch> \
      --name diagnostic-1 --n 25 --seed 11
"""
import argparse
import glob
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blueprint import DOMAINS, EXAM_ITEMS, EXAM_MINUTES, SKILLS, domain_of  # noqa: E402


def largest_remainder(weights: dict, n: int) -> dict:
    total = sum(weights.values())
    raw = {k: v * n / total for k, v in weights.items()}
    base = {k: int(x) for k, x in raw.items()}
    left = n - sum(base.values())
    order = sorted(raw, key=lambda k: raw[k] - base[k], reverse=True)
    for k in order[:left]:
        base[k] += 1
    return base


def skill_quotas(wanted: dict, n: int) -> dict:
    """Domain totals first, then split inside each domain, so skill rounding never moves items between domains."""
    domains = {}
    for s, w in wanted.items():
        domains[domain_of(s)] = domains.get(domain_of(s), 0) + w
    out = {}
    for d, k in largest_remainder({d: round(w, 2) for d, w in sorted(domains.items())}, n).items():
        out.update(largest_remainder({s: w for s, w in wanted.items() if domain_of(s) == d}, k))
    return out


def load_bank(root: str, only: str = "") -> list:
    bank = []
    keep = set(only.split(",")) if only else None
    for path in sorted(glob.glob(os.path.join(root, "study", "questions", "*.json"))):
        if keep is not None and os.path.splitext(os.path.basename(path))[0] not in keep:
            continue
        with open(path, encoding="utf-8") as fh:
            bank.extend(json.load(fh))
    return bank


def shuffle_question(q: dict, rng: random.Random) -> dict:
    letters = sorted(q["options"])
    order = letters[:]
    rng.shuffle(order)
    new_letters = letters
    mapping = {old: new for old, new in zip(order, new_letters)}  # old letter -> new letter
    options = {mapping[old]: q["options"][old] for old in letters}
    answer = sorted(mapping[a] for a in q["answer"])
    why_not = {mapping[k]: v for k, v in q.get("why_not", {}).items() if k in mapping}
    out = dict(q)
    out.update(options=dict(sorted(options.items())), answer=answer, why_not=dict(sorted(why_not.items())))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--key-dir", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--n", type=int, default=25)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--minutes", type=int, default=0, help="suggested time; default = n * 120/70 rounded")
    ap.add_argument("--exclude", nargs="*", default=[], help="key files whose question ids must not repeat")
    ap.add_argument("--skills", default="", help="comma list: only these skills (weights renormalised)")
    ap.add_argument("--files", default="", help="comma list of question files (without .json) to draw from; makes an exam reproducible")
    args = ap.parse_args()

    rng = random.Random(args.seed)
    bank = load_bank(args.root, args.files)
    used = set()
    for path in args.exclude:
        with open(path, encoding="utf-8") as fh:
            used.update(item["id"] for item in json.load(fh)["items"])
    pool = [q for q in bank if q["id"] not in used]

    wanted = {s: w for s, (_, w) in SKILLS.items()}
    if args.skills:
        keep = set(args.skills.split(","))
        wanted = {s: w for s, w in wanted.items() if s in keep}
    targets = skill_quotas(wanted, args.n)

    by_skill = {}
    for q in pool:
        by_skill.setdefault(q["skill"], []).append(q)
    for lst in by_skill.values():
        rng.shuffle(lst)

    chosen, missing = [], 0
    for skill, k in sorted(targets.items(), key=lambda kv: -kv[1]):
        avail = by_skill.get(skill, [])
        # prefer a mix of single and multi, and different source modules
        avail.sort(key=lambda q: (q["source"].split()[0] if q.get("source") else "", rng.random()))
        picked = avail[:k]
        by_skill[skill] = avail[k:]
        chosen.extend(picked)
        missing += k - len(picked)
    # fill any gap from the same domain, then from anywhere
    if missing:
        chosen_ids = {q["id"] for q in chosen}
        leftovers = [q for lst in by_skill.values() for q in lst if q["id"] not in chosen_ids]
        rng.shuffle(leftovers)
        chosen.extend(leftovers[:missing])

    rng.shuffle(chosen)
    items = [shuffle_question(q, rng) for q in chosen]

    minutes = args.minutes or round(len(items) * EXAM_MINUTES / EXAM_ITEMS)
    multi = sum(1 for q in items if q["type"] == "multi")
    lines = [
        f"# {args.name} — CCDV-F practice exam",
        "",
        f"**{len(items)} questions · suggested time {minutes} minutes · closed book (no notes, no docs, no AI).**",
        "",
        "How to answer: reply in the chat with one token per question, for example `1B 2AC 3D 4BE ...`.",
        f"{multi} items are multiple-response: the stem says how many answers to pick. Answer every item.",
        f"Pace: about {EXAM_MINUTES / EXAM_ITEMS:.1f} minutes per question (the real exam is {EXAM_ITEMS} items in {EXAM_MINUTES} minutes). Flag hard items, return later.",
        "",
        "---",
        "",
    ]
    for i, q in enumerate(items, 1):
        lines.append(f"**{i}.** {q['stem']}")
        lines.append("")
        for letter, text in q["options"].items():
            lines.append(f"- **{letter}.** {text}")
        lines.append("")
    os.makedirs(args.out_dir, exist_ok=True)
    os.makedirs(args.key_dir, exist_ok=True)
    with open(os.path.join(args.out_dir, f"{args.name}.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    key = {"name": args.name, "seed": args.seed, "items": []}
    for i, q in enumerate(items, 1):
        key["items"].append({
            "n": i, "id": q["id"], "skill": q["skill"], "domain": domain_of(q["skill"]),
            "type": q["type"], "select": q["select"], "answer": q["answer"], "options": q["options"],
            "why": q["why"], "why_not": q.get("why_not", {}), "source": q.get("source", ""), "trap": q.get("trap", ""),
        })
    with open(os.path.join(args.key_dir, f"{args.name}.key.json"), "w", encoding="utf-8") as fh:
        json.dump(key, fh, ensure_ascii=False, indent=1)

    dom = {}
    for q in items:
        dom[domain_of(q["skill"])] = dom.get(domain_of(q["skill"]), 0) + 1
    print(f"built {args.name}: {len(items)} items ({multi} multi); by domain:",
          {f"{d}:{DOMAINS[d][0][:12]}": c for d, c in sorted(dom.items())})
    if missing:
        print(f"note: {missing} slot(s) filled from other skills (bank too small for the weights)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
