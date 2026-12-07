# Module 2A — prompting, thinking, tools, streaming, context, agent construction — cram digest

## Must-know rules

Prompting (S02–S04):

- [6.2] ★ Diagnose the failure type before you re-prompt. Then add the one technique that matches it. (S02)
- [6.2] ★ Wrong shape, such as prose instead of a label or JSON, means a missing output constraint. (S02)
- [6.2] ★ Scope drift or tone shift that grows over turns means an underspecified system prompt. (S02)
- [6.2] ★ Right task but invented structure means you need few-shot examples. Examples show a pattern that a description cannot pin down. (S02)
- [6.2] Clean output on tested inputs but a break on a variant means no constraint covers that variant. Name it, or add an example for it. (S02)
- [6.2] Use XML tags when a prompt mixes instructions with input data. Descriptive names such as `<my_code>` and `<docs>` work best. (S02)
- [6.2] Wrap few-shot pairs in consistent tags, such as `<sample_input>` and `<ideal_output>`. (S02)
- [6.2] An output constraint names fields, types, length limits, the preamble rule, and what to do when data is absent. (S02)
- [6.2] Do not stack all four techniques on a simple task, such as "summarize this paragraph". (S02)
- [6.2] ★ Longer is not better. The model matches output length and style to the input, so a verbose prompt adds latency, not accuracy. (S03)
- [6.3] ★ A prompt that asks for JSON is only a request. Structured outputs enforce the schema with constrained decoding on every token. (S02)
- [2.1] ★ For JSON outputs, set `output_config.format` with type `json_schema`. For strict tool use, set `strict: true` on the tool definition. (S02)
- [6.3] ★ A guaranteed schema is not a guaranteed success. A refusal or a `max_tokens` truncation still breaks the shape, so check `stop_reason`. (S02)

Extended thinking (S05–S06):

- [5.1] ★ Enable thinking for multi-step reasoning with several constraints. Leave it off for classification, extraction, format conversion, and short factual answers. (S05)
- [5.1] ★ Thinking tokens cost the same as output tokens. Do not enable thinking by default. (S05)
- [5.1] ★ Current models use adaptive thinking. You tune depth with the effort setting, not with a fixed token budget. (S05)
- [5.1] In agentic loops, enable thinking and budget for the planning step, not per call. (S05)
- [2.1] ★ With thinking and tools, return every thinking block unchanged, redacted blocks included. An edit, summary, or drop breaks the signature, and the API rejects the request. (S05)

Tool use (S07–S09):

- [8.1] ★ Claude does not run tools. Claude requests a call; your code executes it and returns the result. (S07)
- [2.1] ★ At `stop_reason: tool_use`, the assistant turn has ended. The model is stateless, so your code sends a new request with the result. (S07)
- [2.1] ★ Every `tool_use` block needs a `tool_result` with the same ID in the next user turn. A mismatch, a gap, or a later turn fails validation. (S07)
- [2.1] The API matches results to calls by ID, not by position. `tool_result` blocks always go in the user role. (S09)
- [2.1] Keep the full content array when you store an assistant turn. Do not drop a text block that came with a `tool_use` block. (S07)
- [8.1] Set `is_error` to true on a `tool_result` when the tool call fails. (S07)
- [8.1] ★ Write each description in two parts: when to use the tool, and when not to. Both overlapping tools need the boundary. (S07, S08)
- [8.1] ★ Claude routes on name plus description. Parameter types are only a secondary signal. (S07)
- [8.1] ★ Mark a field required only when the call makes no sense without it. Over-marking makes Claude fabricate values; give optional fields defaults in code. (S07)
- [8.1] ★ Independent calls can go out as several `tool_use` blocks in one turn; return all their results together. Dependent calls need separate turns. (S07, S16)
- [8.1] ★ If two tools need ever-longer descriptions to stay apart, merge them into one tool with a type parameter. (S07, S08)
- [8.1] Exclusion conditions need the full conversation history. If you truncate prior turns, the exclusion logic fails silently. (S07)
- [8.3] Use a well-maintained MCP server when it covers your operations. Write schemas by hand for precise scope or description control. (S07)
- [8.3] Narrowing the tool set and sharpening the descriptions are two separate levers. Use both. (S07)
- [8.2] MCP tool definitions use context even when no tool is called. Register only the servers you actively use. (S07)

