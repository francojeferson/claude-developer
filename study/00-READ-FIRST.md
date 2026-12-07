# CCDV-F study pack — read this first

This pack teaches the exam in the order of its marks, then tests you.
It follows **Exam Guide v1.1, effective 7 Dec 2026**. The first version of this pack used the July 2026 blueprint (v1.0, 53 items). That blueprint no longer applies.
The must-know path takes about 90 minutes of reading. The rest is practice.

## 1. The exam on one screen

| Item | Value |
| --- | --- |
| Exam | Claude Certified Developer – Foundations (CCDV-F) |
| Items | **70**: 60 scored, 10 unscored. Unscored items are not marked. Multiple choice and multiple response. **Each item states how many answers to pick.** |
| Time | 120 minutes (about **1.7 minutes per item**) |
| Pass | Scaled **720 of 1,000** (range 100–1,000) |
| What decides pass or fail | The **total** scaled score. Domain percentages on your report are information only. |
| Blank answers | v1.1 does not say. Answer every item. |
| Format rules | Proctored. No notes, books, study materials, phones, watches, smart glasses, or headphones. |
| Blueprint | Exam Guide v1.1: 8 domains, 24 skills, weights for domains only. See `blueprint.md`. |
| Retakes | Wait 14 days after a first fail, 30 after a second, 90 after a third. Four attempts in 12 months. $125 each. |
| Validity | 12 months. Renewal is a free, non-proctored assessment. |
| Non-disclosure | You accept an NDA before the exam. Do not share exam content afterwards, with anyone or any AI. |

Source: Anthropic's own Exam Guide v1.1 (PDF on the Skilljar CDN). See `blueprint.md` and `ATTRIBUTION.md`.
No partial credit is documented for multiple-response items. Treat one wrong pick as a lost item.

## 2. Where the marks are

| Domain | Weight | ≈ scored items | How much study time |
| --- | ---: | ---: | --- |
| 2. Applications and Integration | **20%** | 12.0 | Most. API mechanics, config, and error handling. |
| 1. Agents and Workflows | 17% | 10.2 | A lot |
| 6. Prompt and Context Engineering | 15% | 9.0 | A lot. It has a new skill: grounding and citations. |
| 5. Model Selection and Optimization | 12% | 7.2 | Medium to a lot. Caching and cost diagnosis. |
| 4. Eval, Testing, and Debugging | 10% | 6.0 | **Medium. It was 2.6% in v1.0.** |
| 8. Tools and MCP | 10% | 6.0 | Medium |
| 3. Claude Code | 8% | 4.8 | **Medium. It was 3.1% in v1.0.** |
| 7. Security and Safety | 8% | 4.8 | Medium. Short, sharp questions. |

Three facts decide your plan:

1. Domains 2, 1, 6 and 5 hold **64%** of the marks.
2. Claude Code and Evals now hold **18%** together. Old advice to skip them is wrong.
3. Requirements, life cycle, REST, JSON, async, and git are no longer skills. They survive only inside 2.1 and 2.3. `digests/swe-foundations.md` stays for reference. Read it last.

## 3. How the questions are written

1. Read the first sentence. It names one constraint: cost, latency, reliability, security, or maintainability.
2. The right answer **changes the structure of the system**. Wrong answers tune a parameter, add a bigger model, add retries, or ask the model nicely.
3. "Must", "never", "guarantee" mean **code, a hook, a permission, or a removed capability**. "Ask", "instruct", "remind" mean a prompt. A prompt is not enforcement.
4. Count how many answers the item wants before you read the options.
5. In select-two or select-three items, judge every option on its own.
6. If the stem shows a trace, error body, or `usage` block, read it first. Name the mechanic: `stop_reason`? cache prefix? error class? tool description?
7. Suspect any option that says: increase `max_tokens`, raise temperature, use a larger model, add a prompt line, retry, or swallow the exception.
8. Pace: first pass about 85 minutes. Flag anything over two minutes. Keep the last 30 minutes to re-read every multiple-response item.

## 4. Your plan

| Step | Time | What to do | File |
| --- | --- | --- | --- |
| 1 | 10 min | Read this page and skim the blueprint. | `blueprint.md` |
| 2 | 45 min | **Diagnostic.** Open the trainer, choose **Timed exam**, and take 25 questions closed book. It reports domain and skill gaps. | `trainer.html` |
| 3 | 15 min | Read the gap report. It tells you where to spend the next three hours. | `trainer.html` |
| 4 | 75 min | **Fast path.** Read the ★ guide top to bottom. Domains come in weight order: 2 → 1 → 6 → 5 → 4 → 8 → 3 → 7. | `cram-guide-stars.md` |
| 5 | 90 min | **Weak-skill deep dive.** Read the full guide only for the skills the gap report names. Then drill those skills in study mode (instant explanations). | `cram-guide.md`, `trainer.html` |
| 6 | 20 min | Break. Eat. Walk. | |
| 7 | 2 hours | **Full mock.** In the trainer, choose Timed exam with 70 questions. It sets 120 minutes and weights the domains like the exam. | `trainer.html` |
| 8 | 45 min | Fix the misses. Re-read the cheat sheet. | `cheatsheet.md` |
| 9 | Evening | Read the cheat sheet twice. Check your ID, room, and PC. Sleep. | `cheatsheet.md` |

