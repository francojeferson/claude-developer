# CCDV-F exam blueprint (Exam Guide v1.1, effective 7 Dec 2026)

Source: Anthropic, **Claude Certified Developer – Foundations Exam Guide**, version 1.1, "Effective December 7, 2026". Its document control lists v1.0 (July 2026) and v1.1 (December 2026: "Revised objectives, descriptions, and sample items").
Anthropic hosts the PDF on its Skilljar CDN: `https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946771/Claude_Certified_Developer_-_Foundations_Exam_Guide_Updated_Dec_7.pdf`. The PDF is not copied into this repo.
The earlier pack used a second-hand copy of v1.0. Its weights and its three sample items no longer apply.

## Exam facts

| Item | Value |
| --- | --- |
| Code | CCDV-F |
| Items | 70, of which **60 are scored** and 10 are unscored. Unscored items are not identified. Each item states how many answers to select. |
| Time | 120 minutes. That is about 1.7 minutes per item. |
| Pass mark | **720** on a scaled range of 100–1,000 |
| Pass or fail rule | Based on the **total** scaled score only. The report also shows percent correct by domain, for information. |
| Scoring model | Criterion-referenced (fixed standard, not graded against other candidates) |
| Blank items | Not stated in v1.1. Treat a blank as wrong and answer every item. |
| Prohibited | Notes, books, study materials, phones, smart watches, smart glasses, headphones, a second monitor. You accept an NDA before the exam. |
| Fee and validity | $125 USD. The credential is valid for 12 months. Renewal is a free, non-proctored assessment. |
| Retakes | Wait 14 days after the first failed attempt, 30 after the second, 90 after the third. Maximum four attempts in a rolling 12 months. |

## Domains (official weights)

Expected scored items = weight × 60 (an estimate, not an Anthropic figure).

| Domain | Weight | ≈ scored items |
| --- | ---: | ---: |
| 1. Agents and Workflows | 17% | 10.2 |
| 2. Applications and Integration | 20% | 12.0 |
| 3. Claude Code | 8% | 4.8 |
| 4. Eval, Testing, and Debugging | 10% | 6.0 |
| 5. Model Selection and Optimization | 12% | 7.2 |
| 6. Prompt and Context Engineering | 15% | 9.0 |
| 7. Security and Safety | 8% | 4.8 |
| 8. Tools and MCP | 10% | 6.0 |

## Skills (24)

The guide lists 24 skills and gives **no weight per skill**. The IDs are this pack's own numbering, in the order of the guide. `tools/blueprint.py` splits each domain weight equally across its skills, only to size the practice exams and the cram PDFs.

| ID | Skill | What the guide says it covers |
| --- | --- | --- |
| 1.1 | Architecture and Runtime Selection | Workflow or agent for the business requirements, error tolerance and audit constraints; orchestrator and subagent split; self-hosted harness or managed sandboxed runtime |
| 1.2 | Agent SDK Construction and Hooks | Build and correct Agent SDK agent definitions, custom loops and harnesses, and hook configurations so required actions run deterministically |
| 1.3 | Agent Pattern Diagnosis | Read a trace of a misbehaving agent and name the missing pattern: loop termination, subagent isolation, memory, context-window management |
| 2.1 | Messages API Mechanics | Message structure, tool use, streaming, vision, thinking, prompt caching, structured output, stop reasons; realtime or batch |
| 2.2 | Application Boundary and Surface Behavior | How Claude reads instructions on each surface; what content crosses the application boundary; schema and session decisions |
| 2.3 | Configuration and SDLC Integration | CLAUDE.md, settings.json, model version pinning, prompt versioning, plugin dependencies, CI integration; effect of a change on each environment |
| 2.4 | Integration Resilience | Failing integration code and error output: streaming events and terminal-event semantics; retry and fallback that respect Anthropic's error classes (rate limit, overloaded, invalid request, timeout); Files API ingestion |
| 3.1 | Claude Code Operation | CLI, desktop, IDE, web and mobile surfaces; sessions; CLAUDE.md hierarchy and precedence; settings.json; permission modes; headless and streaming modes; built-in commands |
| 3.2 | Claude Code Customization and Extension | Choose Skill, plugin, Rules file, hook, subagent or slash command for a team workflow; author and package it for distribution |
| 4.1 | Evaluation Design | Evals that measure a stated quality goal: LLM-as-judge calibrated on human labels, golden sets, regression tests, behavioral checks, defensible metrics |
| 4.2 | Failure-Mode Diagnosis | From a trace, name the failure (hallucination, refusal, under-acting, context loss, format drift, inconsistent output); integration layer or model output; fix the cause |
| 5.1 | Generation Mechanics and Model Options | Tokens, context windows, sampling, non-determinism; adaptive thinking and effort levels |
| 5.2 | Model Tier Selection and Release Planning | Tier by quality, latency and cost against binding constraints; plan for behavior change across releases with regression evals |
| 5.3 | Cost Diagnosis and Optimization | Find the dominant cost driver in usage data; prompt caching (single, layered, rolling breakpoints), batch, token budgets; quantify the impact |
| 6.1 | Context Management for Long-Running Sessions | Context bloat and drift: compaction, tool-output pruning, subagent isolation, when to start a fresh session |
| 6.2 | Prompt Revision | Close a gap that regression evals exposed: instruction clarity, system vs user placement, zero/single/multi-shot, output constraints, input sanitization |
| 6.3 | Structured Output and Defensive Parsing | Structured outputs with strict schema validation, response validation, defensive parsing of free-text fallbacks |
| 6.4 | Grounding and Source Citation | Ground answers in supplied documents, cite them, return "not found"; full context or retrieval, by corpus size, cost and freshness |
| 7.1 | Prompt Injection and Jailbreak Defense | Exposure of an agent that reads untrusted content; layered mitigations that stop leakage and unintended actions without breaking the agent |
| 7.2 | Deterministic Guardrails and Least Privilege | Guardrail layering, least privilege, hooks as enforcement, so destructive actions cannot run even under adversarial instruction |
| 7.3 | API Key and Credential Handling | Server-side proxy, not client embedding; workspace-scoped vs admin keys; environment separation; rotation; access monitoring |
| 8.1 | Tool Design and Response Shaping | Function schema, a description that drives correct calls, minimal and actionable results, error handling, execution side, approval pattern, tool-set assembly |
| 8.2 | MCP Server Development and Integration | Build, deploy and integrate an MCP server: resources, tools, prompts; stdio or HTTP transport; authentication |
| 8.3 | Capability Mechanism Selection | Built-in tools, custom tools, Skills or MCP: where the capability lives, who maintains it, how Claude finds and calls it |

