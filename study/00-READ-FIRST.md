# CCDV-F in one day — read this first

Your exam is on **3 Dec 2026**. This pack teaches the exam in the order of its marks, then tests you.
The must-know path takes about 90 minutes of reading. The rest is practice.

## 1. The exam on one screen

| Item | Value |
| --- | --- |
| Exam | Claude Certified Developer – Foundations (CCDV-F) |
| Items | 53, multiple choice and multiple response. **Each item states how many answers to pick.** |
| Time | 120 minutes (about 2.2 minutes per item) |
| Pass | Scaled **720 of 1,000** (range 100–1,000) |
| What decides pass or fail | The **total** scaled score. Domain percentages on your report are information only. |
| Blank answers | Score zero. Answer everything. |
| Format rules | Closed book. No notes, no docs, no AI tools. |
| Blueprint for your date | July 2026 blueprint (guide v1.0, document v1.1). The 7 Dec 2026 changes (70 items, new weights) **do not apply to you**. |
| Non-disclosure | You accept an NDA before the exam. Do not share exam content afterwards, with anyone or any AI. |

Source: the official Exam Guide (copy in the MIT-licensed repo `Amey-Thakur/CLAUDE-CERTIFICATIONS`). See `ATTRIBUTION.md`.
No partial credit is documented for multiple-response items. Treat one wrong pick as a lost item.

## 2. Where the marks are

| Domain | Weight | ≈ items | How much study time |
| --- | ---: | ---: | --- |
| 2. Applications and Integration | **33.1%** | 17.5 | Most. This is a third of the exam. |
| 5. Model Selection and Optimization | 16.8% | 8.9 | A lot |
| 1. Agents and Workflows | 14.7% | 7.8 | A lot |
| 6. Prompt and Context Engineering | 11.0% | 5.8 | Medium |
| 8. Tools and MCPs | 10.6% | 5.6 | Medium |
| 7. Security and Safety | 8.1% | 4.3 | Medium. Short, sharp questions. |
| 3. Claude Code | 3.1% | 1.6 | Little. Do not over-study it. |
| 4. Eval, Testing, and Debugging | 2.6% | 1.4 | Little |

Three facts decide your plan:

1. Domains 2, 5 and 1 hold **64.6%** of the marks.
2. Claude Code and Evals hold **5.7%** together. They feel familiar, so people over-study them.
3. About **20%** is general engineering (REST, JSON, async, git, requirements, life cycle, SDK over REST). The course covers it thinly. See `digests/swe-foundations.md`.

## 3. How the questions are written

1. Read the first sentence. It names one constraint: cost, latency, reliability, security, or maintainability.
2. The right answer **changes the structure of the system**. Wrong answers tune a parameter, add a bigger model, add retries, or ask the model nicely.
3. "Must", "never", "guarantee" mean **code, a hook, a permission, or a removed capability**. "Ask", "instruct", "remind" mean a prompt. A prompt is not enforcement.
4. Count how many answers the item wants before you read the options.
5. In select-two or select-three items, judge every option on its own.
6. If the stem shows a trace, error body, or `usage` block, read it first. Name the mechanic: `stop_reason`? cache prefix? error class? tool description?
7. Suspect any option that says: increase `max_tokens`, raise temperature, use a larger model, add a prompt line, retry, or swallow the exception.
8. Pace: first pass about 65 minutes. Flag anything over three minutes. Use the last 20 minutes to re-read every multiple-response item.

## 4. Your plan for today

| Step | Time | What to do | File |
| --- | --- | --- | --- |
| 1 | 10 min | Read this page and skim the blueprint. | `blueprint.md` |
| 2 | 45 min | **Diagnostic.** Answer 25 questions, closed book. Send me the answer string. I grade it and give you a gap report. | `exams/diagnostic-1.md` |
| 3 | 15 min | Read the gap report. It tells you where to spend the next three hours. | (chat) |
| 4 | 75 min | **Fast path.** Read the ★ guide top to bottom. Domains come in weight order: 2 → 5 → 1 → 6 → 8 → 7 → 3 → 4. | `cram-guide-stars.md` |
| 5 | 90 min | **Weak-skill deep dive.** Read the full guide only for the skills the gap report names. Then drill those skills in study mode (instant explanations). | `cram-guide.md`, `trainer.html` |
| 6 | 20 min | Break. Eat. Walk. | |
| 7 | 2 hours | **Full mock** on the practice site: 53 questions, 120 minutes, closed book. Paste me the score and domain table. | practice site (see below) |
| 8 | 45 min | Fix the misses. Re-read the cheat sheet. | `cheatsheet.md` |
| 9 | Evening | Read the cheat sheet twice. Check your ID, room, and PC. Sleep. | `cheatsheet.md` |

