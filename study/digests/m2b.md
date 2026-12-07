# Module 2B — agent wiring, memory, cumulative debug, multimodal and batch — cram digest

Source: `modules/02-production-grade-prompting-agents-tool-use/content.md`, screens S18–S29. Screen IDs in parentheses.

## Must-know rules

- [7.2] ★ Put the HITL gate inside the loop, before the tool executes. Gate on the tool name, so reads pass through and writes pause for approval. (S18)
- [7.2] ★ One up-front approval cannot gate an update that the model has not proposed yet. Approval after `execute_tool` is too late; the irreversible work is done. (S18)
- [7.2] ★ If a tool can take an irreversible action, design its HITL checkpoint before you wire the loop. Do not add it after the first bad write. (S27)
- [8.1] ★ If the operator rejects a call, still append a `tool_result` with the same `tool_use_id`. The model answer uses "Update rejected by operator." (S18)
- [8.1] ★ A restrictive write-tool description says when not to call the tool, what must be true first, and what the tool must never do. (S18)
- [8.1] ★ Most wrong-tool selections come from the description. Two tools that both say "use this to find information" look the same to Claude, even with different schemas. (S27)
- [8.1] ★ Put an exclusion condition ("Do not use this for …") in every description at design time. Do not wait for the first wrong call in a log. (S23, S27)
- [1.1] ★ Use a workflow when you can write the exact steps in code. Use an agent when you know the goal and the tools, but not the path. (S27)
- [1.1] A wrong pattern choice shows up only in production. Unneeded agents add context cost; workflows that should be agents break on off-path input. (S27)
- [1.1] A subagent handles a discrete subtask and returns its results to the orchestrator. (S28)
- [2.1] ★ `stop_reason` `end_turn` means Claude is done. `tool_use` means Claude sent one or more `tool_use` blocks and waits for results. (S28)
- [2.1] ★ Answer every `tool_use` block with a matching `tool_result` in the immediately following user turn. Keep the ID exactly the same. (S28)
- [2.1] ★ Append the full assistant turn, with its `tool_use` block, before the `tool_result`. If you do not, the API rejects the request. (S22, S23)
- [2.4] ★ Commit a streamed turn to history only after `message_stop`. On an interrupted stream, discard the partial turn and retry from the last complete turn. (S23, S27)
- [2.1] ★ Send thinking blocks back unchanged in the assistant turn. If you strip them, the API rejects the next request. (S22, S27)
- [1.3] ★ Choose the memory scope at design time, from the shape of the session. Do not choose the scope that is easiest to write. (S19, S27)
- [6.1] ★ In-context memory makes every call larger, because the model re-reads the full conversation on each turn. The bill scales with session length. (S19)
- [6.1] ★ Before you make in-context memory the default, measure the state size per session. Count history, system prompt, and tool schemas against the context limit. (S20)
- [1.3] External storage keeps state across sessions, users, and agent instances. It adds retrieval latency and read/write code. (S19)
- [1.3] ★ Summarized memory cuts token cost, but it loses each detail that the summarizer prompt did not keep. It needs a well-specified summarizer prompt. (S19)
- [1.3] Stateless memory has no overhead. It fits jobs that finish and close, and pipelines with fully independent sessions. (S19)
- [1.3] ★ Do not concatenate all prior transcripts in-context. Persist history in external storage, and inject only a summary or the relevant subset at session start. (S20, S23)
- [1.3] ★ A Skill (`SKILL.md`) loads on demand when a request matches its description. At startup, only its name and description load. (S19)
- [1.3] In the Claude Code CLI, CLAUDE.md loads into every session, whatever the task. That is a fixed overhead per session. (S19)
- [1.3] ★ A subagent starts clean, without the parent's conversation history or Skills. List each Skill that the subagent needs in its configuration. (S19, S28)
- [7.2] ★ A subagent does inherit the parent's permission context. Delegation does not reset the permission scope. (S19)
- [1.2] The Claude Agent SDK gives you the agent loop that powers Claude Code. The Anthropic SDK is a thin API wrapper with no agent loop. (S28)
- [1.2] In the Agent SDK, `settingSources` controls whether filesystem settings, such as CLAUDE.md, load. Set it explicitly; do not rely on a default. (S19)
- [2.1] ★ An image costs ⌈width / 28⌉ × ⌈height / 28⌉ visual tokens. Each 28 × 28-pixel patch is one visual token. (S24)
- [6.1] ★ Images and PDFs use context budget before Claude reads any prompt text. Run the formula on the largest production input, not on test thumbnails. (S24, S27)
- [2.1] Images above the model's long-edge or visual-token limit get downscaled before processing. The formula then uses the scaled dimensions. (S24)
- [2.4] ★ Inline base64 fits one-off images. The Files API fits assets that you reuse across requests or across conversation turns. (S24, S26)
- [2.1] A URL reference needs a stable, public URL that Claude can reach at request time. Do not use it behind auth or with short-expiry signatures. (S24)
- [2.4] PDFs use a `document` block, not an `image` block. The source can be base64, a URL, or a Files API `file_id`. (S24)
- [6.2] A visual-analysis prompt should say how to handle overlap, depth, and occlusion. A bare "describe this image" prompt gives shallow output. (S24)
- [2.1] ★ Use the Message Batches API for high-volume offline work. Use the synchronous API only when a user waits for the answer. (S24, S25)
- [2.4] ★ Chunking a list and looping over the synchronous API is not batching. It makes the same number of calls and hits the same rate limits. (S25)
- [2.1] ★ Batch flow: submit, get a `batch_id`, poll for completion, and download the results. The per-token cost is lower than synchronous. (S24, S25)
- [2.1] ★ Batch results return in arbitrary order. Put a `custom_id` on each request, and use it to match each result to its input. (S25)
- [6.3] ★ If prompt instructions still let untested inputs break the parser, use structured outputs. They move output control into the API. (S27)
- [6.3] JSON outputs constrain the final response to a schema. Strict tool use validates the arguments that Claude passes to your tools. (S27)
- [6.3] Both modes cost first-call compilation latency and added input tokens. (S27)
- [6.1] ★ Production tool outputs run three to five times longer than development fixtures. They spend the context budget faster than anything else. (S27)
- [6.1] ★ If tool selection degrades after a fixed number of turns, look at the context window first, not the schema. (S27)

