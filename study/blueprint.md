# CCDV-F exam blueprint (the exam on 3 Dec 2026)

Source: the official **Claude Certified Developer – Foundations Exam Guide** (document v1.1, Nov 2026; blueprint unchanged since v1.0, Jul 2026).
A copy of the guide sits in the open-source repo `Amey-Thakur/CLAUDE-CERTIFICATIONS` (MIT licence), folder `developer-foundations/`.
Anthropic does not publish the guide on a public page, so treat it as "official, but second-hand".

## Exam facts

| Item | Value |
| --- | --- |
| Code | CCDV-F |
| Items | 53 (multiple choice and multiple response; **each item states how many answers to select**) |
| Time | 120 minutes (about 135 minutes seat time) |
| Pass mark | **720** on a scaled range of 100–1,000 |
| Pass or fail rule | Based on the **total** scaled score only. Domain percentages on the report are for information. |
| Scoring model | Criterion-referenced (fixed standard, not graded against other candidates) |
| Unanswered item | Scores zero. Answer everything. |
| Closed book | No notes, no docs, no AI tools |
| Content after 7 Dec 2026 | Changes (70 items, 60 scored, flatter weights). **Not your exam.** |

## Domains and skills (v1.0 weights)

Expected items = weight × 53 (an estimate, not an Anthropic figure).

| ID | Skill | Weight | ≈ items | What the official guide says it covers |
| --- | --- | ---: | ---: | --- |
| **1** | **Agents and Workflows** | **14.7%** | **7.8** | |
| 1.1 | Agent Architecture | 4.5% | 2.4 | Workflow vs agent decision criteria; manager/supervisor hierarchies; role of subagents |
| 1.2 | Agent Construction with Claude | 5.3% | 2.8 | Claude Agent SDK; custom loops and harnesses; self-hosted vs Anthropic-hosted (managed) agents; hooks for deterministic actions |
| 1.3 | Agent Patterns and Frameworks | 4.9% | 2.6 | Tool-use loops, subagents, memory, context-window management; frameworks (Strands, LangGraph, PydanticAI) |
| **2** | **Applications and Integration** | **33.1%** | **17.5** | |
| 2.1 | Understanding Requirements | 3.4% | 1.8 | Business requirements → functional and infrastructure requirements → solution architecture |
| 2.2 | Systems Life Cycle | 2.8% | 1.5 | Develop, implement, operate, maintain IT systems; life-cycle frameworks |
| 2.3 | Claude API Mechanics | 6.8% | 3.6 | Messages, tools, streaming, vision, thinking, caching, third-party vendors, data access patterns, batch API, realtime vs batch |
| 2.4 | Software Engineering Foundations | 7.4% | 3.9 | REST, JSON, async programming, version control, SDLC integration, code review, refactoring |
| 2.5 | Claude Application Design | 8.6% | 4.6 | How Claude reads instructions across surfaces (Claude Code, Desktop, claude.ai, API, SDKs); content boundaries; schema design; session hygiene; plugin management |
| 2.6 | Configuration Management | 4.1% | 2.2 | CLAUDE.md, settings.json, model version pinning, prompt versioning, plugin dependencies |
| **3** | **Claude Code** | **3.1%** | **1.6** | |
| 3.1 | Claude Code Operation | 3.1% | 1.6 | Rules, Skills, Commands, Agents, Agent Memory; sessions; slash commands; headless and streaming mode; auto mode; CLAUDE.md hierarchy; repo init; settings.json |
| **4** | **Eval, Testing, and Debugging** | **2.6%** | **1.4** | |
| 4.1 | Debugging and Error Handling | 2.6% | 1.4 | Identify error types; choose recovery strategy; trace analysis; isolate integration-layer faults from model-output faults |
| **5** | **Model Selection and Optimization** | **16.8%** | **8.9** | |
| 5.1 | LLM Fundamentals | 5.2% | 2.8 | Tokens, context windows, sampling, non-determinism, next-token generation; fast mode, extended thinking, adaptive thinking, effort; zero/one/multi-shot |
| 5.2 | Technical Fundamentals | 6.1% | 3.2 | SDKs that wrap REST APIs; websockets; basic engineering practice |
| 5.3 | Model Selection and Tradeoffs | 2.7% | 1.4 | Opus vs Sonnet vs Haiku; quality/latency/cost; behaviour changes across model releases |
| 5.4 | Cost and Token Management | 2.8% | 1.5 | Token tracking; cost modelling; prompt caching and cache checkpoints |
| **6** | **Prompt and Context Engineering** | **11.0%** | **5.8** | |
| 6.1 | Context Engineering | 3.8% | 2.0 | Context window management; prevent drift and bloat (prune tool output, compaction); isolate context with subagents |
| 6.2 | Prompt Engineering | 4.6% | 2.4 | Clear instructions; few-shot; system vs user placement; output constraints; iterate; input sanitisation |
| 6.3 | Output Handling | 2.6% | 1.4 | Structured output; response validation; defensive parsing; distrust of confident output |
| **7** | **Security and Safety** | **8.1%** | **4.3** | |
| 7.1 | AI Application Security | 3.2% | 1.7 | Prompt injection and jailbreak defence; untrusted input; data leakage; PII; authn/authz |
| 7.2 | Guardrails and Safe Deployment | 2.3% | 1.2 | Content policy; layered guardrails; secure by design; least privilege |
| 7.3 | Claude Hooks | 1.0% | 0.5 | Hooks as guardrails that stop destructive actions |
| 7.4 | Identity, Secrets, and Key Management | 1.6% | 0.8 | Secrets, credentials, API keys in dev and prod; identity validation; access monitoring |
| **8** | **Tools and MCPs** | **10.6%** | **5.6** | |
| 8.1 | Tool Implementation | 4.4% | 2.3 | Function calling; tool descriptions; error handling; client-side vs server-side tools; approval patterns; tool-set design |
| 8.2 | MCP Server Development | 2.1% | 1.1 | Authoring and deploying MCP servers; resources, tools, prompts; stdio and sockets; client vs server |
| 8.3 | Agentic Customization | 4.1% | 2.2 | Choose among built-in tools, custom tools, Skills, MCP servers |