## What changed since v1.0 (July 2026)

| Domain | v1.0 | v1.1 |
| --- | ---: | ---: |
| Applications and Integration | 33.1% | 20% |
| Agents and Workflows | 14.7% | 17% |
| Prompt and Context Engineering | 11.0% | 15% |
| Model Selection and Optimization | 16.8% | 12% |
| Eval, Testing, and Debugging | 2.6% | 10% |
| Tools and MCP | 10.6% | 10% |
| Claude Code | 3.1% | 8% |
| Security and Safety | 8.1% | 8% |

- **New skills:** 6.4 Grounding and Source Citation, 2.4 Integration Resilience, 4.2 Failure-Mode Diagnosis, 3.2 Claude Code Customization and Extension.
- **Dropped as skills:** Understanding Requirements, Systems Life Cycle, Software Engineering Foundations (REST, JSON, async, git, refactoring), Technical Fundamentals (websockets). Some of this survives inside 2.3 (CI, version control) and 2.1 (SDK over REST). The questions that no longer fit sit in `questions/retired/`.
- **Pace:** the exam has 17 more items in the same 120 minutes.
- The course (`modules/`) is unchanged on its public page. The new guide's Domain 4 and Domain 6 name topics that the course covers thinly, for example golden sets, the failure-mode names, and grounding with citations. The digests `new-d3.md`, `new-d4.md`, `new-d6.md` and `new-mx.md` add them, with the docs page named on each line.

## Official sample items in v1.1 (style anchor)

1. A streaming support app ends long answers mid-sentence with no error. The handler treats the first `content_block_stop` as the end and never reads the stop reason → **treat `message_stop` as terminal and read the stop reason from `message_delta`**. Not: more output tokens, no streaming, retry on short answers.
2. A single cache breakpoint after the user's question gives almost no cache reads. A long system prompt and tools come first, then a policy document that changes a few times a day → **two breakpoints, one after the system prompt and tools, one after the policy document**. Not: a longer lifetime, a smaller tier, a shorter prompt.
3. A tool described only as "Looks up an order." gets customer names in place of `order_id` → **rewrite the description** (what the identifier is, an example, ask when missing) **and return a structured error that names the expected format**. Not: a system-prompt line, forcing the tool call, a second lookup-by-name tool.

## How the items are written (rules for any practice question)

- Scenario first. The first sentence usually states **one constraint**: cost, latency, reliability, security, or maintainability.
- The correct option **changes the structure of the system**. Distractors tune a parameter, add a bigger model, add retries, or ask the model nicely.
- Distractors are plausible quick fixes. In real exams the difference is often **one word** ("guarantees" vs "usually").
- Multiple-response items say "Select TWO" or "Select THREE". The stem states the number.
- Wrong-answer patterns to distrust when the problem is correctness, cost, format, or security:
  `increase max_tokens` · `raise temperature` · `use a larger model` · `add an instruction to the prompt` · `retry` · `try/except that swallows the error`.
- Wording checks: "must", "never", "guarantee" point to **code, hooks, or removed capability**. "Ask", "instruct", "remind" point to a prompt, which is **not enforcement**.

## Course module → blueprint

| Module | Main skills it feeds |
| --- | --- |
| M1 MSO Foundations | 5.1, 5.2, 2.1 (sync / stream / async / batch) |
| M2 Prompting, Agents, Tool Use | 6.2, 6.3, 5.1 (thinking), 8.1, 2.1 (streaming, multimodal, batch), 6.1, 1.1–1.3 |
| M3 Claude Code, MCP, Integration | 3.1, 3.2, 2.2, 2.3, 8.2, 8.3, 7.2 (hooks), 7.3 |
| M4 Production Engineering, Evals, Security | 4.1, 4.2, 2.4 (retries and errors), 5.2, 5.3, 7.1, 7.2 |
| M5 Accelerators, IP, Platforms | 2.3 (pinning, platforms), 5.2 (release planning), 7.2 (boundaries) |
| Not in the course | 6.4 Grounding and Source Citation (see `digests/new-d6.md`) |