## Decision rules (scenario → choice)

| Scenario signal | Choose | Do NOT choose | Why |
| --- | --- | --- | --- |
| [2.1] Thousands of offline items; nobody waits; cost matters | Message Batches API | A chunked or parallel loop over the synchronous API | The synchronous API still sees one call per item (S25) |
| [2.1] A user waits (photo tag, chatbot reply) | Synchronous API | Message Batches API | Batch latency is non-deterministic, up to 24 hours (S24) |
| [2.4] Same image or PDF in every request | Files API `file_id` | Inline base64 on every call | Base64 resends the full payload each time (S26) |
| [2.4] One-off screenshot in one request | Inline base64 | Files API upload | An upload adds a round trip for one use (S26) |
| [2.4] Image used across many conversation turns | Files API | Inline base64 | A `file_id` adds no payload weight as history grows (S24) |
| [2.4] Image behind auth or a short-expiry signed link | Inline base64 or Files API | URL reference | The URL must be stable, public, and reachable at fetch time (S24) |
| [6.1] Image pipeline over the token budget | A resize step, found at design time | A fix after deployment | Visual tokens fill the context before any text (S24) |
| [2.4] Nightly image classification against a fixed taxonomy | Files API + Message Batches API + structured output | Synchronous loop with base64 in each request | No re-uploads, latency absorbed, machine-readable output (S24) |
| [1.3] Same user across days; each session resumes the last one | External storage | In-context memory | In-context state resets when the session ends (S21) |
| [1.3] Self-contained job that finishes and terminates | Stateless | External storage | Storage adds latency and code for state that nobody reuses (S21) |
| [1.3] One long session that never resumes; exact detail matters | In-context memory | Summarized memory; external storage | A summary drops exact detail; storage is overhead (S21) |
| [1.3] Conversation outgrows the window before it ends | Summarized memory | Full in-context replay | Lower token cost; you accept the loss of detail (S19) |
| [6.1] Window fills by session four; results are incomplete | External storage + inject the relevant subset | A tool-description rewrite | The cause is memory architecture, not tool selection (S20) |
| [1.3] Instructions for a recurring subset of tasks | Skill (`SKILL.md`) | CLAUDE.md; in-context instructions | A Skill loads only when its description matches (S19) |
| [7.2] Agent is about to write, delete, or send | In-loop approval gate on the tool name, before execution | One up-front approval; approval after execution | Only an in-loop gate sees the concrete proposed call (S18) |
| [8.1] Write tool runs too early or too broadly | Restrictive description with preconditions and exclusions | Bare description | The model routes on description language (S18) |
| [8.1] Two tools with similar descriptions get confused | Purpose plus exclusion condition in each description | More distinct input schemas | Claude selects tools by description (S27) |
| [1.1] Steps can be written in code | Workflow | Agent | An agent adds context cost and transcript-only behavior (S27) |
| [1.1] Goal and tools known; path unknown | Agent | Workflow | A workflow breaks on the first off-path input (S27) |