Check: 14.7 + 33.1 + 3.1 + 2.6 + 16.8 + 11.0 + 8.1 + 10.6 = 100.0.

## Official sample items (style anchor)

1. 10,000 documents overnight, cost is the priority, no rush → **Message Batches API** (not parallel sync calls, not lower `max_tokens`, not "smallest model").
2. Agent reads web pages with hidden "ignore previous instructions" text → **treat page content as untrusted, keep it apart from trusted instructions, enforce limits with guardrails or hooks** (not temperature, not a polite system-prompt line, not a bigger model).
3. Internal REST inventory service, reusable by several Claude apps → **build an MCP server** (not prompt logic, not pasting data, not a built-in tool).

## How the items are written (rules for any practice question)

- Scenario first. The first sentence usually states **one constraint**: cost, latency, reliability, security, or maintainability.
- The correct option **changes the structure of the system**. Distractors tune a parameter, add a bigger model, add retries, or ask the model nicely.
- Distractors are plausible quick fixes. In real exams the difference is often **one word** ("guarantees" vs "usually").
- Multiple-response items say "Select TWO" or "Select THREE". The stem states the number.
- Wrong-answer patterns to distrust when the problem is correctness, cost, format, or security:
  `increase max_tokens` · `raise temperature` · `use a larger model` · `add an instruction to the prompt` · `retry` · `try/except that swallows the error`.
- Wording checks: "must", "never", "guarantee" point to **code, hooks, or removed capability**. "Ask", "instruct", "remind" point to a prompt, which is **not enforcement**.

## Course module → blueprint (first pass)

| Module | Main skills it feeds |
| --- | --- |
| M1 MSO Foundations | 5.1, 5.2, 5.3, 2.3 (sync / stream / async / batch) |
| M2 Prompting, Agents, Tool Use | 6.2, 5.1 (thinking), 8.1, 2.3 (streaming, multimodal, batch), 6.1, 1.1–1.3, memory |
| M3 Claude Code, MCP, Integration | 3.1, 2.5, 2.6, 8.2, 8.3, 7.3, 7.4 |
| M4 Production Engineering, Evals, Security | 4.1, 5.3, 5.4, 1.x (agent cost), 7.1, 7.2 |
| M5 Accelerators, IP, Platforms | 2.1, 2.2, 2.6, 5.3 (pinning), 2.3 (third-party platforms), 7.2 (boundaries) |