**Short on time (about 4 hours)?** Do steps 1, 2, 3, 4, 7 (stop the mock at question 35), and 9. Skip step 5 except for the two weakest skills.

An independent practice site also exists (not by Anthropic; its questions come from MIT-licensed community banks): `https://claude-code-certification-free-trai.vercel.app/exams`. I have **not** checked whether it follows v1.1. Its CCDV-F mock had 53 questions, and the real exam now has 70. Use it as extra practice, not as the main mock.

`exams/diagnostic-1.md` was built for the v1.0 weights. Prefer the trainer for a diagnostic now.

## 5. What is in this folder

| File | Purpose |
| --- | --- |
| `00-READ-FIRST.md` | This page |
| `blueprint.md` | Official domains, the 24 skills, what changed from v1.0, and the three v1.1 sample items |
| `cram-guide-stars.md` | **Fast path** (about 14,000 words): ★ rules, all decision rules, starred traps, grouped by exam skill |
| `cram-guide.md` | Full guide (about 26,000 words): every rule grouped by exam skill. Use it for depth. |
| `cheatsheet.md` | One page for the last hour. It has a section on what is new in v1.1. |
| `cheatsheet-print.pdf` | The cheat sheet as a 2-page A4 PDF to print. It shows where the audio covers each topic. |
| `cram-best-of-4p.pdf` | The best of the cram guide in 4 A4 pages: decision rules, must-know facts, and traps. Each skill gets space in proportion to its share of the domain weight. |
| `cram-best-of-8p.pdf` | The same in 8 pages. It keeps 410 of the 501 best lines. |
| `audio/` | Bilingual audio (pt-BR then en-US): the cheat sheet (38 minutes) and a recall drill (24 minutes). **Re-recorded on 7 Dec 2026 for Exam Guide v1.1.** The life-cycle part is gone, and a chapter covers the six new topics. `audio/archive-v1.0/` holds the old English-only version. It states the v1.0 facts (53 items), so do not use it. |
| `digests/` | One digest per course module, API facts, an engineering refresher, and `new-*.md` digests for the v1.1 skills that the course covers thinly |
| `questions/` | The question bank (JSON). Each question cites its course screen, an API file, or an outside source. |
| `questions/retired/` | Questions on skills that v1.1 dropped (requirements, life cycle, refactoring, websockets). They are not in the trainer or the exams. |
| `exams/diagnostic-1.md` | The first test, built for v1.0. Use the trainer instead (answers are not in this file). |
| `trainer.html` | Offline quiz app. Double-click to open. Study mode, timed exam, progress. |
| `tools/` | Scripts that build the guide, trainer, exams, audio (`build_audio.py`), and print PDFs. `blueprint.py` holds the weights. |
| `ATTRIBUTION.md` | Sources and licences |

## 6. Exam-day checklist (from the official guide)

- Bring a valid, unexpired, government photo ID. **The name must match your registration exactly.**
- Online exam (OnVUE): stay in view of the webcam for the whole session. Clear the desk. No phone, watch, smart glasses, headphones, notes, or second monitor.
- Close every app before check-in, including the Claude desktop app. Run the system test again on the exam PC.
- Check-in takes longer than you expect. Start early. Eat first.
- You can cancel or reschedule an online exam up to one hour before it, and a test-center exam up to 48 hours before. A later change forfeits the fee.
- If you blank on an item: pick the best option, flag it, move on. A later item often jogs the answer.

## 7. Honest limits of this pack

- Weights and format come from Anthropic's Exam Guide v1.1, which I read on 7 Dec 2026. The guide gives **no weight per skill**. The skill shares in this pack are equal splits of each domain weight.
- The questions are **original**: written from your course, the API reference, and the docs pages named in each question's `basis`. They are not live exam items. The live exam is under NDA.
- Domain 4 (golden sets, failure-mode names) and skill 6.4 (grounding and citations) come mostly from outside the course. The course does not use some of the guide's terms.
- The questions with `source: OUTSIDE` were checked by an independent pass against the live docs on 7 Dec 2026. I fixed what it found. The docs and the course disagree on one point: the course says plan mode blocks shell commands, and the docs say it can run read-only ones. The pack words that item so it holds under both.
- The readiness band is a rule of thumb. The real cut score is a scaled 720, not a fixed percent. Aim for **80% or more** on realistic practice.
- The guide says no single course is required. The course says that model facts change quickly. Digests flag the hedged claims.
