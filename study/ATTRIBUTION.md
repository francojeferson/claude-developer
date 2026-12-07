# Attribution and licences

This `study/` folder is a **personal study pack**. Do not redistribute it.

| Source | How it is used here | Licence or status |
| --- | --- | --- |
| Claude Certified Developer – Foundations Prep Course (extracts in `modules/`) | Basis for the digests and for questions M1–M5. Each question cites a course screen and a verbatim quote. | © Anthropic. Personal study copy. |
| Official **Exam Guide** for CCDV-F, v1.1, effective 7 Dec 2026 (document control: v1.0 July 2026, v1.1 December 2026) | Exam facts, domain weights, the 24 skills, and the three official sample items. Read on 7 Dec 2026 from the PDF that Anthropic hosts on its Skilljar CDN (link in `blueprint.md`). The PDF is **not** copied here. | © Anthropic. |
| `Amey-Thakur/CLAUDE-CERTIFICATIONS`, folder `developer-foundations/` | The first version of this pack read a copy of the v1.0 guide there (53 items, v1.0 weights). **Superseded** by the v1.1 guide above. | MIT |
| Claude API reference files (Claude Code `claude-api` skill) | Basis for `digests/api-facts.md` and the `api-*` questions. Each such question cites a file and a verbatim quote. | Anthropic documentation. |
| `Amey-Thakur/CLAUDE-CERTIFICATIONS` | Cheat-sheet ideas ("standard wrong answers"), format cross-check. No text copied. | MIT |
| `preporato/claude-certification-guide` | Cross-check of exam traps. No text copied. | MIT |
| Independent practice site (`claude-code-certification-free-trai.vercel.app`) | Optional extra practice. Not checked against v1.1 (its CCDV-F mock had 53 questions). Its questions are adapted from the two MIT repos above. | Independent project, not affiliated with Anthropic. |
| Anthropic documentation pages (platform.claude.com and code.claude.com): Citations, Search results, Reduce hallucinations, Prompting best practices, Prompt caching, Authentication, API keys, Admin API keys, Workspaces, Usage and Cost API, Develop tests, Define tools, Handle tool calls, Claude Code overview, headless, memory, Agent SDK permissions and subagents | Basis for the questions with `source: OUTSIDE` (skills 3.1, 4.1, 4.2, 6.4, 7.3, 8.1, 1.2) and for the `new-*.md` digests. Each question names its page in `basis`. Read on 7 Dec 2026 by the agents that wrote them. | Anthropic documentation. |
| First-hand pass reports and prep blogs | Style notes: wording traps, production-incident scenarios, "enforce, do not ask". | Unverified third-party opinion. |

## What is original

All questions in `questions/` were written for this pack from the sources above.
They are **not** live exam items. The live exam is covered by a non-disclosure agreement.
The integrity check in `tools/check_questions.py` confirms that each course-based question quotes the course text word for word.