## Traps and distractor patterns

- [2.1] ★ "We split it into chunks" is not batching. Chunking is serialization with extra steps. (S25)
- [2.1] ★ Do not assume that batch results come back in submission order. Match them on `custom_id`. (S25)
- [2.1] Batch in a user-facing image flow passes tests and fails in production. The user waits; the batch does not. (S24)
- [6.1] ★ Test thumbnails hide the production cost. A high-resolution original on the newest models can cost many times more. (S27)
- [6.1] Pipelines with several large images per request exceed token limits at scale. Measure on production-scale inputs before you build. (S24)
- [2.4] A tool-use error on a retry looks like a schema bug. Its real cause can be a half-built block from a dropped stream. (S27)
- [6.1] ★ Incomplete results at session four looked like a tool selection failure. The real cause was the memory architecture. (S20)
- [6.1] Do not assume the window will be large enough. Early-turn measurements hide how fast cost grows later. (S19)
- [1.3] One long development session hides the memory problem. Many short production sessions with accumulated state expose it. (S20)
- [1.3] Summarized memory in a code-heavy session drops the exact detail that the developer still needs. (S21)
- [1.3] External storage for a one-off job breaks nothing, but every run pays latency and code cost. (S21)
- [8.1] Distinct input schemas do not fix identical descriptions. (S27)
- [6.3] Rewording the instruction again rarely works. Wrong shape, drift, and hallucinated structure are not phrasing problems. (S27)

## Names, numbers, and exact strings to memorize

- [2.1] Worked example: 1,000 × 1,000 px gives 36 × 36 patches, about 1,296 visual tokens. (S24)
- [6.1] Ten high-resolution screenshots use about as much context as a detailed system prompt. (S24)
- [2.1] Batch limits: up to 100,000 requests or 256 MB per batch, whichever comes first. Latency: up to 24 hours. (S24, S25)
- [2.1] Batch identifiers: `batch_id` for the batch, `custom_id` for each request. (S24, S25)
- [2.1] Tool result block: `"type": "tool_result"`, `"tool_use_id": block.id`, `"content": result`. (S18)
- [2.1] PDF block: `"type": "document"`, with a `source` of `"type": "base64"`, `"media_type": "application/pdf"`, and `data`. (S24)
- [2.1] The `document` block has optional `title` and `context` fields. It has no required `name` field. (S24)
- [1.3] `SKILL.md`: a frontmatter block with a name and a description, then the instructions. (S19)
- [1.3] Skills on the Messages API need two beta headers: `code-execution-2025-08-25` and `skills-2025-10-02`. (S19)
- [1.2] Agent SDK packages: `@anthropic-ai/claude-agent-sdk` (TypeScript) and `claude-agent-sdk` (Python). (S28)
- [6.1] Postmortem: injected history passed 40,000 tokens by session four. With system prompt and tool schemas, over 45,000 tokens went before the first productive turn. (S20)
- [1.3] Memory refactor time: about one hour under production pressure, about twenty minutes at design time. (S27)
- [6.1] A 50-turn test session can hit the ceiling at turn eight in production. (S27)
- [8.1] Model `update_record` description: "Use this to update a specific field on a customer record. Only call this tool after a read_record call has confirmed the current value and the proposed change has been reviewed. Do not use this for bulk updates or schema changes." (S18)
- [8.1] Fixed `get_customer_data` description: "Use this to retrieve full account and contact details for a customer by customer ID. Do not use this for order history or transaction records." (S23)
- [2.4] Interruption error: `StreamInterruptedError("Discarding partial turn; retry from last complete turn.")`. (S23)

