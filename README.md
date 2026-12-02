# Claude Certified Developer – Foundations: course extracts

Local, greppable copy of the **Claude Certified Developer - Foundations Prep Course** (Anthropic Academy on Skilljar), modules 1–5, saved for quick consultation while studying.

- **Source:** https://anthropic-partners.skilljar.com/path/claude-certified-developer-foundations
- **Scraped:** 2026-12-01, signed in as the account holder (the lesson content itself requires a Skilljar login)
- **Rights:** course content © Anthropic. Personal study copy — don't redistribute. Product specifics in the course (model IDs, beta headers, limits) change quickly; the course itself says to verify them against current Anthropic docs.

## Modules

| # | Module | Full lesson content | Public overview | Time | Format |
| --- | --- | --- | --- | --- | --- |
| 1 | MSO Foundations | [content.md](modules/01-mso-foundations/content.md) | [overview](modules/01-mso-foundations/overview.md) | 57 min | 9 screens · 2 checkpoints |
| 2 | Production-Grade Prompting, Agents & Tool Use | [content.md](modules/02-production-grade-prompting-agents-tool-use/content.md) | [overview](modules/02-production-grade-prompting-agents-tool-use/overview.md) | 209 min | 29 screens · 8 checkpoints · 2 cumulative tasks |
| 3 | Claude Code, MCP & Integration | [content.md](modules/03-claude-code-mcp-integration/content.md) | [overview](modules/03-claude-code-mcp-integration/overview.md) | 142 min | 22 screens · 6 checkpoints · 2 cumulative tasks |
| 4 | Production Engineering, Evals & Security | [content.md](modules/04-production-engineering-evals-security/content.md) | [overview](modules/04-production-engineering-evals-security/overview.md) | 211 min | 23 screens · 6 checkpoints · 2 cumulative tasks |
| 5 | Accelerators & IP Contribution | [content.md](modules/05-accelerators-ip-contribution/content.md) | [overview](modules/05-accelerators-ip-contribution/overview.md) | 155 min | 25 screens · 7 checkpoints · 2 cumulative tasks |

Course-level description, objectives and prerequisites: [course-overview.md](course-overview.md).

## Layout

```
course-overview.md                         course description + module table (public page)
modules/NN-<slug>/overview.md              module landing page: summary + learning objectives (public)
modules/NN-<slug>/content.md               full lesson content, every screen, in course order
raw/public-overview.json                   raw scrape of the public path/module pages
raw/NN-<slug>.interaction-data.json        machine-readable answer keys + feedback messages per module
```

Each `content.md` starts with front matter (source URLs, scrape date), a contents list that mirrors the course's own sidebar, then `## NN · <section>` → `### Sxx — <screen>` sections.

## Reading the exercises

Checkpoints, exercises and quizzes are rendered **with their answer keys**:

- `✅` marks the correct option; `> **Why:**` is the rationale, and a nested *Why correct* / *Why not* line explains each option when the course gives per-option feedback.
- `> **Answer: …**` / `> **Answer:** …` give the expected response for match exercises; the options of drag-and-drop and assemble exercises are listed with `✅` on the correct piece.
- `> **Model answer**` blocks hold the reference solution for the free-text tasks (the learner writes an answer, reveals the model answer and grades themselves); the "Answer box" line above each one shows the placeholder text of the input box.
- A collapsed `<details>` block under each interactive screen holds the feedback messages the course shows learners (e.g. the explanation for "all correct" vs. "try again").

The course only reveals these keys after you answer; they were read from the module's embedded script data.

## How this was extracted (in case the course changes and you need to re-scrape)

1. The path page and the five module landing pages are public (`raw/public-overview.json`).
2. Each module's lesson is a SCORM package: one self-contained single-page HTML app (`/content/wp/<org>/<id>/Developer_M<n>_vF2.html`), reached via course page → lesson page → `/view/wp/scorm/<courseId>/<scormId>` wrapper. All screens are in the DOM; the quizzes and exercises are built at runtime from JS constants such as `S06_QS`, `S09_OPTS`, `HOTSPOT_S07`, `TRACE_S15`, `MCQ` and `S10_GROUPS`.
3. The modules were loaded in sandboxed iframes on a neutral page (no SCORM API in the parent chain and an in-memory storage stub, so no learner progress is written), the DOM was converted to Markdown, and the constants were read from the iframe's JS realm for the answer keys. Feedback messages come from the `fb(...)` calls in each module's script.

## Known quirks

- Flip cards, tabs, click-to-expand panels, hotspots and trace steps are flattened; all hidden faces/panels are included.
- Each module's last "Module Complete" screen also shows a Module 1–5 roadmap, omitted here.
- The public duration (front matter `duration`) and the sum of the per-screen times (`format`) do not match exactly (for example Module 1: 57 vs 59 minutes, Module 5: 155 vs 139); both are shown as published.
- Some answer keys are not stored as data in the course script (for example the correct choice in Module 3 Checkpoints 1, 2 and 4 is hard-coded in the grading code); those were read from the grading code.
- Code in the Module 2 model answers was pasted from a word processor with mixed tabs and spaces; indentation was normalised to 4-column tab stops.
- The audio cheat-sheet that accompanies some courses is not part of this extract.