**Short on time (about 4 hours)?** Do steps 1, 2, 3, 4, 7 (stop the mock at question 26), and 9. Skip step 5 except for the two weakest skills.

Free full simulation (independent project, not by Anthropic; its questions come from MIT-licensed community banks):
`https://claude-code-certification-free-trai.vercel.app/exams` → choose **CCDV-F** (53 questions, 120 minutes).
Its study page links every exam skill to the official docs: `.../study/ccdv-f`.
Use the site for step 7 so that its questions stay fresh. My questions cover step 2 and step 5.

## 5. What is in this folder

| File | Purpose |
| --- | --- |
| `00-READ-FIRST.md` | This page |
| `blueprint.md` | Official skills, weights, and item style |
| `cram-guide-stars.md` | **Fast path** (about 12,000 words): ★ rules, all decision rules, starred traps, grouped by exam skill |
| `cram-guide.md` | Full guide (about 22,000 words): every rule grouped by exam skill. Use it for depth. |
| `cheatsheet.md` | One page for the last hour |
| `cheatsheet-print.pdf` | The cheat sheet as a 2-page A4 PDF to print. It shows where the audio covers each topic. |
| `cram-best-of-4p.pdf` | The best of the cram guide in 4 A4 pages: decision rules, must-know facts, and traps. Each skill gets space in proportion to its exam weight. |
| `cram-best-of-8p.pdf` | The same in 8 pages. It keeps nearly the whole ★ fast path (106 of 107 decision rules, 29 of 29 traps). |
| `audio/ccdv-f-cheatsheet-pt-en.mp3` | **The cheat sheet as bilingual audio** (32 minutes). Each paragraph comes first in Portuguese, then in English. Long pauses and chapter markers. Script: `audio/cheatsheet-script.pt-en.txt`. Time index: `audio/ccdv-f-cheatsheet-pt-en.chapters.txt`. |
| `audio/ccdv-f-recall-drill-pt-en.mp3` | Optional recall drill (20 minutes). A question, a silent pause for your answer, then the answer. Portuguese first, then English. |
| `audio/ccdv-f-cheatsheet.mp3` | The first version: English only, 8.5 minutes, Windows voice. Script: `audio/cheatsheet-script.txt`. |
| `digests/` | One digest per course module, plus API facts and engineering refresher |
| `questions/` | The question bank (JSON). Each question cites its course screen or API file. |
| `exams/diagnostic-1.md` | The first test (answers are not in this file) |
| `trainer.html` | Offline quiz app. Double-click to open. Study mode, timed exam, progress. |
| `tools/` | Scripts that build the guide, trainer, exams, audio (`build_audio.py`), and print PDFs (`build_cheatsheet_pdf.py`, `build_cram_pdf.py`). |
| `ATTRIBUTION.md` | Sources and licences |

## 6. Exam-day checklist (from the official guide)

- Bring a valid, unexpired, government photo ID. **The name must match your registration exactly.**
- Online exam (OnVUE): stay in view of the webcam for the whole session. Clear the desk. No phone, watch, headphones, notes, or second monitor.
- Close every app before check-in, including the Claude desktop app. Run the system test again on the exam PC.
- Check-in takes longer than you expect. Start early. Plan for about 135 minutes of seat time. Eat first.
- You can cancel or reschedule an online exam up to one hour before it. A later change forfeits the fee.
- If you blank on an item: pick the best option, flag it, move on. A later item often jogs the answer.

## 7. Honest limits of this pack

- Weights and format come from a copy of the official exam guide. I could not check Anthropic's own site.
- The questions are **original**: written from your course and the API reference. They are not live exam items. The live exam is under NDA.
- The readiness band is a rule of thumb. The real cut score is a scaled 720, not a fixed percent. Aim for **80% or more** on realistic practice.
- The course says that model facts change quickly. If the course and the current docs disagree, the exam most likely follows the course wording. Digests flag the hedged claims.