## Course checkpoint items

- [8.1] S18 gap 1: write the `update_record` description → restrictive, with a precondition and exclusions → a bare one lets the agent write before it reads.
- [7.2] S18 gap 2: add HITL code → an in-loop check on `block.name == "update_record"` before `execute_tool` → earlier or later approval cannot gate the real call.
- [8.1] S18 gap 2 detail: the operator answers "no" → append a rejection `tool_result` with the same ID, then `continue` → the loop stays valid.
- [1.3] S21 item 1: same user, daily check-ins for two weeks → external storage → in-context state resets, so each session starts as a first contact.
- [1.3] S21 item 2: document formatter, independent jobs → stateless → storage adds latency and code for state that nobody reuses.
- [1.3] S21 item 3: multi-hour coding session that does not continue → in-context → a summary drops code detail; storage is overhead.
- [8.1] S22/S23 bug 1, schema: description "Gets data." → state the intent and an exclusion → Claude cannot tell it from other retrieval tools.
- [2.4] Bug 2, streaming: commit before `message_stop`, thinking stripped → keep all blocks, append only if `stop_seen`, else raise → partial blocks and lost thinking break requests.
- [2.1] Bug 3, context: `tool_result` without a complete assistant `tool_use` turn → the bug 2 fix also fixes it → the API rejects an unmatched `tool_result`.
- [1.3] Bug 4, memory: all prior transcripts concatenated → external storage plus a summary at session start → the window fills by session four or five.
- [2.4] S26 item 1: reference diagram in every request → Files API → base64 resends the payload on every call.
- [2.4] S26 item 2: one-off UI-bug screenshot → inline base64 → a Files API upload adds a round trip for one use.
- [2.4] S26 item 3: classify 5,000 feedback responses → Message Batches API → synchronous calls run in sequence or need thousands of connections against rate limits.

## Hedged or model-dependent claims

- [2.1] Per-tier image limits (long edge, visual tokens) differ by model and change between generations. Confirm them on the Vision page at build time. (S24)
- [2.3] The Files API is in beta and is not on Bedrock or Vertex AI. Verify it for your platform. (S24)
- [1.3] Skills on the Messages API are in beta and run in the code execution container. Confirm headers, availability, and runtime before production. (S19)
- [1.2] The course does not state the `settingSources` default. Confirm it in the Agent SDK reference at build time. (S19)
- [5.1] Characters per token depend on the tokenizer of each model. Treat any rule of thumb as model-dependent. (S28)
- [2.1] The course gives no batch discount figure. (outside course) Anthropic prices batch requests at 50% of the standard rate; verify. (S24)
- [2.1] Inconsistency: S22 labels bug 3 as a missing assistant turn, but the code appends one. S23 ties bug 3 to the bug 2 fix. (S22, S23)
- [2.1] Inconsistency: the debug code sends each `tool_result` in its own user message. S16 says to resolve all blocks of one turn together. (S16, S22)
- [1.3] Inconsistency: the memory refactor is "a few hundred lines" and "one-hour", yet it "took significantly longer" than at design time. (S19, S20, S27)
- [1.3] Inconsistency: the summarized-memory row says "at the start of the next session", but its use case is one conversation that outgrows the budget. (S19)
- [2.1] S24 garbles the batch limit as "100,000 or 256 MB requests". S25 reads "100,000 requests or 256 MB per batch". (S24, S25)