Streaming (S10–S12):

- [2.4] ★ A stream ending is not a message completing. Only `message_stop` means the message is whole. (S11)
- [2.4] ★ Tool input arrives as partial JSON across `content_block_delta` events. Parse it and run the tool only after `content_block_stop`. (S10)
- [2.4] ★ Append a streamed turn to history only after `message_stop`. On interruption, discard the partial turn and retry from the last complete turn. (S10, S12)
- [2.4] Read `stop_reason` from `message_delta` before the loop continues. Only `tool_use` means the tool path. (S10)
- [2.1] For short replies, or backend jobs with no one waiting, a non-streamed call is simpler. (S10)

Context engineering (S13–S15):

- [6.1] ★ Every tool result stays in the window for the session. Decide in advance what enters, what gets summarized, and what never enters. (S13)
- [6.1] ★ The API never silently truncates old content. Your application must trim or summarize history itself. (S13)
- [6.1] ★ Context crowding looks like a tool-selection failure. If selection degrades after a fixed number of turns, check the window before the schema. (S14, S15)
- [6.1] ★ Prune tool outputs after use, and compact before the budget fills. (S14)
- [6.1] Measure a tool result's token cost against the largest real input before you ship. (S14)
- [6.1] A manual compaction summarizer must name what to keep: modified file paths, decisions, and errors with resolutions. (S13)
- [1.3] ★ A bigger window does not solve an oversized task. Decompose it, and give each subagent only the context it needs. (S13)
- [1.3] A subagent gets a scoped task, minimum context, relevant prior results, its tools, and clear exit conditions. It returns a summary. (S13)
- [5.3] ★ Cache the stable prefix: system prompt, tool definitions, reference documents. Mark its last block with `cache_control` of type `ephemeral`. (S13)

Agents (S16–S17):

- [1.1] ★ First ask whether the problem needs an agent. Progress from one API call to a workflow, then to an agent. (S16)
- [1.1] ★ An agent where a workflow suffices adds complexity, not capability. A workflow where an agent is needed breaks on unexpected input. (S16)
- [1.2] ★ Choose the wiring path by deployment and compliance constraints, not by prototype speed. (S16)
- [1.2] ★ Managed Agents sessions are stored server-side. PHI or ZDR work goes to the Agent SDK or a raw loop on a covered configuration. (S16)
- [1.2] In the Agent SDK, your code still executes the tools. Set `settingSources` explicitly; do not rely on its default. (S16)
- [1.2] Scope the system prompt to the task and the registered tools. Never describe a tool that the agent does not have. (S16)
- [1.3] ★ Define exit conditions in the loop. The stop must not depend on Claude volunteering to stop. (S16)
- [1.2] ★ Put a human-in-the-loop check before any irreversible tool call. Ask: what is the worst outcome without a human check? (S16, S17)
- [1.2] Add a loop branch between "proposed change ready" and "write committed". A passing file validation does not prove the write is safe. (S17)
- [8.1] ★ Over-tooling is the more common failure. Start with the minimum tool set, and add a tool only for a confirmed gap. (S16)
- [7.2] A regulated-data constraint picks the endpoint, credentials, region, and log path before any prompt or tool design. (S16)

## Decision rules (scenario → choice)

| Scenario signal | Choose | Do NOT choose | Why |
| --- | --- | --- | --- |
| [6.2] Right content, wrong shape; the parser breaks | Output constraint, plus few-shot pairs | More description; "be concise" | Shape is structural (S02, S03) |
| [6.3] Machine-readable output at volume | Structured outputs with `output_config.format` | "Return only JSON" plus parse-and-retry | The API enforces the schema (S02) |
| [5.1] Classification or extraction at scale | Thinking off; constrained prompt | Thinking at any effort | Cost multiplies; accuracy does not (S05, S06) |
| [8.1] Wrong pick between two similar tools | When and when-not sentences in both descriptions | Renaming; a bigger model | Overlap gives no routing signal (S07, S08) |
| [6.1] Selection degrades after a fixed number of turns | Prune tool output; compact before the cap | Description fixes; higher `max_tokens` | Crowded context (S14, S15) |
| [6.1] Same feature, near the ceiling | Compaction with a specific summarizer prompt | Clearing | Keeps learned knowledge (S13) |
| [6.1] The next task is unrelated | Clearing (`/clear`, or a new API session) | Compaction | Old context adds bias (S13) |
| [1.3] Exploration floods the context; the answer is short | Subagent handoff | A bigger context window | Only a summary returns (S13) |
| [6.1] Stable corpus with simple lookups | Retrieval index (fetch once) | Iterative search | Inspectable and testable (S13) |
| [6.1] Changing corpus or multi-step questions | Iterative search across rounds | Owning an index | No index to keep in sync (S13) |
| [5.3] Same system prompt and tools on every turn | Prompt caching on the stable prefix | A smaller model only to cut cost | Highest-leverage cost cut (S13) |
| [1.1] Steps listable in code; step-level guardrails matter | Workflow | Agent | An agent adds only complexity (S16) |
| [1.1] Goal and tools known; path and inputs vary | Agent | A workflow with dozens of branches | The path cannot be enumerated (S16) |
| [1.2] Full control of every step | Raw Messages API loop | A hosted loop | You own every part (S16) |
| [1.2] Claude Code's loop in your own Python or TypeScript process | Agent SDK | Rebuilding the loop | The SDK supplies loop and context (S16) |
| [1.2] Runs of minutes or hours; managed sandbox; no PHI or ZDR | Claude Managed Agents | Building the loop and sandbox yourself | Anthropic runs both (S16) |
| [1.2] PHI or ZDR requirement | Agent SDK or raw loop on a covered configuration | Managed Agents | Server-side session state (S16) |
| [1.2] Tool can write, delete, or send in production | HITL check before the call | Validation-only exit; a prompt warning | The action is irreversible (S16, S17) |

## Traps and distractor patterns

- [6.1] ★ "Increase `max_tokens`" for a context problem. It controls output length, not how much context Claude reads. (S15)
- [1.3] ★ "Use a bigger context window." The course says a bigger window does not solve an oversized task. (S13)
- [6.2] ★ "Add more words", "be concise", or "please format this correctly". Rewording does not add the missing structure. (S02, S03)
- [8.1] "Add the exclusion to one tool only." Both tools need the boundary. (S08)
- [2.1] ★ "Fix the description" after an ID validation error. Correct routing proves the description works; the pairing broke. (S09)
- [2.4] ★ "Retry the same request" after a validation error. A corrupted turn in history fails again on every retry. (S11)
- [6.3] ★ "The schema is guaranteed, so skip the checks." Refusals and `max_tokens` truncation still return unmatched output. (S02)
- [2.1] "Prefill the reply and use JSON outputs together." The two do not work on the same request. (S02)
- [5.2] "Switch to Haiku to save money." Start with Sonnet; move down only when an eval set shows the regression is acceptable. (S13)

## Names, numbers, and exact strings to memorize

- [2.4] ★ Stream events in order: `message_start`, `content_block_start`, `content_block_delta`, `content_block_stop`, `message_delta`, `message_stop`. (S10)
- [2.1] Block types: text, `tool_use`, `tool_result`, thinking, and redacted thinking. (S05, S07)
- [2.1] `stop_reason` values in this slice: `tool_use`, `refusal`, `max_tokens`, `model_context_window_exceeded`. (S02, S07, S13)
- [2.4] S09 error: `invalid_request_error` with "tool_result block references unknown tool_use_id". (S09)
- [2.1] Structured outputs: `output_config.format` with type `json_schema`, and `strict: true`. Compiled grammars stay cached 24 hours from last use. (S02)
- [5.1] Thinking controls: the `thinking` parameter and the effort setting. `budget_tokens` is deprecated. (S05)
- [8.1] Tool schema: `name`, `description`, and `input_schema` with its `required` array. Also `is_error` and `disable_parallel_tool_use`. (S07)
- [8.1] Description length: three to four sentences on what the tool does, when to use it, and what it returns. (S07)
- [8.2] MCP Connector: `mcp_toolset`, `default_config`, `defer_loading`, `enabled`. Clients list tools with `ListToolsRequest`. (S07)
- [8.2] Transports: stdio for local servers, Streamable HTTP for remote servers. The SSE-only transport is deprecated. (S07)
- [5.3] Caching: `cache_control` type `ephemeral`, up to four breakpoints. `count_tokens` measures a request before it goes out, with no inference. (S13)
- [6.1] Claude Code: `/compact` and `/clear`. API: server-side compaction, manual summarization, or a new session. (S13)
- [1.2] `settingSources`: `["user", "project", "local"]` matches the Claude Code CLI; `[]` runs fully isolated. (S16)
- [1.2] Managed Agents beta header: `managed-agents-2026-04-01`. (S16)
- [6.1] Production tool outputs often run three to five times longer than test fixtures. (S13)
- [6.1] S14 case: 40k team cap; about 800 to 3,200 tokens per call; cap reached at turn 8. (S14)
- [1.2] HITL points: before a destructive call (high), after a planning step (medium), on unexpected output (variable). (S16)
- [1.3] Loop checklist: tools registered, prompt scoped, loop implemented, HITL point defined, exit conditions defined. (S16)
- [5.2] Model tiers: Fable, Opus, Sonnet, Haiku. Sonnet is the default starting point. (S13)

## Course checkpoint items

- [6.2] Extractor with no format rule → constrain exact fields and allowed values; return only the JSON → parsers need a fixed contract. (S04)
- [5.1] 50,000 tickets, three labels, overnight → leave thinking off → a label needs no reasoning, and cost multiplies. (S06)
- [5.1] Refactor plan with dependent steps → enable thinking, budget for the planning step → otherwise the first dependent step fails. (S06)
- [2.1] Strip the thinking block to save context → never → the signature breaks, and the next request is rejected. (S06)
- [2.1] `tool_result` cites `toolu_02`, but the call was `toolu_01` → correct the `tool_use_id` → the API matches by ID; description and `required` are not involved. (S09)
- [2.4] Handler appends the turn even without `message_stop` → append only if `stop_seen`, else raise `StreamInterruptedError` → only complete turns enter history. (S12)
- [6.1] Correct picks on turns 1–4, wrong from turn 5 → prune `fetch_policy_document` results and compact before turn 5 → output crowds instructions; `max_tokens` is the wrong parameter. (S15)

## Hedged or model-dependent claims

- [5.2] Model lineup and IDs: confirm at platform.claude.com/docs at build time. (S13)
- [5.1] Newest models omit thinking content by default, and `budget_tokens` returns a 400 error on the newest generations. (S05)
- [6.1] Window sizes: at least 200k on current API models; 1M on the newest flagships. S14 prose names Fable, but its table names Opus and Sonnet. (S14)
- [6.1] Server-side compaction in the API is a beta strategy. (S13)
- [6.1] The gain of agentic search over a retrieval index is a version-pinned figure. Confirm it at build time. (S13)
- [1.2] The `settingSources` default: confirm it against the Agent SDK reference at build time. (S16)
- [1.2] Managed Agents is a public beta and is "not currently eligible" for ZDR or a HIPAA BAA. Verify at publish. (S16)
- [8.2] The MCP Connector needs the `mcp-client-2025-11-20` beta header and supports only HTTP-exposed servers. (S07)
- [2.3] The direct Anthropic API does not currently provide EU data residency. Use Bedrock or Vertex with a pinned region. (S16)
- [2.3] FedRAMP routes "as of publish time": C4G, Bedrock GovCloud, and Vertex AI Assured Workloads. Verify at trust.anthropic.com. (S16)
- [7.2] The HIPAA BAA excludes Console, Workbench, beta features, and consumer plans. Verify the eligible feature list. (S16)
- [6.2] Course conflict: S02 says diagnose after five re-prompts; S03 says after three. (S02, S03)
- [6.2] Course conflict: S03 Pass 6 returns `{"category": "billing"}`, but the fixed prompt returns a bare `BILLING` label. (S03)
- [8.2] Course conflict on stdio servers: "via the SDK" versus "Claude Desktop or Claude Code as the client". (S07)
- [6.1] "Pruning" means a rewind to an earlier message in S13. In S14 and S15, it means dropping used tool outputs. (S13, S14)
