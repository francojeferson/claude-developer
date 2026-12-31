# CCDV-F cram guide (grouped by exam skill, heaviest domains first)

Generated from the digests in `study/digests/`. ★ = very likely to be tested. Course screen IDs (S12) and digest file names point to the source. If time is short, read `cram-guide-stars.md` instead.

| Domain | Weight | ≈ scored items (of 60) |
| --- | ---: | ---: |
| 2. Applications and Integration | 20% | 12.0 |
| 1. Agents and Workflows | 17% | 10.2 |
| 6. Prompt and Context Engineering | 15% | 9.0 |
| 5. Model Selection and Optimization | 12% | 7.2 |
| 4. Eval, Testing, and Debugging | 10% | 6.0 |
| 8. Tools and MCP | 10% | 6.0 |
| 3. Claude Code | 8% | 4.8 |
| 7. Security and Safety | 8% | 4.8 |

Source: Anthropic Exam Guide v1.1, effective 7 Dec 2026. The guide publishes domain weights only. Each skill below shows an equal share of its domain weight, as an estimate.


---

## Domain 2: Applications and Integration — 20% (≈ 12.0 items)

**In one breath:** A fifth of the exam. Know the Messages API loop, `stop_reason`, streaming events (`message_delta` carries the stop reason, `message_stop` ends the message), caching, batch vs real time, API error classes and which ones to retry, the Files API, config layers (CLAUDE.md, settings.json), version pinning, and how first-party, Bedrock and Vertex differ.


### 2.1 Messages API Mechanics — 5% (≈ 3.0 items)

**★ Must know**

- The API is stateless. Send the full conversation history on every request. The message-threads beta is the only exception. `[api-facts]`
- The first message must be `user`. Put the system prompt in the top-level `system` parameter. `[api-facts]`
- `end_turn` → Claude finished naturally. → Treat the response as final. In a tool loop, stop. `[api-facts]`
- `max_tokens` → Output hit the `max_tokens` cap. → Treat output as possibly incomplete. Raise `max_tokens` or stream. Never run this turn's `tool_use` blocks. `[api-facts]`
- `client.messages.stream()` accumulates state and gives `text_stream` and `get_final_message()`. `messages.create(..., stream=True)` gives raw events and no final message. `[api-facts]`
- `POST /v1/messages/batches` runs Messages API requests asynchronously at 50% of standard prices, on all token usage. `[api-facts]`
- A batch holds up to 100,000 requests or 256 MB. Most batches finish within 1 hour; the maximum is 24 hours. `[api-facts]`
- Batches fit bulk work where nobody waits. When a user waits, use a synchronous or streaming call. `[api-facts]`
- Messages, streaming, tool use → Yes → Yes → Yes → Yes → Yes `[api-facts]`
- Message Batches → Yes → Yes → No → No → No `[api-facts]`
- Claude is reached over an HTTP REST API: endpoint + API key + JSON body in, JSON out. (S05) `[m1]`
- Match the request shape to whether a user is waiting. (S05, S07) `[m1]`
- Message Batches API: submit many requests in one call, get an identifier, poll for completion. It can take up to 24 hours. It costs less per token. (S05) `[m1]`
- For JSON outputs, set `output_config.format` with type `json_schema`. For strict tool use, set `strict: true` on the tool definition. (S02) `[m2a]`
- With thinking and tools, return every thinking block unchanged, redacted blocks included. An edit, summary, or drop breaks the signature, and the API rejects the request. (S05) `[m2a]`
- At `stop_reason: tool_use`, the assistant turn has ended. The model is stateless, so your code sends a new request with the result. (S07) `[m2a]`
- Every `tool_use` block needs a `tool_result` with the same ID in the next user turn. A mismatch, a gap, or a later turn fails validation. (S07) `[m2a]`
- `stop_reason` `end_turn` means Claude is done. `tool_use` means Claude sent one or more `tool_use` blocks and waits for results. (S28) `[m2b]`
- Answer every `tool_use` block with a matching `tool_result` in the immediately following user turn. Keep the ID exactly the same. (S28) `[m2b]`
- Append the full assistant turn, with its `tool_use` block, before the `tool_result`. If you do not, the API rejects the request. (S22, S23) `[m2b]`
- Send thinking blocks back unchanged in the assistant turn. If you strip them, the API rejects the next request. (S22, S27) `[m2b]`
- An image costs ⌈width / 28⌉ × ⌈height / 28⌉ visual tokens. Each 28 × 28-pixel patch is one visual token. (S24) `[m2b]`
- Use the Message Batches API for high-volume offline work. Use the synchronous API only when a user waits for the answer. (S24, S25) `[m2b]`
- Batch flow: submit, get a `batch_id`, poll for completion, and download the results. The per-token cost is lower than synchronous. (S24, S25) `[m2b]`
- Batch results return in arbitrary order. Put a `custom_id` on each request, and use it to match each result to its input. (S25) `[m2b]`
- A refusal arrives as HTTP `200` with `stop_reason: "refusal"`. Fail fast, raise it to the caller, and log it. (S08) `[m4]`
- Streaming improves perceived latency for a waiting user. Total generation time stays the same. (S11) `[m4]`
- In a stream, tool input arrives as `input_json_delta` pieces. Accumulate them by block index and act only after the stream closes. (S11) `[m4]`
- The Message Batches API costs less per request and returns results asynchronously. Use it for scheduled or non-urgent bulk work. (S11) `[m4]`
- Regulated customers treat residency and certifications as pass-or-fail. Then skip the full comparison; the constraint decides the placement. (S11) `[m5]`
- Raise compliance during scoping. Found at review, it costs a full rebuild. (S11, S12) `[m5]`
- Concurrency: many tasks are in progress and take turns while they wait. Parallelism: tasks run at the same instant on several cores. `[swe-foundations]`
- (Claude context) Python has `AsyncAnthropic` for non-blocking calls. The TypeScript client is Promise-based and has no separate async class. `[swe-foundations]`
- (Claude context) The async client makes concurrent real-time calls. The Message Batches API suits offline bulk work: up to 24 hours, lower per-token cost. `[swe-foundations]`
- (Claude context) The Messages API streams with server-sent events (SSE) on the HTTP response. Set `stream: true`, or use the SDK stream helper. `[swe-foundations]`
- SSE is one-way, from server to client, on a normal HTTP response with the `text/event-stream` content type. `[swe-foundations]`
- The code catches the SDK's typed exceptions, most specific first. It does not match strings in error messages. `[swe-foundations]`

**Also know**

- `response.content` is a list of typed blocks (`text`, `thinking`, `tool_use`). Check `.type` before you read `.text`. `[api-facts]`
- Vision: send an `image` block whose `source` is `base64` (with `media_type` and `data`) or `url`. `[api-facts]`
- Log `response._request_id` (from the `request-id` header) when you report a failure. `[api-facts]`
- (model-specific) A mid-conversation `{"role": "system"}` message adds operator instructions without editing `system`. It must follow a `user` message and cannot be `messages[0]`. `[api-facts]`
- `stop_sequence` → Output hit a custom stop sequence. → Treat it as an expected stop. `[api-facts]`
- `message_start` → Message metadata. Fires once, at the beginning. `[api-facts]`
- By default, the API buffers and validates each tool-input parameter before it streams it. `eager_input_streaming: true` streams it at once, without validation. `[api-facts]`
- `AsyncAnthropic` is the async client. `ANTHROPIC_LOG=debug` turns on SDK logging. `[api-facts]`
- Results stay available for 29 days after creation. `[api-facts]`
- Each request has a `custom_id` and `params`. Vision, tools, and caching work; `stream`, `speed`, `fallbacks`, and `max_tokens: 0` do not. `[api-facts]`
- Poll `batches.retrieve(id)` until `processing_status` is `"ended"`. Then read `batches.results(id)` and match each result by `custom_id`. `[api-facts]`
- `succeeded` → Read `result.message`. `[api-facts]`
- `canceled` → The request was canceled. `[api-facts]`
- Prompt caching, token counting, structured outputs, effort → Yes → Yes → Yes → Yes → Yes `[api-facts]`
- Models API → Yes → Yes → No → No → No `[api-facts]`
- Web search → Yes → Yes → No → Basic version only → Yes `[api-facts]`
- Web fetch → Yes → Yes → No → No → Yes `[api-facts]`
- Bash, text editor, memory tools → Yes → Yes → Yes → Yes → Yes `[api-facts]`
- MCP connector → beta → beta → No → No → beta `[api-facts]`
- Managed Agents → beta → beta → No → No → No `[api-facts]`
- A synchronous call waits for the full response. Streaming sends pieces as the model generates them, over the same HTTP connection, using server-sent events. (S05) `[m1]`
- Python has `AsyncAnthropic` (non-blocking async/await). The TypeScript client is already Promise-based. TypeScript has no separate async client class. (S05) `[m1]`
- The API matches results to calls by ID, not by position. `tool_result` blocks always go in the user role. (S09) `[m2a]`
- Keep the full content array when you store an assistant turn. Do not drop a text block that came with a `tool_use` block. (S07) `[m2a]`
- For short replies, or backend jobs with no one waiting, a non-streamed call is simpler. (S10) `[m2a]`
- Images above the model's long-edge or visual-token limit get downscaled before processing. The formula then uses the scaled dimensions. (S24) `[m2b]`
- A URL reference needs a stable, public URL that Claude can reach at request time. Do not use it behind auth or with short-expiry signatures. (S24) `[m2b]`
- RAG supplies only the relevant slice at request time. Classical RAG uses a pre-built embedding index; agentic search fetches at the moment of need. (S12) `[m3]`
- (Claude context) The Claude API is an HTTP REST API. You `POST` a JSON body to `/v1/messages` and read a JSON response. `[swe-foundations]`
- API calls are I/O-bound, so `async`/`await` concurrency fits them. CPU-bound work needs processes or worker threads. `[swe-foundations]`
- Do not block the event loop. A synchronous HTTP call or `time.sleep()` inside `async` code stops every other task. `[swe-foundations]`
- (Claude context) A stream can fail after the `200` status. The fault then comes as an `error` event, so handle errors inside the stream loop. `[swe-foundations]`
- Streaming cuts perceived latency because the first tokens show at once. The full answer does not finish sooner. `[swe-foundations]`
- Polling asks the server for news at intervals. It is simple but slow, and it suits long jobs such as a batch status check. `[swe-foundations]`
- A proxy that buffers responses breaks SSE. Configure the proxy to pass the stream through. `[swe-foundations]`
- Pin dependencies with a lock file, such as `uv.lock` or `package-lock.json`. Upgrade the SDK on purpose, with tests. `[swe-foundations]`
- Concurrency is bounded. There is no unlimited fan-out of API calls. `[swe-foundations]`

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| A user watches a long answer appear | Streaming | Batch | Output shows at once, not after a blank wait (S05) | `m1` |
| Short backend job, nobody waiting, one response | Synchronous call | Streaming or batch | Simplest fit (S05) | `m1` |
| Many concurrent real-time calls, no blocking | `AsyncAnthropic` (Python) or the Promise-based TS client | Batch | Concurrency while still real time (S05) | `m1` |
| Thousands of offline items; nobody waits; cost matters | Message Batches API | A chunked or parallel loop over the synchronous API | The synchronous API still sees one call per item (S25) | `m2b` |
| A user waits (photo tag, chatbot reply) | Synchronous API | Message Batches API | Batch latency is non-deterministic, up to 24 hours (S24) | `m2b` |
| Non-urgent, high-volume, scheduled job | Message Batches API plus prompt caching | Synchronous calls or streaming | No user waits, and the savings compound. (S11, S13) | `m4` |
| Procurement needs cost evidence (S11) | Total cost per call with egress, fees, integration | Lowest per-token price | Token rates are broadly aligned. | `m5` |

**Traps**

- ★ "Fix the description" after an ID validation error. Correct routing proves the description works; the pairing broke. (S09) `[m2a]`
- "Prefill the reply and use JSON outputs together." The two do not work on the same request. (S02) `[m2a]`
- ★ "We split it into chunks" is not batching. Chunking is serialization with extra steps. (S25) `[m2b]`
- ★ Do not assume that batch results come back in submission order. Match them on `custom_id`. (S25) `[m2b]`
- Batch in a user-facing image flow passes tests and fails in production. The user waits; the batch does not. (S24) `[m2b]`
- ★ Familiarity trap: "easy-to-build and allowed-to-ship are different criteria". (S12) `[m5]`
- When the rejection names residency, a latency fix or a caching layer treats the wrong dimension. (S13) `[m5]`

**Names, numbers, exact strings**

- Python async client: `AsyncAnthropic`. `[m1]`
- Batch window: up to 24 hours. Pattern: submit → identifier → poll. `[m1]`
- Streaming transport: server-sent events over HTTP. `[m1]`
- Block types: text, `tool_use`, `tool_result`, thinking, and redacted thinking. (S05, S07) `[m2a]`
- `stop_reason` values in this slice: `tool_use`, `refusal`, `max_tokens`, `model_context_window_exceeded`. (S02, S07, S13) `[m2a]`
- Structured outputs: `output_config.format` with type `json_schema`, and `strict: true`. Compiled grammars stay cached 24 hours from last use. (S02) `[m2a]`
- Worked example: 1,000 × 1,000 px gives 36 × 36 patches, about 1,296 visual tokens. (S24) `[m2b]`
- Batch limits: up to 100,000 requests or 256 MB per batch, whichever comes first. Latency: up to 24 hours. (S24, S25) `[m2b]`
- Batch identifiers: `batch_id` for the batch, `custom_id` for each request. (S24, S25) `[m2b]`
- Tool result block: `"type": "tool_result"`, `"tool_use_id": block.id`, `"content": result`. (S18) `[m2b]`
- PDF block: `"type": "document"`, with a `source` of `"type": "base64"`, `"media_type": "application/pdf"`, and `data`. (S24) `[m2b]`
- The `document` block has optional `title` and `context` fields. It has no required `name` field. (S24) `[m2b]`
- Message Batches API: about 50% cost reduction. (S13) `[m4]`

**Course checkpoints and hedged claims**

- Quiz 4: Thousands of offline inputs at lowest cost? → Batch submission with polling. (S06) `[m1]`
- Predict 3: 50,000 documents overnight, nobody waiting? → Batch. (S07) `[m1]`
- Strip the thinking block to save context → never → the signature breaks, and the next request is rejected. (S06) `[m2a]`
- `tool_result` cites `toolu_02`, but the call was `toolu_01` → correct the `tool_use_id` → the API matches by ID; description and `required` are not involved. (S09) `[m2a]`
- Bug 3, context: `tool_result` without a complete assistant `tool_use` turn → the bug 2 fix also fixes it → the API rejects an unmatched `tool_result`. `[m2b]`
- Per-tier image limits (long edge, visual tokens) differ by model and change between generations. Confirm them on the Vision page at build time. (S24) `[m2b]`
- The course gives no batch discount figure. (outside course) Anthropic prices batch requests at 50% of the standard rate; verify. (S24) `[m2b]`
- Inconsistency: S22 labels bug 3 as a missing assistant turn, but the code appends one. S23 ties bug 3 to the bug 2 fix. (S22, S23) `[m2b]`
- Inconsistency: the debug code sends each `tool_result` in its own user message. S16 says to resolve all blocks of one turn together. (S16, S22) `[m2b]`
- S24 garbles the batch limit as "100,000 or 256 MB requests". S25 reads "100,000 requests or 256 MB per batch". (S24, S25) `[m2b]`
- Reply must feel instant → D, `stream=True` → perceived speed. (S13) `[m4]`
- Cost-sensitive, non-urgent batch job → B, `batch=True, cache=True` → about 50% saving plus caching. (S13) `[m4]`
- The Batches discount is version-pinned. S13 states about 50%, but S11 says to confirm it at build time. (S11, S13) `[m4]`


### 2.2 Application Boundary and Surface Behavior — 5% (≈ 3.0 items)

**★ Must know**

- Built-in Explore and Plan subagents skip CLAUDE.md and git status. The general-purpose subagent loads both. (S05) `[m3]`
- Subagents do not inherit skills. List each needed skill in the custom subagent's frontmatter in `.claude/agents`. (S05, S08) `[m3]`
- A skill is a `SKILL.md` file in `.claude/skills`. Its frontmatter says when it applies; its body holds the steps. (S08) `[m3]`
- The description is the matching criterion. A vague description fails to load the skill in every runtime. (S08) `[m3]`
- On the Messages API, a skill runs in Anthropic's code execution container. It needs the code-execution and skills beta headers. (S08) `[m3]`
- In the Agent SDK, `settingSources` controls whether CLAUDE.md and skills load. Set it explicitly. (S08) `[m3]`
- Keep local paths and tools out of skill steps. A local shell-out breaks on the Messages API. (S08) `[m3]`
- A plugin bundles skills, hooks, subagents, and MCP servers into one versioned install from a marketplace. (S08) `[m3]`
- An accelerator is a working build packaged so the next engagement configures it instead of rebuilding it. (S02, S19B) `[m5]`
- Separate customer-specific parts from the reusable core. Expose them as parameters with documented defaults. (S02) `[m5]`
- A template that runs is not yet packaged for reuse. Warning signs: no parameters, no documented assumptions, no bundled eval. (S03) `[m5]`
- Bundle the audit record: data touched, identity acted under, and a log of actions. Without it, the asset stalls at security review. (S02) `[m5]`
- CLAUDE.md and skills are filesystem features of Claude Code and the Agent SDK. A raw Messages API call loads none, so your code must send the text in the system prompt. (M2 S16) `[new-mx]`
- The model reads everything in the request. Keep one history per customer session, because a shared list carries one customer's data to the next. (S12) `[new-mx]`

**Also know**

- Three asset types exist: agent template, MCP server package, eval suite. The wrong type looks reusable but is hard to apply. (S02) `[m5]`
- An agent template bundles the system prompt, tool schemas, and loop. New teams set configuration values; they do not edit the loop. (S02) `[m5]`
- An eval suite ships its dataset and rubric together. It also gates a new model version against a pinned baseline score. (S02) `[m5]`
- Document what code cannot show: environment assumptions, expected inputs, handled failure modes, and the eval that defines "working". (S02) `[m5]`
- Package while the build is fresh. Knowledge of customer-specific values is most expensive to reconstruct after its owners move on. (S03, S19) `[m5]`

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Delegated task must obey CLAUDE.md | general-purpose or custom subagent | Explore, Plan | They skip CLAUDE.md (S05) | `m3` |
| Working setup must reach the whole team | plugin from a marketplace | README of manual steps | One versioned install (S08) | `m3` |
| Agent shared as loose scripts (S02) | Agent template with documented defaults | Copy the scripts per customer | Copies diverge; a template is configured. | `m5` |
| One-off build that nobody will reuse (S02) | Ship it and move on | Full packaging | The overhead is not worth it. | `m5` |
| Reviewer asks about data, identity, and logs (S02) | Bundle the audit log | More demos | Missing audit answers stall the review. | `m5` |
| Conventions or session state must reach a Messages API service | Send the text in the system prompt and build each request from one session | A CLAUDE.md in the repo; one shared `messages` list | The API loads no files, and it reads whatever you send (M2 S16, S12) | `new-mx` |

**Traps**

- A bigger model or a richer description when a skill never loaded. Fix the loading configuration. (S08) `[m3]`
- ★ "It runs, so it is reusable." Running and reusable are different finishing states. (S03) `[m5]`
- Loose scripts look reusable. Customer values hide in many files, so teams copy and diverge. (S02) `[m5]`
- Hardcoding under a deadline is reasonable. The failure is never revisiting it. (S03) `[m5]`
- ★ "The repo has CLAUDE.md, so every surface follows it." Only Claude Code and the Agent SDK load it. (M2 S16) `[new-mx]`

**Names, numbers, exact strings**

- Folders: `.claude/skills`, `.claude/rules/`, `.claude/agents`. Agent SDK option: `settingSources` / `setting_sources`. (S05, S08) `[m3]`

**Course checkpoints and hedged claims**

- S09 Claude Code → `SKILL.md` in `.claude/skills` with a matching description → filesystem discovery. `[m3]`
- S09 Messages API → beta headers; no local files or tools → runs in Anthropic's container. `[m3]`
- S09 headless Agent SDK job → set `settingSources` explicitly → it controls filesystem loading. `[m3]`
- S09 hosted agent reached by ID → agent resource lists the skill; `managed-agents-2026-04-01` header → loads server-side. `[m3]`
- Do not rely on the `settingSources` default. Confirm it against the Agent SDK reference at build time. (S08, S09) `[m3]`
- Managed Agents are "currently" a public beta. They are not currently eligible for ZDR or HIPAA BAA. (S08) `[m3]`
- Check the docs for the current built-in subagent list; it grows over time. (S05) `[m3]`
- S04: hardcoded `repo_path` → `def build_review_agent(repo_path):` and `repo_path=repo_path` → the next team configures, not edits. `[m5]`


### 2.3 Configuration and SDLC Integration — 5% (≈ 3.0 items)

**★ Must know**

- Surfaces: first-party Claude API (1P), Claude Platform on AWS (P-AWS, Anthropic-operated, same-day parity), Amazon Bedrock, Vertex AI, Microsoft Foundry. `[api-facts]`
- Check the availability table before you build. If a feature is missing, use the first-party API or a different approach. `[api-facts]`
- A deny rule beats an allow rule in every mode. An enterprise deny rule cannot be removed by any developer, even in bypass mode. (S02, S20B) `[m3]`
- CLAUDE.md at the project root loads into every session, before your first message. (S05) `[m3]`
- Size is the main CLAUDE.md failure. Each added line reduces the weight of every other line. (S05, S06) `[m3]`
- The customer's existing cloud, identity, and compliance agreements usually decide the platform. Ask first which platform the customer already trusts. (S08) `[m5]`
- The platform answers identity and data location, not your code. (S08) `[m5]`
- Bedrock keeps AWS identity and data inside the customer's AWS boundary. Vertex AI does the same in Google Cloud; both offer regional routing. (S08) `[m5]`
- Claude Platform on AWS uses the customer's AWS account and Anthropic model IDs. Its inference runs outside the AWS boundary. (S08) `[m5]`
- Pin the full model ID, not the alias. An upstream update then becomes a deliberate choice, not a silent production change. (S08, S09) `[m5]`
- Version the prompt and the asset with the code. Keep the prior version available for rollback. (S08) `[m5]`
- Pin and retain together. A pin alone cannot roll back; a retained version behind an alias still drifts. (S10) `[m5]`
- Measure latency from the customer's actual region with their actual payload. A laptop number hides the round-trip penalty. (S11) `[m5]`
- Compliance often ends the debate. A customer certified on one cloud is unlikely to re-certify on another. (S11) `[m5]`
- Per-token rates are broadly aligned. Compare total cost per call, including egress, platform fees, and integration effort. (S11) `[m5]`
- Merge through a pull request that needs a review and passing CI checks. Branch protection enforces both rules. `[swe-foundations]`
- (Claude context) Pin the full model ID in one version-controlled config value, not in literals across many files. `[swe-foundations]`
- (Claude context) Treat prompts as code. Keep them in the repository, give them versions, and review each change in a pull request. `[swe-foundations]`
- CI runs on every pull request: lint, unit tests, integration tests, and the eval suite. A failed gate blocks the merge. `[swe-foundations]`
- Feature flags separate deploy from release. A flag turns a new prompt or model on for some users, and off at once. `[swe-foundations]`
- Plan rollback before release. Keep the prior model ID, prompt version, and build ready to redeploy. `[swe-foundations]`
- A pull request that changes a prompt or a model includes eval results against the baseline. `[swe-foundations]`

**Also know**

- Project `.claude/settings.json` is committed for the team. Local `.claude/settings.local.json` is personal and git-ignored automatically. (S02) `[m3]`
- An AI code review gives findings to triage, not a verdict. Trust findings provable from the diff; test claims about runtime behavior. (S20) `[m3]`
- Document each required environment variable and validate it at install time. Test the install on a clean machine. (S10) `[m3]`
- An in-region cloud platform wins on round-trip latency. The first-party API wins on earliest feature access. (S11) `[m5]`
- In Bedrock, the global-or-regional endpoint choice is the primary residency control. It can also change the cost. (S11) `[m5]`
- Cancel work that nobody needs, for example a stream after the user leaves. This releases connections and workers. `[swe-foundations]`
- Keep branches short-lived and commits small. Do not mix a refactor and a behavior change in one commit. `[swe-foundations]`
- Tag each release, for example `v2.3.0`. A tag is an exact point for a redeploy or a rollback. `[swe-foundations]`
- Blue-green deployment keeps two production environments and moves all traffic in one step. `[swe-foundations]`
- (Claude context) For each call, log the model ID, prompt version, token usage, latency, `stop_reason`, error type, and `request-id`. `[swe-foundations]`
- The model ID and the prompt come from versioned config. `[swe-foundations]`
- Work in small steps and keep the tests green. Commit each step, so you can revert it alone. `[swe-foundations]`
- (Claude context) Put all SDK calls behind one client module. Then the model ID, retries, and logging change in one place. `[swe-foundations]`
- Branch by abstraction: add an interface, build the new code behind it, then switch the callers. `[swe-foundations]`

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| "Must never" run or read X, predictably | explicit deny rule | the `auto` classifier | Deterministic, not a judgment call (S04) | `m3` |
| Control no developer can remove | enterprise `managed-settings.json` deny | user or project settings; CLAUDE.md | Cannot be overridden (S02) | `m3` |
| On AWS; data must stay in the customer's AWS boundary (S08, S10) | Claude in Amazon Bedrock with AWS identity | First-party API with an Anthropic key; Claude Platform on AWS | Only Bedrock keeps identity and data inside the boundary. | `m5` |
| On AWS; wants Anthropic model IDs, lifecycle, and feature parity (S08) | Claude Platform on AWS | Bedrock, when Anthropic's lifecycle is required | Bedrock retirement dates differ from Anthropic's. | `m5` |
| On Google Cloud with a compliance posture there (S08) | Google Vertex AI, regional endpoint | A platform outside the certified cloud | No re-certification is needed. | `m5` |
| No binding cloud or residency constraint; wants the newest capabilities (S08) | First-party Claude API | A cloud platform picked by habit | First-party typically gets features first. | `m5` |
| Customer already runs a product that embeds Claude (S08) | That third-party platform, pinned per its controls | Assumed residency for a regulated customer | The Foundry hosting form decides where inference runs. | `m5` |
| Compliance is pass-or-fail (S11) | The already-certified platform; skip the bake-off | Weighted scoring; the team default | The constraint decides placement alone. | `m5` |
| Procurement needs latency evidence (S11) | Measure from the customer's region with real payloads | Laptop benchmark | A laptop hides the round trip. | `m5` |
| Throwaway prototype that never reaches production (S08) | Moving alias | Full pin-and-retain process | Pinning is for what ships. | `m5` |
| Code from a customer engagement (S05) | Rights and attribution check first; escalate if blocked | Leave licensing to code review | Licensing decides acceptance at all. | `m5` |

**Traps**

- Capitals, repetition, or a bigger window for a diluted rule. Move content out, or use a hook. (S06) `[m3]`
- ★ "It installed cleanly, so it works." Absolute paths and undeclared environment variables fail at run time. (S10) `[m3]`
- A `~/` shortcut or a network-drive path as the fix. Both still depend on one machine's layout. (S11) `[m3]`
- ★ "On AWS" is not "inside the AWS boundary". Claude Platform on AWS runs inference outside it. (S08) `[m5]`
- An Anthropic API key, or the first-party API, moves identity and data outside the AWS boundary. (S10) `[m5]`
- Re-measuring from the right region is only half the fix. The platform itself must change. (S13) `[m5]`

**Names, numbers, exact strings**

- Rule strings: `Bash(npm run:*)`, `Bash(rm:*)`, `Bash(git push:*)`, `Read(.env.production)`. `"defaultMode"` sits inside `"permissions"`. (S04, S19) `[m3]`
- CLAUDE.md: an 847-line file buried the rule on line 347. The glossary risk threshold is roughly 200–300 lines. (S06, S20B) `[m3]`
- ★ `claude-haiku-4-5` is a convenience alias (pre-4.6 example). `claude-haiku-4-5-20251001` is a pinned snapshot. (S08) `[m5]`
- From Claude 4.6, the model ID alone pins a snapshot. Earlier models need a date suffix. (S08) `[m5]`
- `claude-opus-4-8` is the Claude API ID format, also used by Claude Platform on AWS. (S04, S08) `[m5]`
- `us.anthropic.claude-opus-4-8` is the pinned Bedrock ID in the S18 fix ("the anthropic. prefix"). (S10, S18) `[m5]`
- Claude in Amazon Bedrock uses the Messages API at `/anthropic/v1/messages`. (S08) `[m5]`
- Claude on Amazon Bedrock (legacy) uses `InvokeModel`/`Converse` with ARN-versioned identifiers. Choose it for integrations not yet migrated. (S08) `[m5]`
- ★ Six platforms: first-party API; Claude Platform on AWS; Claude in Amazon Bedrock; Claude on Amazon Bedrock (legacy); Vertex AI; third-party. (S08, S19B) `[m5]`
- Microsoft Foundry: Hosted on Azure (currently Opus 4.8, Sonnet 5, Haiku 4.5) or Hosted on Anthropic (all other Foundry Claude models). (S08) `[m5]`
- Bedrock and Vertex AI: "Partner retirement dates differ from Anthropic's schedule." (S08) `[m5]`
- S13 trace: `platform_selected = "team_default"`, laptop 180ms, `eu-west`, 12 KB payload, EU-only, REJECTED. (S13) `[m5]`
- Claude Cookbook: a GitHub repository of "self-contained single- or multi-pattern" reference implementations. (S05) `[m5]`

**Course checkpoints and hedged claims**

- The direct Anthropic API does not currently provide EU data residency. Use Bedrock or Vertex with a pinned region. (S16) `[m2a]`
- FedRAMP routes "as of publish time": C4G, Bedrock GovCloud, and Vertex AI Assured Workloads. Verify at trust.anthropic.com. (S16) `[m2a]`
- The Files API is in beta and is not on Bedrock or Vertex AI. Verify it for your platform. (S24) `[m2b]`
- S04 Part 1: auto-approve edits, no destructive shell, never read `.env.production` → Pieces C and D → C denies `Bash(rm:*)`, `Bash(git push:*)`; D denies `Read(.env.production)`. `[m3]`
- S18/S19: `bypassPermissions` → `acceptEdits`; absolute path → `$CLAUDE_PROJECT_DIR/...`; inline key → `${WAREHOUSE_MCP_TOKEN}` → one lens per layer. `[m3]`
- S07-C: engagement fix to a Cookbook example → that example's own repository, after a rights check → licensing can block the merge. `[m5]`
- S10, AWS with residency and rollback → Bedrock, AWS identity, pinned full ID, retained prior version → the minimal set. `[m5]`
- S13, rejected for EU-only residency → re-measure from EU-west; switch to a platform meeting EU-only → parser or caching fixes miss. `[m5]`
- S17/S18, three planted defects → parameterize `repo_path`, pin `us.anthropic.claude-opus-4-8` and retain, wrap `treat_as_data(fetched)` → one fix per layer. `[m5]`
- Model IDs and the 4.6+ pin convention: verify them at platform.claude.com at build time. (S04, S08) `[m5]`
- Claude in Amazon Bedrock has "broad feature parity", but a features-not-supported list exists. Check feature needs in the Bedrock docs. (S08) `[m5]`
- Foundry hosting forms and the model split can change. Confirm them, and residency per model, with Microsoft. (S08, S11) `[m5]`
- The first-party API "may not offer EU data residency". Confirm regional coverage at platform.claude.com. (S11) `[m5]`
- Pin formats and partner retirement dates: "Confirm at publish time." (S08) `[m5]`
- Pricing: "Confirm the current pricing pages at scoping." The Bedrock endpoint choice "can affect cost". (S11) `[m5]`
- "Typically" claims: first-party gets features first; Bedrock and Vertex AI satisfy regional residency; EU-only needs Bedrock or Vertex AI. (S08, S11, S14) `[m5]`
- The course does not explain the `us.` in `us.anthropic.claude-opus-4-8`. (outside course: `us.` marks a US cross-region inference profile; check it against residency.) (S18) `[m5]`


### 2.4 Integration Resilience — 5% (≈ 3.0 items)

**★ Must know**

- Every request needs `model`, `max_tokens`, and `messages`. A missing one returns 400 `invalid_request_error`. `[api-facts]`
- `message_delta` → Message-level updates: `stop_reason` and usage. `[api-facts]`
- Tool input streams as `content_block_start`, then `input_json_delta` fragments, then `content_block_stop`. `[api-facts]`
- The Python SDK raises `ValueError` for a non-streaming request that it estimates will take over about 10 minutes. Stream, or set `timeout` explicitly. `[api-facts]`
- Default to streaming. `get_final_message()` gives the complete response with timeout protection. `[api-facts]`
- 400 → `invalid_request_error` → No → Bad JSON or parameters, bad message order, input over the context window → Fix and validate the request `[api-facts]`
- 413 → `request_too_large` → No → Body too large, for example images → Resize images, truncate history, split documents `[api-facts]`
- 429 → `rate_limit_error` → Yes, except a spend-cap 429 → RPM, ITPM, or OTPM limit; monthly spend cap → Back off; honor `retry-after` `[api-facts]`
- 500 → `api_error` → Yes → Anthropic service issue → Retry with exponential backoff `[api-facts]`
- 529 → `overloaded_error` → Yes → API temporarily overloaded → Back off, spread requests, queue, or try another model `[api-facts]`
- Input over the context window is 400 `invalid_request_error` (`prompt is too long`), not 413. `[api-facts]`
- A spend-cap 429 has no `retry-after` header, and `error.details.error_code` is `enforced_spend_limit_reached`. Retries fail until access resumes. `[api-facts]`
- Catch typed exceptions, not message strings: `BadRequestError`, `AuthenticationError`, `PermissionDeniedError`, `NotFoundError`, `RateLimitError`, `InternalServerError`, `APIConnectionError`. `[api-facts]`
- Order `except` clauses from the most specific subclass to the base class (`APIStatusError`). A single catch-all discards the error category. `[api-facts]`
- The Python SDK retries connection errors, 408, 409, 429, and >=500 with exponential backoff. The default is `max_retries=2`; `0` turns retries off. `[api-facts]`
- In custom retry code, do not retry 4xx errors other than 429. Fix the request. `[api-facts]`
- The default request timeout is 10 minutes. On timeout, the SDK raises `APITimeoutError` and retries per `max_retries`. `[api-facts]`
- `errored`, error type `invalid_request_error` → Validation error: fix the request, then retry. `[api-facts]`
- An official SDK is a thin convenience layer over the same REST API. It handles auth, request building, retries, and parsing. Same API, same model. (S05) `[m1]`
- Batch suits offline pipelines, eval runs, and bulk jobs where nobody waits. A synchronous loop at that volume hits rate limits. (S05, S06, S07) `[m1]`
- A stream ending is not a message completing. Only `message_stop` means the message is whole. (S11) `[m2a]`
- Tool input arrives as partial JSON across `content_block_delta` events. Parse it and run the tool only after `content_block_stop`. (S10) `[m2a]`
- Append a streamed turn to history only after `message_stop`. On interruption, discard the partial turn and retry from the last complete turn. (S10, S12) `[m2a]`
- Commit a streamed turn to history only after `message_stop`. On an interrupted stream, discard the partial turn and retry from the last complete turn. (S23, S27) `[m2b]`
- Inline base64 fits one-off images. The Files API fits assets that you reuse across requests or across conversation turns. (S24, S26) `[m2b]`
- Chunking a list and looping over the synchronous API is not batching. It makes the same number of calls and hits the same rate limits. (S25) `[m2b]`
- Ask one question about each failure: would the same request plausibly work later? Yes means retriable; no means terminal. (S08) `[m4]`
- Retry with exponential backoff, jitter, a cap, and limited attempts. Immediate retries deepen a rate limit. (S09, S10) `[m4]`
- The Anthropic SDKs already retry transient failures with backoff. A second retry loop around them multiplies attempts against the limit. (S08) `[m4]`
- (Claude context) The official SDKs are thin layers over that REST API. They handle auth, request building, retries, typed errors, and parsing. `[swe-foundations]`
- An idempotent method has the same effect if you send it once or many times. `GET`, `PUT`, and `DELETE` are idempotent; `POST` is not. `[swe-foundations]`
- To retry a `POST` with side effects safely, send an idempotency key. The server detects the repeat and returns the first result. `[swe-foundations]`
- (Claude context) Make side-effecting tools idempotent, for example refunds. Executors and agent loops retry, so one action can arrive twice. `[swe-foundations]`
- (Claude context) Retry `429` `rate_limit_error`, `500` `api_error`, and `529` `overloaded_error`. Do not retry `400`, `401`, `402`, `403`, `404`, or `413`. `[swe-foundations]`
- The `retry-after` header gives the wait in seconds or as an HTTP date. Honor it before your own backoff value. `[swe-foundations]`
- Bound concurrency with a semaphore, a worker pool, or a queue. Set the limit from your rate limits (RPM, ITPM, OTPM). `[swe-foundations]`
- (Claude context) An unbounded `asyncio.gather()` over thousands of prompts sends one burst, and the burst causes `429` errors. `[swe-foundations]`
- Retry transient faults with capped exponential backoff plus random jitter. Jitter stops clients from retrying together in a retry storm. `[swe-foundations]`
- (Claude context) The SDKs already retry `429` and `5xx` with backoff (default `max_retries=2`). Do not add a second retry loop. `[swe-foundations]`
- Retryable errors (`429`, `5xx`, network) and other `4xx` errors take separate paths. No handler swallows an error. `[swe-foundations]`

**Also know**

- `content_block_start` → A new `text`, `thinking`, or `tool_use` block begins. `[api-facts]`
- `content_block_delta` → Incremental content: `text_delta`, `thinking_delta`, or `input_json_delta`. `[api-facts]`
- `content_block_stop` → The block is complete. `[api-facts]`
- `message_stop` → The message is complete. Fires once, at the end. `[api-facts]`
- An interrupted stream can leave incomplete content. Wrap the whole stream to catch `APIConnectionError`, `RateLimitError`, and `APIStatusError`. `[api-facts]`
- 402 → `billing_error` → No → Billing or payment problem → Do not retry `[api-facts]`
- In Python, `APIConnectionError` (no response) is a sibling of `APIStatusError`. Every `APIStatusError` subclass exposes `.type`, the error type string. `[api-facts]`
- `client.with_options(timeout=..., max_retries=...)` overrides one call without changing the client. `anthropic.Timeout(...)` sets separate `connect`, `read`, and `write` limits. `[api-facts]`
- (model-specific) Some 400s never clear on a retry of the same body. An example is a thinking block "bound to a different conversation". `[api-facts]`
- `errored`, other error type → Server error: safe to retry. `[api-facts]`
- Files API, code execution → Yes → Yes → No → No → Hosted on Anthropic only `[api-facts]`
- Read `stop_reason` from `message_delta` before the loop continues. Only `tool_use` means the tool path. (S10) `[m2a]`
- PDFs use a `document` block, not an `image` block. The source can be base64, a URL, or a Files API `file_id`. (S24) `[m2b]`
- If you are unsure, treat the error as terminal and raise it. A wrong "retriable" label hammers the service and hides the cause. (S08) `[m4]`
- Honor `retry-after` when it is present. Fall back to exponential backoff only when the header is absent. (S08, S10) `[m4]`
- A timeout is usually retriable. Repeated timeouts on expensive requests mean you must fix the request. (S08) `[m4]`
- Give retries one owner. Use SDK retries plus app fallbacks, or turn SDK retries down and own the whole path. (S08) `[m4]`
- A stream that breaks mid-response is a transient failure. Retry the whole request and never pass partial output on. (S11) `[m4]`
- (Claude context) The SDK and raw REST reach the same API and the same model. The SDK does not raise your rate limits. `[swe-foundations]`
- Status-code classes: `2xx` success, `3xx` redirection, `4xx` client error (fix the request), `5xx` server error (often transient). `[swe-foundations]`
- (Claude context) A spend-cap `429` has no `retry-after` header, and retries fail until access resumes. Alert a person instead. `[swe-foundations]`
- Set a timeout on every network call. Without one, a stuck call can block a worker for an unlimited time. `[swe-foundations]`
- (Claude context) The Python SDK default timeout is 10 minutes. It refuses a non-streaming call that it expects to take longer, so stream long generations. `[swe-foundations]`
- Stacked retry layers multiply calls: 5 outer attempts × 3 SDK attempts = 15 calls per user request. `[swe-foundations]`
- Give each operation an overall deadline. After the deadline, stop retrying and return a clear error. `[swe-foundations]`
- (Claude context) Events: `message_start`; then `content_block_start`, `content_block_delta`, `content_block_stop` per block; then `message_delta` (with `stop_reason`) and `message_stop`. `[swe-foundations]`
- There is one retry layer, with backoff, a cap, and a timeout. `[swe-foundations]`
- Side-effecting tools are idempotent and use least privilege. Destructive actions need human approval. `[swe-foundations]`

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Thousands of inputs, offline, lowest cost | Message Batches API, then poll | Sync loop; streaming; bigger window | Batch trades latency for cost; the loop hits rate limits (S06, S07) | `m1` |
| Same image or PDF in every request | Files API `file_id` | Inline base64 on every call | Base64 resends the full payload each time (S26) | `m2b` |
| One-off screenshot in one request | Inline base64 | Files API upload | An upload adds a round trip for one use (S26) | `m2b` |
| Image used across many conversation turns | Files API | Inline base64 | A `file_id` adds no payload weight as history grows (S24) | `m2b` |
| Image behind auth or a short-expiry signed link | Inline base64 or Files API | URL reference | The URL must be stable, public, and reachable at fetch time (S24) | `m2b` |
| Nightly image classification against a fixed taxonomy | Files API + Message Batches API + structured output | Synchronous loop with base64 in each request | No re-uploads, latency absorbed, machine-readable output (S24) | `m2b` |
| `429`, `529`, or `5xx` | Capped backoff with jitter; honor `retry-after` | Immediate retry loop | The cause is transient. (S08) | `m4` |
| `400`, `401`, `403`, or `404` | Fail fast, fix the input, surface the error | Any retry | The same request fails the same way. (S08) | `m4` |
| HTTP `200` with `stop_reason: "refusal"` | Raise to the caller and log | Retry, or store as output | It is a content decision, not a fault. (S08) | `m4` |

**Traps**

- ★ "Retry the same request" after a validation error. A corrupted turn in history fails again on every retry. (S11) `[m2a]`
- A tool-use error on a retry looks like a schema bug. Its real cause can be a half-built block from a dropped stream. (S27) `[m2b]`
- Retries or a code rollback for an OAuth redirect URI mismatch. The cause is per-host registration. (S16) `[m3]`
- ★ `time.sleep(0)` in a retry loop. Instant retries count as new requests and deepen the limit. (S09, S10) `[m4]`
- `except Exception` around a retry. It also retries terminal `400` errors that will fail the same way. (S10, S17) `[m4]`

**Names, numbers, exact strings**

- ★ Stream events in order: `message_start`, `content_block_start`, `content_block_delta`, `content_block_stop`, `message_delta`, `message_stop`. (S10) `[m2a]`
- S09 error: `invalid_request_error` with "tool_result block references unknown tool_use_id". (S09) `[m2a]`
- Interruption error: `StreamInterruptedError("Discarding partial turn; retry from last complete turn.")`. (S23) `[m2b]`
- Retriable: `429` rate limit, `529` overloaded, `500`, `502`, `503`, `504`. Terminal: `400`, `401`, `403`, `404`. (S08) `[m4]`
- `529` reflects Anthropic-side load. It is not a rate-limit signal. (S08) `[m4]`
- `retry-after` comes on `429` and `529` responses. It is the authoritative wait time. (S08) `[m4]`
- Model-answer backoff: `min(cap, 2 ** attempt) + random.uniform(0, 1)`, with `cap=30` and `max_attempts=5`. (S10) `[m4]`
- Stream events: `content_block_start`, `content_block_delta`, `input_json_delta` with `partial_json`, `text_delta`, and `message_stop`. (S11) `[m4]`

**Course checkpoints and hedged claims**

- Handler appends the turn even without `message_stop` → append only if `stop_seen`, else raise `StreamInterruptedError` → only complete turns enter history. (S12) `[m2a]`
- Bug 2, streaming: commit before `message_stop`, thinking stripped → keep all blocks, append only if `stop_seen`, else raise → partial blocks and lost thinking break requests. `[m2b]`
- S26 item 1: reference diagram in every request → Files API → base64 resends the payload on every call. `[m2b]`
- S26 item 2: one-off UI-bug screenshot → inline base64 → a Files API upload adds a round trip for one use. `[m2b]`
- S26 item 3: classify 5,000 feedback responses → Message Batches API → synchronous calls run in sequence or need thousands of connections against rate limits. `[m2b]`
- Judge bands → 1–3 misses content, 4–7 partial, 8–10 complete and faithful → anchors stop the drift. (S04) `[m4]`
- Retry loop with `time.sleep(0)` and `except Exception` → honor `retry-after`, capped backoff, fail fast on terminal codes → instant retries deepen limits. (S10) `[m4]`
- Defect 2: `time.sleep(0)` on every exception → `call_with_retry` with backoff and terminal checks → stops deepening the limit. (S17, S18) `[m4]`
- Rate-limit header names and limit values are version-pinned. Confirm them at build time. (S08) `[m4]`


---

## Domain 1: Agents and Workflows — 17% (≈ 10.2 items)

**In one breath:** Workflow when the path is known; agent when the model must choose the path. Subagents isolate context. Hooks give deterministic control. Know the loop, memory scope, human-in-the-loop, and managed vs self-hosted.


### 1.1 Architecture and Runtime Selection — 5.667% (≈ 3.4 items)

**★ Must know**

- First ask whether the problem needs an agent. Progress from one API call to a workflow, then to an agent. (S16) `[m2a]`
- An agent where a workflow suffices adds complexity, not capability. A workflow where an agent is needed breaks on unexpected input. (S16) `[m2a]`
- Use a workflow when you can write the exact steps in code. Use an agent when you know the goal and the tools, but not the path. (S27) `[m2b]`
- The pattern uses about 15x the tokens of a normal chat, because each subagent spends its own tokens. (S11, S12) `[m4]`
- Fan out only when the task splits into independent parts. Coupled work, such as coding, fits one agent with good context. (S11, S12) `[m4]`

**Also know**

- A wrong pattern choice shows up only in production. Unneeded agents add context cost; workflows that should be agents break on off-path input. (S27) `[m2b]`
- A subagent handles a discrete subtask and returns its results to the orchestrator. (S28) `[m2b]`
- In orchestrator-worker, a lead plans, subagents work in parallel in their own contexts, and the lead synthesizes. (S11) `[m4]`
- Use a capable lead with cheaper subagents. This cuts the multiplier and keeps coordination quality. (S11) `[m4]`
- Each subagent needs its own retry, backoff, and fallback. One stalled subagent can stall the synthesis. (S11) `[m4]`

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Steps listable in code; step-level guardrails matter | Workflow | Agent | An agent adds only complexity (S16) | `m2a` |
| Goal and tools known; path and inputs vary | Agent | A workflow with dozens of branches | The path cannot be enumerated (S16) | `m2a` |
| Steps can be written in code | Workflow | Agent | An agent adds context cost and transcript-only behavior (S27) | `m2b` |
| Goal and tools known; path unknown | Agent | Workflow | A workflow breaks on the first off-path input (S27) | `m2b` |
| Research that splits into independent parts | Orchestrator-worker with a large lead and small workers | One sequential agent | Parallel exploration pays for the multiplier. (S11, S13) | `m4` |
| Coupled task where each step needs the last | Single agent with good context | Parallel fan-out | Subagents wait, and cost multiplies. (S12) | `m4` |

**Traps**

- ★ "Parallel agents finish sooner." On coupled work, the bill multiplies and quality barely moves. (S12) `[m4]`

**Names, numbers, exact strings**

- Orchestrator-worker: about 15x tokens. A 10,000-token single-agent answer becomes about 150,000 tokens. (S11) `[m4]`

**Course checkpoints and hedged claims**

- Single-fact lookup in a stable corpus → C, `retrieval="fetch_once"` on a small model → no iteration is needed. (S13) `[m4]`
- Broad research in independent parts → A, `orchestrator_worker(lead=LARGE, workers=SMALL, n=5)` → parallel exploration. (S13) `[m4]`
- The 15x figure comes from Anthropic's internal research evals, with a Claude Opus 4 lead and Claude Sonnet 4 subagents. Treat it as a reported case. (S11) `[m4]`


### 1.2 Agent SDK Construction and Hooks — 5.667% (≈ 3.4 items)

**★ Must know**

- Choose the wiring path by deployment and compliance constraints, not by prototype speed. (S16) `[m2a]`
- Managed Agents sessions are stored server-side. PHI or ZDR work goes to the Agent SDK or a raw loop on a covered configuration. (S16) `[m2a]`
- Put a human-in-the-loop check before any irreversible tool call. Ask: what is the worst outcome without a human check? (S16, S17) `[m2a]`
- A hook's `matcher` selects tool names. A `Bash` matcher never fires for Write or Edit. Match the tools that carry the data you check, such as `"Write|Edit"` for `file_path`. (S05) `[new-mx]`
- On `PreToolUse`, exit code `2` blocks the call, and so does a JSON `permissionDecision` of `deny`. Exit `1` is a non-blocking error. A `PostToolUse` hook cannot block, because the tool already ran. (S05; the rest is outside course: code.claude.com hooks reference) `[new-mx]`
- In the Agent SDK, `allowed_tools` only pre-approves. Unlisted tools stay available, and `bypassPermissions` approves them too. For a read-only agent, pair the list with `dontAsk`. (outside course: code.claude.com agent-sdk permissions) `[new-mx]`
- An `AgentDefinition` needs `description` and `prompt`. If you omit `tools`, the subagent inherits every tool. List `tools` to restrict it. (outside course: code.claude.com agent-sdk subagents) `[new-mx]`

**Also know**

- (beta) The SDK tool runner runs this loop. It supports approval gates, result changes, streaming, and a `max_iterations` cap. `[api-facts]`
- Approval gates do not need a manual loop. Use a manual loop only for control the runner does not expose, such as a custom transport. `[api-facts]`
- In the Agent SDK, your code still executes the tools. Set `settingSources` explicitly; do not rely on its default. (S16) `[m2a]`
- Scope the system prompt to the task and the registered tools. Never describe a tool that the agent does not have. (S16) `[m2a]`
- Add a loop branch between "proposed change ready" and "write committed". A passing file validation does not prove the write is safe. (S17) `[m2a]`
- The Claude Agent SDK gives you the agent loop that powers Claude Code. The Anthropic SDK is a thin API wrapper with no agent loop. (S28) `[m2b]`
- In the Agent SDK, `settingSources` controls whether filesystem settings, such as CLAUDE.md, load. Set it explicitly; do not rely on a default. (S19) `[m2b]`
- The Agent SDK runs the same loop without an interactive session, under the same permission model and deny rules. (S20B) `[m3]`

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Full control of every step | Raw Messages API loop | A hosted loop | You own every part (S16) | `m2a` |
| Claude Code's loop in your own Python or TypeScript process | Agent SDK | Rebuilding the loop | The SDK supplies loop and context (S16) | `m2a` |
| Runs of minutes or hours; managed sandbox; no PHI or ZDR | Claude Managed Agents | Building the loop and sandbox yourself | Anthropic runs both (S16) | `m2a` |
| PHI or ZDR requirement | Agent SDK or raw loop on a covered configuration | Managed Agents | Server-side session state (S16) | `m2a` |
| Tool can write, delete, or send in production | HITL check before the call | Validation-only exit; a prompt warning | The action is irreversible (S16, S17) | `m2a` |
| A hook must stop a file edit or a command | `PreToolUse`, a matcher on the tools that carry the path, and exit `2` or a `deny` decision | `PostToolUse`; exit `1`; a `Bash` matcher for file tools | Only an earlier event with a blocking result stops the call (S05) | `new-mx` |

**Traps**

- ★ "`allowed_tools` makes the agent read-only." It only pre-approves. Use `dontAsk`, or remove tools with `disallowed_tools`. (outside course: code.claude.com agent-sdk permissions) `[new-mx]`
- ★ A hook that prints a warning, or that ends with `exit 1`, or that sits on `PostToolUse`. None of them blocks the call. (S05, S07) `[new-mx]`

**Names, numbers, exact strings**

- `settingSources`: `["user", "project", "local"]` matches the Claude Code CLI; `[]` runs fully isolated. (S16) `[m2a]`
- Managed Agents beta header: `managed-agents-2026-04-01`. (S16) `[m2a]`
- HITL points: before a destructive call (high), after a planning step (medium), on unexpected output (variable). (S16) `[m2a]`
- Agent SDK packages: `@anthropic-ai/claude-agent-sdk` (TypeScript) and `claude-agent-sdk` (Python). (S28) `[m2b]`
- SDK hook registration: `hooks={"PreToolUse": [HookMatcher(matcher="Write|Edit", hooks=[callback])]}`. A callback returns `permissionDecision` of `allow`, `deny`, `ask`, or `defer`, plus `permissionDecisionReason`. (outside course: code.claude.com agent-sdk hooks) `[new-mx]`

**Course checkpoints and hedged claims**

- The `settingSources` default: confirm it against the Agent SDK reference at build time. (S16) `[m2a]`
- Managed Agents is a public beta and is "not currently eligible" for ZDR or a HIPAA BAA. Verify at publish. (S16) `[m2a]`
- The course does not state the `settingSources` default. Confirm it in the Agent SDK reference at build time. (S19) `[m2b]`


### 1.3 Agent Pattern Diagnosis — 5.667% (≈ 3.4 items)

**★ Must know**

- `pause_turn` → The server-side tool loop hit its limit (default 10 iterations). → Append the assistant content and re-send. Add no "Continue." message. `[api-facts]`
- Manual loop: call the API, run the tools, append the results, and repeat until `stop_reason` is `end_turn`. `[api-facts]`
- Append the full `response.content`, not only its text. It keeps the `tool_use` blocks that your results answer. `[api-facts]`
- A bigger window does not solve an oversized task. Decompose it, and give each subagent only the context it needs. (S13) `[m2a]`
- Define exit conditions in the loop. The stop must not depend on Claude volunteering to stop. (S16) `[m2a]`
- Choose the memory scope at design time, from the shape of the session. Do not choose the scope that is easiest to write. (S19, S27) `[m2b]`
- Summarized memory cuts token cost, but it loses each detail that the summarizer prompt did not keep. It needs a well-specified summarizer prompt. (S19) `[m2b]`
- Do not concatenate all prior transcripts in-context. Persist history in external storage, and inject only a summary or the relevant subset at session start. (S20, S23) `[m2b]`
- A Skill (`SKILL.md`) loads on demand when a request matches its description. At startup, only its name and description load. (S19) `[m2b]`
- A subagent starts clean, without the parent's conversation history or Skills. List each Skill that the subagent needs in its configuration. (S19, S28) `[m2b]`

**Also know**

- Cap `pause_turn` resumes with a `max_continuations` limit (for example, 5) to prevent infinite loops. `[api-facts]`
- Programmatic tool calling runs tool calls inside a script in the code-execution container. Only the final output enters Claude's context. `[api-facts]`
- Context editing (beta) prunes stale tool results. Compaction (beta) summarizes near the limit. Memory keeps state across sessions. `[api-facts]`
- A subagent gets a scoped task, minimum context, relevant prior results, its tools, and clear exit conditions. It returns a summary. (S13) `[m2a]`
- External storage keeps state across sessions, users, and agent instances. It adds retrieval latency and read/write code. (S19) `[m2b]`
- Stateless memory has no overhead. It fits jobs that finish and close, and pipelines with fully independent sessions. (S19) `[m2b]`
- In the Claude Code CLI, CLAUDE.md loads into every session, whatever the task. That is a fixed overhead per session. (S19) `[m2b]`

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Exploration floods the context; the answer is short | Subagent handoff | A bigger context window | Only a summary returns (S13) | `m2a` |
| Same user across days; each session resumes the last one | External storage | In-context memory | In-context state resets when the session ends (S21) | `m2b` |
| Self-contained job that finishes and terminates | Stateless | External storage | Storage adds latency and code for state that nobody reuses (S21) | `m2b` |
| One long session that never resumes; exact detail matters | In-context memory | Summarized memory; external storage | A summary drops exact detail; storage is overhead (S21) | `m2b` |
| Conversation outgrows the window before it ends | Summarized memory | Full in-context replay | Lower token cost; you accept the loss of detail (S19) | `m2b` |
| Instructions for a recurring subset of tasks | Skill (`SKILL.md`) | CLAUDE.md; in-context instructions | A Skill loads only when its description matches (S19) | `m2b` |

**Traps**

- ★ "Use a bigger context window." The course says a bigger window does not solve an oversized task. (S13) `[m2a]`
- One long development session hides the memory problem. Many short production sessions with accumulated state expose it. (S20) `[m2b]`
- Summarized memory in a code-heavy session drops the exact detail that the developer still needs. (S21) `[m2b]`
- External storage for a one-off job breaks nothing, but every run pays latency and code cost. (S21) `[m2b]`

**Names, numbers, exact strings**

- Loop checklist: tools registered, prompt scoped, loop implemented, HITL point defined, exit conditions defined. (S16) `[m2a]`
- `SKILL.md`: a frontmatter block with a name and a description, then the instructions. (S19) `[m2b]`
- Skills on the Messages API need two beta headers: `code-execution-2025-08-25` and `skills-2025-10-02`. (S19) `[m2b]`
- Memory refactor time: about one hour under production pressure, about twenty minutes at design time. (S27) `[m2b]`

**Course checkpoints and hedged claims**

- S21 item 1: same user, daily check-ins for two weeks → external storage → in-context state resets, so each session starts as a first contact. `[m2b]`
- S21 item 2: document formatter, independent jobs → stateless → storage adds latency and code for state that nobody reuses. `[m2b]`
- S21 item 3: multi-hour coding session that does not continue → in-context → a summary drops code detail; storage is overhead. `[m2b]`
- Bug 4, memory: all prior transcripts concatenated → external storage plus a summary at session start → the window fills by session four or five. `[m2b]`
- Skills on the Messages API are in beta and run in the code execution container. Confirm headers, availability, and runtime before production. (S19) `[m2b]`
- Inconsistency: the memory refactor is "a few hundred lines" and "one-hour", yet it "took significantly longer" than at design time. (S19, S20, S27) `[m2b]`
- Inconsistency: the summarized-memory row says "at the start of the next session", but its use case is one conversation that outgrows the budget. (S19) `[m2b]`


---

## Domain 6: Prompt and Context Engineering — 15% (≈ 9.0 items)

**In one breath:** Fix format with examples and schemas, not more words. Keep context lean: prune tool output, compact, isolate. Ground answers in supplied documents, cite them, and allow "not found". Treat model output as untrusted: validate, parse defensively, check `stop_reason`.


### 6.1 Context Management for Long-Running Sessions — 3.75% (≈ 2.2 items)

**★ Must know**

- Every tool result stays in the window for the session. Decide in advance what enters, what gets summarized, and what never enters. (S13) `[m2a]`
- The API never silently truncates old content. Your application must trim or summarize history itself. (S13) `[m2a]`
- Context crowding looks like a tool-selection failure. If selection degrades after a fixed number of turns, check the window before the schema. (S14, S15) `[m2a]`
- Prune tool outputs after use, and compact before the budget fills. (S14) `[m2a]`
- In-context memory makes every call larger, because the model re-reads the full conversation on each turn. The bill scales with session length. (S19) `[m2b]`
- Before you make in-context memory the default, measure the state size per session. Count history, system prompt, and tool schemas against the context limit. (S20) `[m2b]`
- Images and PDFs use context budget before Claude reads any prompt text. Run the formula on the largest production input, not on test thumbnails. (S24, S27) `[m2b]`
- Production tool outputs run three to five times longer than development fixtures. They spend the context budget faster than anything else. (S27) `[m2b]`
- If tool selection degrades after a fixed number of turns, look at the context window first, not the schema. (S27) `[m2b]`
- A subagent starts in a clean, separate context and returns only its output. It inherits no history, loaded files, or session state. (S05) `[m3]`

**Also know**

- Measure a tool result's token cost against the largest real input before you ship. (S14) `[m2a]`
- A manual compaction summarizer must name what to keep: modified file paths, decisions, and errors with resolutions. (S13) `[m2a]`
- Claude Code defers MCP tool definitions and loads only those a task needs. Connect only the servers you need. (S12) `[m3]`
- Trim context and remove unneeded tool output. Every prompt token adds cost. (S11) `[m4]`

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Selection degrades after a fixed number of turns | Prune tool output; compact before the cap | Description fixes; higher `max_tokens` | Crowded context (S14, S15) | `m2a` |
| Same feature, near the ceiling | Compaction with a specific summarizer prompt | Clearing | Keeps learned knowledge (S13) | `m2a` |
| The next task is unrelated | Clearing (`/clear`, or a new API session) | Compaction | Old context adds bias (S13) | `m2a` |
| Stable corpus with simple lookups | Retrieval index (fetch once) | Iterative search | Inspectable and testable (S13) | `m2a` |
| Changing corpus or multi-step questions | Iterative search across rounds | Owning an index | No index to keep in sync (S13) | `m2a` |
| Image pipeline over the token budget | A resize step, found at design time | A fix after deployment | Visual tokens fill the context before any text (S24) | `m2b` |
| Window fills by session four; results are incomplete | External storage + inject the relevant subset | A tool-description rewrite | The cause is memory architecture, not tool selection (S20) | `m2b` |

**Traps**

- ★ "Increase `max_tokens`" for a context problem. It controls output length, not how much context Claude reads. (S15) `[m2a]`
- ★ Test thumbnails hide the production cost. A high-resolution original on the newest models can cost many times more. (S27) `[m2b]`
- Pipelines with several large images per request exceed token limits at scale. Measure on production-scale inputs before you build. (S24) `[m2b]`
- ★ Incomplete results at session four looked like a tool selection failure. The real cause was the memory architecture. (S20) `[m2b]`
- Do not assume the window will be large enough. Early-turn measurements hide how fast cost grows later. (S19) `[m2b]`

**Names, numbers, exact strings**

- Claude Code: `/compact` and `/clear`. API: server-side compaction, manual summarization, or a new session. (S13) `[m2a]`
- Production tool outputs often run three to five times longer than test fixtures. (S13) `[m2a]`
- S14 case: 40k team cap; about 800 to 3,200 tokens per call; cap reached at turn 8. (S14) `[m2a]`
- Ten high-resolution screenshots use about as much context as a detailed system prompt. (S24) `[m2b]`
- Postmortem: injected history passed 40,000 tokens by session four. With system prompt and tool schemas, over 45,000 tokens went before the first productive turn. (S20) `[m2b]`
- A 50-turn test session can hit the ceiling at turn eight in production. (S27) `[m2b]`
- Opt-in upfront MCP tool loading applies when definitions fit in about 10% of the context window. (S12) `[m3]`

**Course checkpoints and hedged claims**

- Correct picks on turns 1–4, wrong from turn 5 → prune `fetch_policy_document` results and compact before turn 5 → output crowds instructions; `max_tokens` is the wrong parameter. (S15) `[m2a]`
- Window sizes: at least 200k on current API models; 1M on the newest flagships. S14 prose names Fable, but its table names Opus and Sonnet. (S14) `[m2a]`
- Server-side compaction in the API is a beta strategy. (S13) `[m2a]`
- The gain of agentic search over a retrieval index is a version-pinned figure. Confirm it at build time. (S13) `[m2a]`
- "Pruning" means a rewind to an earlier message in S13. In S14 and S15, it means dropping used tool outputs. (S13, S14) `[m2a]`


### 6.2 Prompt Revision — 3.75% (≈ 2.2 items)

**★ Must know**

- Diagnose the failure type before you re-prompt. Then add the one technique that matches it. (S02) `[m2a]`
- Wrong shape, such as prose instead of a label or JSON, means a missing output constraint. (S02) `[m2a]`
- Scope drift or tone shift that grows over turns means an underspecified system prompt. (S02) `[m2a]`
- Right task but invented structure means you need few-shot examples. Examples show a pattern that a description cannot pin down. (S02) `[m2a]`
- Longer is not better. The model matches output length and style to the input, so a verbose prompt adds latency, not accuracy. (S03) `[m2a]`

**Also know**

- Clean output on tested inputs but a break on a variant means no constraint covers that variant. Name it, or add an example for it. (S02) `[m2a]`
- Use XML tags when a prompt mixes instructions with input data. Descriptive names such as `<my_code>` and `<docs>` work best. (S02) `[m2a]`
- Wrap few-shot pairs in consistent tags, such as `<sample_input>` and `<ideal_output>`. (S02) `[m2a]`
- An output constraint names fields, types, length limits, the preamble rule, and what to do when data is absent. (S02) `[m2a]`
- Do not stack all four techniques on a simple task, such as "summarize this paragraph". (S02) `[m2a]`
- A visual-analysis prompt should say how to handle overlap, depth, and occlusion. A bare "describe this image" prompt gives shallow output. (S24) `[m2b]`

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Right content, wrong shape; the parser breaks | Output constraint, plus few-shot pairs | More description; "be concise" | Shape is structural (S02, S03) | `m2a` |

**Traps**

- ★ "Add more words", "be concise", or "please format this correctly". Rewording does not add the missing structure. (S02, S03) `[m2a]`

**Course checkpoints and hedged claims**

- Extractor with no format rule → constrain exact fields and allowed values; return only the JSON → parsers need a fixed contract. (S04) `[m2a]`
- Course conflict: S02 says diagnose after five re-prompts; S03 says after three. (S02, S03) `[m2a]`
- Course conflict: S03 Pass 6 returns `{"category": "billing"}`, but the fixed prompt returns a bare `BILLING` label. (S03) `[m2a]`


### 6.3 Structured Output and Defensive Parsing — 3.75% (≈ 2.2 items)

**★ Must know**

- `refusal` → Claude refused for safety reasons. → Run no tools from this turn. Distrust schema output. Read `stop_details`. `[api-facts]`
- A truncated tool input usually parses as a valid partial object. The `max_tokens` stop reason is what catches it. `[api-facts]`
- Structured outputs constrain the response to a JSON schema, so a response that finishes normally (`end_turn`) is valid and parseable. `[api-facts]`
- JSON outputs use `output_config.format`. Strict tool use (`strict: true`) guarantees schema-valid tool arguments. `[api-facts]`
- Python: `client.messages.parse(..., output_format=Model)` validates the reply against a Pydantic model. Read `response.parsed_output`. `[api-facts]`
- Every object needs `additionalProperties: false`. Unsupported: recursive schemas, `minimum`/`maximum`, `minLength`/`maxLength`, and complex array constraints. `[api-facts]`
- On `stop_reason: "refusal"`, the output may not match the schema. On `"max_tokens"`, the output may be incomplete. `[api-facts]`
- Validate parsed tool input before you run the tool. On failure, do not run it; return `is_error: true` with the raw input. `[api-facts]`
- A prompt that asks for JSON is only a request. Structured outputs enforce the schema with constrained decoding on every token. (S02) `[m2a]`
- A guaranteed schema is not a guaranteed success. A refusal or a `max_tokens` truncation still breaks the shape, so check `stop_reason`. (S02) `[m2a]`
- If prompt instructions still let untested inputs break the parser, use structured outputs. They move output control into the API. (S27) `[m2b]`
- Validation confirms that a value has the right shape. It cannot confirm that the value is the right one. (S03) `[m4]`
- (Claude context) Treat model output as untrusted input. Parse it with a JSON parser, validate it against the schema, and never `eval` it. `[swe-foundations]`
- (Claude context) Check `stop_reason` before you parse. On `max_tokens` the JSON can be incomplete; on `refusal` it may not match the schema. `[swe-foundations]`
- Fail loudly on a parse error. A `try/except` that returns an empty object hides the fault and corrupts downstream data. `[swe-foundations]`
- The code checks `stop_reason` and validates parsed output before use. It never runs `eval` on model text. `[swe-foundations]`

**Also know**

- A refusal can cut a `tool_use` block off mid-input. `stop_details` gives the `category` and `explanation`. `[api-facts]`
- With eager streaming, validate the parsed input against the schema before you run the tool. Python raises `ValueError` only for JSON it cannot parse. `[api-facts]`
- Raw form: `output_config={"format": {"type": "json_schema", "schema": {...}}}`. The first block is then text with valid JSON. `[api-facts]`
- The Python and TypeScript SDKs remove unsupported constraints and validate them client-side. `[api-facts]`
- A new schema has a one-time compilation cost. The same schema then uses a 24-hour cache. `[api-facts]`
- Not compatible with citations (400) or message prefilling. Compatible with Batches, streaming, token counting, and extended thinking. `[api-facts]`
- (model-specific) In a CMEK organization, Fable and Mythos models lack structured outputs. Validate in code there. `[api-facts]`
- JSON outputs constrain the final response to a schema. Strict tool use validates the arguments that Claude passes to your tools. (S27) `[m2b]`
- Both modes cost first-call compilation latency and added input tokens. (S27) `[m2b]`
- JSON Schema states the expected shape: `type`, `properties`, `required`, `enum`, and `additionalProperties: false`. `[swe-foundations]`
- (Claude context) A tool's `input_schema` is a JSON Schema. Claude uses it to build the tool arguments. `[swe-foundations]`

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Machine-readable output at volume | Structured outputs with `output_config.format` | "Return only JSON" plus parse-and-retry | The API enforces the schema (S02) | `m2a` |
| Output must parse as JSON or code | Code-graded check | Exact string match | A valid reordering fails a string match. (S02) | `m4` |

**Traps**

- ★ "The schema is guaranteed, so skip the checks." Refusals and `max_tokens` truncation still return unmatched output. (S02) `[m2a]`
- Rewording the instruction again rarely works. Wrong shape, drift, and hallucinated structure are not phrasing problems. (S27) `[m2b]`
- "Every validator passed." A well-formed wrong value passes every shape check. (S03) `[m4]`


### 6.4 Grounding and Source Citation — 3.75% (≈ 2.2 items)

**★ Must know**

- Send each source as its own `document` block with `citations: {"enabled": true}`. The API returns citations with guaranteed valid pointers to the provided documents. Quotes that the model types in free text carry no such guarantee. (Citations docs) `[new-d6]`
- Citations and structured outputs are incompatible. Citations on a `document` or `search_result` block plus `output_config.format` return 400. (Citations docs) `[new-d6]`
- A `search_result` block (`source`, `title`, `content` text blocks, `citations`) lets Claude cite your own retrieved passages. It goes in a tool result or a user message, never an assistant message. (Search results docs) `[new-d6]`
- Give Claude an exit: permission to say "I don't know", or an exact "not found" reply. For long documents (over 20k tokens), ask for word-for-word quotes first, then answer only from them. (Reduce hallucinations docs) `[new-d6]`
- Put long documents at the top and the question last (up to 30% better quality in tests). Wrap each document in `<document>` with `<source>` and `<document_content>`. (Prompting best practices docs) `[new-d6]`
- Choose full context or retrieval by corpus size, cost, and freshness. A small, stable corpus that you query often goes whole into the prompt as a cached prefix. A huge or fast-changing corpus needs retrieval at query time. Put `cache_control` on the top-level `document` block: response citation blocks cannot be cached, but source documents can. (Prompt caching docs, Citations docs, M2 S13) `[new-d6]`

**Also know**

- `cited_text` does not count toward output tokens, so citations cost less than quoting in the answer. Enabling citations adds slightly to input tokens. (Citations docs) `[new-d6]`
- For a source per field, ask for one `field: value` line per field with citations, and parse the lines in code. Check each field for a value and a citation, because the API does not guarantee either. (Citations docs) `[new-d6]`
- A request cannot mix documents that have citations enabled with documents that do not. Search results follow the same all-or-nothing rule. (Citations docs, Search results docs) `[new-d6]`
- Plain text and PDF documents are chunked into sentences. A custom content document is not chunked: each text block is one citable chunk. `title` and `context` are never cited. (Citations docs) `[new-d6]`
- Verify after drafting: find a supporting quote for each claim, and remove any claim with none. Restrict the model to the provided documents. These steps reduce hallucination but do not eliminate it. (Reduce hallucinations docs) `[new-d6]`
- When a search returns nothing, return a plain text block such as "No results found." instead of raising an error. (Search results docs) `[new-d6]`

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Answers must be traceable to supplied documents | `document` blocks with `citations.enabled` | A prompt that asks the model to type quotes and section numbers | API-parsed pointers are valid by construction. (Citations docs) | `new-d6` |
| Small, stable corpus, many questions a minute | Whole corpus in context as a cached prefix | A chunking and embedding pipeline | Cache reads cost a fraction, and there is no index to sync. (Prompt caching docs) | `new-d6` |
| Huge corpus, or pages edited hourly | A search tool at query time that returns `search_result` blocks | Full corpus in every prompt, or a nightly index | It does not fit, and an edit breaks the cache or the index. (M2 S13, Search results docs) | `new-d6` |
| Per-field sources and a JSON shape | `field: value` lines with citations, parsed in code | Citations together with `output_config.format` | That pair returns 400. (Citations docs) | `new-d6` |

**Traps**

- ★ "Add a rule: never invent a quote." A bigger model or a second self-review pass is the same mistake. Only API citations give verifiable pointers. (Citations docs) `[new-d6]`
- ★ Citations plus a JSON schema, then a retry or a higher `max_tokens`. A 400 here is a design conflict, and a JSON-only prompt suppresses citations. (Citations docs) `[new-d6]`
- "Always use RAG" or "always use long context". Decide by corpus size, cost, and freshness. A weekly summary or a nightly index is stale. (M2 S13, Prompt caching docs) `[new-d6]`

**Names, numbers, exact strings**

- `citations: {"enabled": true}`. Citation types: `char_location` (plain text), `page_location` (PDF, 1-indexed pages), `content_block_location` (custom content), `search_result_location`. Field: `cited_text`. Streaming: `citations_delta`. (Citations docs, Search results docs) `[new-d6]`
- `search_result` fields: `type`, `source`, `title`, `content`, `citations`. Document tags: `<document>`, `<source>`, `<document_content>`. Exact replies: "No relevant quotes found." and "No results found." (Search results docs, Reduce hallucinations docs) `[new-d6]`

**Course checkpoints and hedged claims**

- The "knowledge base under 200,000 tokens (about 500 pages) can go whole in the prompt" figure comes from a 2024 Anthropic post. Compare corpus tokens with the current model window and price. (anthropic.com/news/contextual-retrieval) `[new-d6]`


---

## Domain 5: Model Selection and Optimization — 12% (≈ 7.2 items)

**In one breath:** Tokens, context window, sampling, thinking and effort. Choose the tier by eval, and plan for behavior change across releases. Caching is the main cost lever: read the `usage` block to find the dominant cost, then place the breakpoints.


### 5.1 Generation Mechanics and Model Options — 4% (≈ 2.4 items)

**★ Must know**

- Adaptive thinking, `thinking: {type: "adaptive"}`: Claude sets thinking depth per request and interleaves thinking between tool calls. There is no budget to tune. `[api-facts]`
- Effort, `output_config: {effort: ...}`: `low`, `medium`, `high`, `xhigh`, or `max`. It trades thoroughness against token efficiency. `[api-facts]`
- Lower effort gives fewer, more consolidated tool calls, less preamble, and terser confirmations. `medium` is often a good balance. Use `max` when correctness matters more than cost. `[api-facts]`
- A token is the unit of input, output, and cost. Think and budget in tokens, not words. (S02) `[m1]`
- Tokens cover the prompt, the history, tool definitions, tool results, and the response. (S02) `[m1]`
- The context window is one fixed token budget for a single request. It holds the system prompt, history, documents, tool results, and the output. (S02) `[m1]`
- If the input is already larger than the window, the API rejects it with a validation error before generation starts. (S02) `[m1]`
- If the input fits but the window fills during generation, the model stops. You get the partial output with stop reason `model_context_window_exceeded`. No error is raised. (S02) `[m1]`
- The model never silently drops the oldest turns. Your application must trim or summarize history before each call. (S02, S07) `[m1]`
- The model samples each next token from a probability distribution. The same prompt can return different wording. Both answers can be correct. (S02) `[m1]`
- Lower temperature concentrates probability on likely tokens, so output is more repeatable. Temperature 0 does NOT guarantee identical output. (S02) `[m1]`
- The newest Claude models reject non-default `temperature`, `top_p`, and `top_k` with a 400 error. You steer them with prompting. (S02) `[m1]`
- Non-determinism means exact-text tests are flaky. Assert on properties: field present, value in range, output parses. (S02) `[m1]`
- Use a model-graded judge eval when you must judge meaning, not structure. (S02) `[m1]`
- Model choice and reasoning mode are two separate levers. Reasoning is a per-call setting. (S03, S06) `[m1]`
- Current reasoning mode is adaptive thinking. The model decides when and how much to think. You tune depth with an effort setting. (S03) `[m1]`
- Reasoning pays on hard, multi-step problems. It is wasted on lookups and classification. (S03) `[m1]`
- Zero-shot = instruction only. One-shot = one example. Multi-shot (few-shot) = several examples. (S04) `[m1]`
- Examples are not training data. They sit in the prompt and show the exact output shape. They cost tokens on every call. (S04, S07) `[m1]`
- Add examples when structure, casing, or an edge case keeps failing. Do not add them when zero-shot already works. Add the fewest that make output reliable. (S04, S06, S07) `[m1]`
- Enable thinking for multi-step reasoning with several constraints. Leave it off for classification, extraction, format conversion, and short factual answers. (S05) `[m2a]`
- Thinking tokens cost the same as output tokens. Do not enable thinking by default. (S05) `[m2a]`
- Current models use adaptive thinking. You tune depth with the effort setting, not with a fixed token budget. (S05) `[m2a]`

**Also know**

- Older models use `thinking: {type: "enabled", budget_tokens: N}`. The minimum is 1024. `budget_tokens` >= `max_tokens` returns 400. `[api-facts]`
- (model-specific) The newest models return 400 for `budget_tokens`, `temperature`, `top_p`, and `top_k`. On API version `2026-10-21`, the three sampling parameters return 400 on every model. `[api-facts]`
- (model-specific) Claude Haiku 5.5 thinks by default, and its thinking counts toward `max_tokens`. `[api-facts]`
- Characters per token depend on the tokenizer. The ratio differs between model generations. Confirm at build time. (S02) `[m1]`
- In development the window rarely fills (short test inputs). In production it fills (longer inputs, more turns). (S02) `[m1]`
- `budget_tokens` is deprecated. On the newest model generations it returns a 400 error. (S03) `[m1]`
- Thinking content is omitted by default on the newest models. Ask for summarized display to show it. (S03) `[m1]`
- Defaults differ per model: some think adaptively by default or always. Confirm at build time. (S03) `[m1]`
- A more capable model may pass zero-shot where a smaller one needs examples. Decide model and examples together, using the eval. (S04) _(also 5.2)_ `[m1]`
- In agentic loops, enable thinking and budget for the planning step, not per call. (S05) `[m2a]`

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Output has the wrong structure under zero-shot | Add one to three correct examples | More instruction text; temperature | Examples show the shape (S04, S07) | `m1` |
| Zero-shot already gives the right answer | Stay zero-shot | Add examples | Extra tokens, no gain (S06) | `m1` |
| Test fails only because wording varies | Assert on properties; add a model-graded judge | Exact-text assert; temperature 0 | Sampling is non-deterministic (S02, S06) | `m1` |
| Hard multi-step problem | Capable model and higher effort | Low effort on a small tier | Reasoning pays here (S03) | `m1` |
| Lookup or classification | Little or no reasoning | Extended thinking | Wasted cost (S03) | `m1` |
| Session fills the window in production | Trim or summarize history in the app | A hope that the model drops old turns | Fixed budget (S02, S07) | `m1` |
| Classification or extraction at scale | Thinking off; constrained prompt | Thinking at any effort | Cost multiplies; accuracy does not (S05, S06) | `m2a` |

**Names, numbers, exact strings**

- Stop reason on mid-generation overflow: `model_context_window_exceeded`. `[m1]`
- Rejected on the newest models: `temperature`, `top_p`, `top_k` (400). `[m1]`
- Thinking controls: the `thinking` parameter and the effort setting. `budget_tokens` is deprecated. (S05) `[m2a]`

**Course checkpoints and hedged claims**

- Quiz 1: Identical prompts must return identical text? → No. Sampling varies wording. (S06) `[m1]`
- Quiz 2: Model choice vs reasoning mode? → Model picks the family member; thinking is a per-call setting. (S06) `[m1]`
- Quiz 3: Well-specified task works zero-shot; add three examples? → Extra token cost for little or no gain. (S06) `[m1]`
- Predict 1: Temperature 0 vs high on classification? → Low is more repeatable, never deterministic. Classifier wants low. (S07) `[m1]`
- Predict 2: Wrong structure under zero-shot; switch to multi-shot? → Examples show the shape; cost tokens; not training. (S07) `[m1]`
- Predict 4: Window keeps filling in a long agent session? → Fixed budget; trim or summarize history. (S07) `[m1]`
- Chars-per-token rules of thumb depend on the tokenizer. Confirm at build time. (S02) `[m1]`
- Sampling-parameter support depends on the model. Confirm in the API reference. (S02) `[m1]`
- Thinking defaults differ per model. Confirm at build time. (S03) `[m1]`
- 50,000 tickets, three labels, overnight → leave thinking off → a label needs no reasoning, and cost multiplies. (S06) `[m2a]`
- Refactor plan with dependent steps → enable thinking, budget for the planning step → otherwise the first dependent step fails. (S06) `[m2a]`
- Newest models omit thinking content by default, and `budget_tokens` returns a 400 error on the newest generations. (S05) `[m2a]`
- Characters per token depend on the tokenizer of each model. Treat any rule of thumb as model-dependent. (S28) `[m2b]`


### 5.2 Model Tier Selection and Release Planning — 4% (≈ 2.4 items)

**★ Must know**

- Four tiers: Fable (most capable), Opus, Sonnet (balanced default), Haiku (speed and cost). (S03) `[m1]`
- Start with Sonnet. Move up only when an eval shows a miss. Move down to Haiku only when an eval shows the quality drop is acceptable. (S03) `[m1]`
- Start with Sonnet. Step up to Opus only when an eval shows that Sonnet misses the quality bar. (S10A) `[m4]`
- The most common and most expensive mistake is the most capable model by default. (S10A) `[m4]`
- For mixed traffic, use a default model plus an override on a cheap signal. For uniform traffic, pin one model. (S10A) `[m4]`
- Aliases such as `opus` and `sonnet` evolve over time. They can resolve to different versions on different platforms. (S08, S19B) `[m5]`
- Promote through the eval. Send some traffic to the new version, compare with the pinned baseline, then promote or roll back. (S08) `[m5]`

**Also know**

- `claude-opus-5-5` → $4 / $20 → Default for most tasks `[api-facts]`
- `claude-sonnet-5-5` → $2 / $10 → High-volume production `[api-facts]`
- `claude-haiku-5-5` → $0.10 / $0.50 → Simple, speed-critical tasks only `[api-facts]`
- Confirm the current model lineup and IDs in the docs at build time. (S03) `[m1]`
- Tiers from most to least capable: Fable, Opus, Sonnet (the balanced default), and Haiku (speed and cost). (S10A) `[m4]`
- Step down to Haiku only when an eval shows that the quality drop is acceptable for the task. (S10A) `[m4]`
- A higher tier can cost less per request when it finishes in fewer tokens. (S10A) `[m4]`
- Count the cost of a mistake. A small daily saving is unsound if errors carry large downstream cost. (S10A) `[m4]`

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Which tier first? | Sonnet; let an eval move you up or down | Biggest model by default | Course default (S03) | `m1` |
| Mixed simple and complex traffic | Default model plus an Opus override | One model for all traffic | One model overpays or underperforms. (S10B) | `m4` |
| Production calls an alias such as `model="opus"` (S09) | Pinned full ID, retained prior version, eval gate | Parser hotfix with the alias kept | The hotfix leaves the deployment unpinned. | `m5` |
| A newer snapshot is available (S08) | Partial traffic, compare with pinned baseline, promote or roll back | Switch everything at once | The eval is the deployment gate. | `m5` |

**Traps**

- "Switch to Haiku to save money." Start with Sonnet; move down only when an eval set shows the regression is acceptable. (S13) `[m2a]`
- ★ "Use the biggest model to be safe." The course calls this the most common and most expensive mistake. (S10A) `[m4]`
- ★ An alias gives "the latest model for free". The price is an untracked change to your output. (S09) `[m5]`

**Names, numbers, exact strings**

- Tiers: Fable, Opus, Sonnet, Haiku. `[m1]`
- Model tiers: Fable, Opus, Sonnet, Haiku. Sonnet is the default starting point. (S13) `[m2a]`
- S09 log: `model="opus"` → alias advanced → `KeyError "summary"` → "root cause = unpinned deployment". (S09) `[m5]`
- S18 gate: `assert eval_suite.run(model="us.anthropic.claude-opus-4-8") >= baseline_score`, with `retain_previous_pinned_version=True`. (S18) `[m5]`

**Course checkpoints and hedged claims**

- Model lineup and identifiers change. Confirm in `platform.claude.com/docs`. (S03) `[m1]`
- Model lineup and IDs: confirm at platform.claude.com/docs at build time. (S13) `[m2a]`
- Millions of short messages, and Haiku holds on the eval → Haiku → cost-at-volume. (S10B) `[m4]`
- Dependent refactor, and Sonnet misses the hardest cases → Opus → a wrong step is expensive. (S10B) `[m4]`
- Mostly lookups, some complex synthesis → Sonnet or Haiku default plus an Opus override → the traffic is mixed. (S10B) `[m4]`
- The model lineup and model IDs change. Confirm them at platform.claude.com at build time. (S10A) `[m4]`


### 5.3 Cost Diagnosis and Optimization — 4% (≈ 2.4 items)

**★ Must know**

- Caching is a prefix match. A one-byte change at any position invalidates the cache from that position onward. `[api-facts]`
- Render order is `tools` → `system` → `messages`. A breakpoint on the last system block caches tools and system together. `[api-facts]`
- `cache_control: {"type": "ephemeral"}` sets a breakpoint with the default 5-minute TTL. `"ttl": "1h"` sets one hour. `[api-facts]`
- A request allows at most 4 breakpoints: on system text blocks, tool definitions, or message content blocks. `[api-facts]`
- Below the minimum, nothing caches and no error appears: `cache_creation_input_tokens` is 0. The minimum is not monotonic across generations. `[api-facts]`
- Cache write, 5-minute TTL → 1.25× `[api-facts]`
- Cache write, 1-hour TTL → 2× `[api-facts]`
- Cache read → About 0.1× (model-specific: 0.05× on Opus 5.5 and Sonnet 5.5; 0.025× on Fable and Mythos 5.1/5.2) `[api-facts]`
- Break-even: the 5-minute TTL pays off at two requests (1.35× versus 2×). The 1-hour TTL needs three (2.2× versus 3×). `[api-facts]`
- TTL by start-to-start gap: under 5 minutes, 5-minute; 5 to 60 minutes, 1-hour; over an hour, neither helps directly. `[api-facts]`
- Shared prefix, varying suffix: put the breakpoint at the end of the shared part, not at the end of the prompt. `[api-facts]`
- Keep the system prompt frozen; put dates, names, and modes later in `messages`. Do not change tools or model mid-conversation; caches are model-scoped. `[api-facts]`
- Silent invalidators: `datetime.now()`, `uuid4()`, `json.dumps()` without `sort_keys=True`, iterating a `set`, user IDs, conditional sections, per-user tool sets. `[api-facts]`
- Tool definitions (add, remove, reorder) or model switch → Tools, system, and messages caches `[api-facts]`
- `tool_choice` or images → Messages cache only `[api-facts]`
- Parallel requests with one prefix all pay full price. Send one, wait for its first streamed token, then send the rest. `[api-facts]`
- `input_tokens` → Only the uncached remainder (full price) `[api-facts]`
- Total prompt size = `input_tokens` + `cache_creation_input_tokens` + `cache_read_input_tokens`. `[api-facts]`
- Zero `cache_read_input_tokens` across identical-prefix requests means a silent invalidator. Diff the rendered request bytes. `[api-facts]`
- `client.messages.count_tokens()` (`POST /v1/messages/count_tokens`) returns `input_tokens`. Counts are model-specific, so pass the model you will use. `[api-facts]`
- Do not use `tiktoken`. It is OpenAI's tokenizer and undercounts Claude tokens by about 15-20% on typical text, more on code. `[api-facts]`
- Cache the stable prefix: system prompt, tool definitions, reference documents. Mark its last block with `cache_control` of type `ephemeral`. (S13) `[m2a]`
- Prompt caching reuses a stable prefix. One changed character before the breakpoint invalidates the cache and forces a new write. (S12) `[m3]`
- Mark a breakpoint with `cache_control` of type `ephemeral`; no global switch exists. You can set up to four breakpoints. (S12) `[m3]`
- The default cache lifetime is five minutes from the last read. Set `ttl` to `1h` when requests arrive further apart. (S12) `[m3]`
- Instrument every call from the start: input and output tokens, latency, and error rate. (S11) `[m4]`
- A cache hit needs an identical prefix. Any change before the breakpoint, even one word, forces a full reprocess. (S11) `[m4]`
- Set the reliability floor first, such as a retry budget and a latency ceiling. Then tune cost above it, never below. (S11) `[m4]`

**Also know**

- Top-level `cache_control` enables automatic caching. It marks the last cacheable block, moves forward each turn, and uses one of the 4 slots. `[api-facts]`
- Use explicit breakpoints when the prompt ends in unique content or blocks need different TTLs. Longer TTLs must come before shorter ones. `[api-facts]`
- 512 tokens (the file says to confirm in the docs) → Opus 5.5, Opus 5, Fable and Mythos 5/5.1/5.2, Sonnet 5.5, Haiku 5.5 `[api-facts]`
- 1,024 tokens → Opus 4.8, Sonnet 5, Sonnet 4.6, Sonnet 4.5, Opus 4.1, Opus 4, Sonnet 4 `[api-facts]`
- 2,048 tokens → Opus 4.7, Mythos Preview, Haiku 3.5 `[api-facts]`
- 4,096 tokens → Opus 4.6, Opus 4.5, Haiku 4.5 `[api-facts]`
- A read refreshes the timer at no cost. The lifetime counts from the start of the request, so generation time uses it up. `[api-facts]`
- Multi-turn: put the breakpoint on the last block of the newest turn. If the prompt differs from its start on every request, do not cache. `[api-facts]`
- Forks (summaries, subagents) must copy the parent's `system`, `tools`, and `model` exactly to read its cache. `[api-facts]`
- Fix an invalidator: move it after the last breakpoint, make it deterministic (sort tools by name), or delete it. `[api-facts]`
- System prompt content; web-search or citations toggle → System and messages caches `[api-facts]`
- Message content → Messages cache only `[api-facts]`
- `thinking` or `effort` change → Messages cache; tools and system depend on the model `[api-facts]`
- (model-specific) To add an instruction mid-session, append a `role: "system"` message. Editing top-level `system` re-processes the whole history uncached. `[api-facts]`
- Each breakpoint looks back at most 20 positions for an earlier entry. In long turns, add a breakpoint about every 15 positions. `[api-facts]`
- Pre-warm with a `max_tokens: 0` request, marker on the last shared block. It returns `content: []` and bills the write, not output. `[api-facts]`
- `max_tokens: 0` is rejected with `stream: true`, `output_config.format`, forced `tool_choice`, `thinking.type: "enabled"`, or inside a batch. `[api-facts]`
- Caches are per workspace (Claude API, Claude Platform on AWS, Foundry) or per organization (Bedrock, Google Cloud). Organizations never share them. `[api-facts]`
- `cache_creation_input_tokens` → Tokens written to the cache (about 1.25×) `[api-facts]`
- `cache_read_input_tokens` → Tokens read from the cache (about 0.1×) `[api-facts]`
- Healthy loop: reads grow each turn, writes stay small, and `input_tokens` covers only the tail. Keep a test that a repeat request reads. `[api-facts]`
- Batches work with caching: give every request the same `system` block with `cache_control`. `[api-facts]`
- The endpoint is stateless. To diff two file versions, count each one and subtract. `[api-facts]`
- Input cost estimate = counted `input_tokens` × input price. Output usage is `usage.output_tokens`; when streaming, read it from `message_delta`. `[api-facts]`
- Cost levers: cache reads, batches (50% off), lower effort, a smaller model for simple tasks, and programmatic tool calling. `[api-facts]`
- On Bedrock, some older models reject top-level `cache_control` with 400. Use explicit breakpoints there. `[api-facts]`
- The docs also send Bedrock users to AWS's prompt caching docs for minimums and usage-field names. `[api-facts]`
- Per-call logs show which step drives the spend. Often one step does about 90% of it. (S11) `[m4]`
- Cache writes cost more than base input, and cache reads cost 0.1x. Caching pays only when reads outnumber writes. (S11) `[m4]`
- The cached prefix must recur within the TTL and pass a model-specific minimum length. (S11) `[m4]`
- Cache stable content, such as a long system prompt and a large tool schema. Content that reflects live state never hits. (S11) `[m4]`
- A pinned baseline eval score enforces the floor. A cost change that drops the score fails the gate. (S11) `[m4]`

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Same system prompt and tools on every turn | Prompt caching on the stable prefix | A smaller model only to cut cost | Highest-leverage cost cut (S13) | `m2a` |
| Requests more than five minutes apart | `ttl` `1h` | default cache lifetime | Default expires before reuse (S12) | `m3` |
| Long fixed prompt reused many times a minute | Prompt caching on the stable prefix | Caching live-state content | A hit needs an identical prefix within the TTL. (S11) | `m4` |

**Traps**

- Fewer retries or a weaker model under the reliability floor. You swap a visible cost for silent failures. (S11) `[m4]`

**Names, numbers, exact strings**

- Caching: `cache_control` type `ephemeral`, up to four breakpoints. `count_tokens` measures a request before it goes out, with no inference. (S13) `[m2a]`
- Caching: `cache_control` type `ephemeral`; four breakpoints; order tools → system → messages; `ttl` `1h`; 1,024-token minimum. (S12) `[m3]`
- Cache price: write 1.25x (5-minute TTL) or 2x (1-hour TTL), and read 0.1x. The default TTL is 5 minutes and refreshes on each hit. (S11) `[m4]`
- Explicit breakpoint: `cache_control` on a content block. Automatic mode uses one top-level flag. (S11) `[m4]`

**Course checkpoints and hedged claims**

- The 1,024-token cache minimum applies to "most current models". (S12) `[m3]`
- The minimum cacheable prefix length varies by model. (S11) `[m4]`


---

## Domain 4: Eval, Testing, and Debugging — 10% (≈ 6.0 items)

**In one breath:** 10% of the exam, up from 3%. Write the eval before the feature: golden set, code checks, a judge calibrated on human labels, regression tests. Name the failure mode from a trace, then find where it starts: integration layer or model output.


### 4.1 Evaluation Design — 5% (≈ 3.0 items)

**★ Must know**

- 404 → `not_found_error` → No → Model ID typo, retired model, model not available to you, bad endpoint → Use exact IDs; call `GET /v1/models` `[api-facts]`
- `expired` → Resubmit. `[api-facts]`
- OAuth redirect URIs are registered per host. Add each new host's redirect URI before an environment cutover. (S16) `[m3]`
- Write the eval before the feature. Otherwise you rationalize whatever the model produces later. (S02) `[m4]`
- Match the grader to the output. One correct form takes exact match, a structural rule takes a code check, and open-ended quality takes a judge. (S02) `[m4]`
- Calibrate the judge on human-labeled cases and measure agreement. If agreement is low, tighten the rubric and measure again. (S02) `[m4]`
- A golden set is a fixed, versioned set of inputs with human-checked expected outputs or behaviors. The course says "eval"; the exam guide says "golden set". (S02, S03; term from Exam Guide v1.1) `[new-d4]`
- Scores compare only on the same cases. If you change a case, bump the set version and re-score the baseline. Claude may draft cases, but a human checks each expected output. (S02, S03) `[new-d4]`
- A regression test re-runs the same fixed cases after every change. It compares per case with a pinned baseline, and a case that passed and now fails blocks the merge. (S02, S11) `[new-d4]`
- Pick the metric that matches the stated goal. On a rare class, gate on precision and recall for that class, not on overall accuracy. (standard practice; docs: develop-tests lists the metrics and says to mirror real traffic) `[new-d4]`
- A behavioral check grades what the run did, not only what it said. Assert on the trace: the required tool call ran, with the right arguments, before the answer. (S05) `[new-d4]`

**Also know**

- 401 → `authentication_error` → No → Missing, invalid, or revoked API key → Set `ANTHROPIC_API_KEY` `[api-facts]`
- 403 → `permission_error` → No → Credential not allowed (organization, workspace, region) → Check access in the Console `[api-facts]`
- A missing model and a model that you cannot use return the same 404. A beta header that is not enabled returns 400, not 403. `[api-facts]`
- Error body: `{"type": "error", "error": {"type": ..., "message": ...}, "request_id": ...}`. `[api-facts]`
- An eval is a set of input cases, expected behaviors, and grades. It turns "done" from a feeling into a score. (S02) `[m4]`
- Change one thing at a time: the prompt, the tools, or the model. Then you know which change moved the score. (S02) `[m4]`
- Read the per-case results, not only the average. A steady average can hide three fixes and three new breaks. (S02) `[m4]`
- Coverage beats a perfect rubric. Twenty cases with edge inputs catch breaks that three chosen cases never exercise. (S02) `[m4]`
- Ask the model to list edge cases, or to generate cases from a small labeled set. Spot-check every generated case. (S02, S03) `[m4]`
- The judge is the most expensive and noisiest grader. Run code checks on every commit and the judge on a scheduled pass. (S02) `[m4]`
- Make the judge return strengths, weaknesses, and reasoning with its score. A score-only judge drifts to a safe middle, about 6. (S02) `[m4]`
- Unit tests isolate one function, functional tests check the shape of one Claude call, and end-to-end tests run the whole flow. (S05) `[m4]`
- Build the set to mirror real traffic, then add edge cases: irrelevant input, very long input, harmful input, and ambiguous cases. A consistency goal needs paraphrase groups and a similarity score inside each group. (docs: develop-tests) `[new-d4]`

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Open-ended quality, such as a faithful summary | Calibrated LLM-as-judge with a rubric | Code check for a non-empty string | Only a judge can score faithfulness. (S02) | `m4` |
| One class is 3% of cases, and a stub that never predicts it scores 97% | Precision and recall for that class on a real-traffic set | Higher accuracy bar, more routine cases | Accuracy hides the rare class. (standard practice; docs: develop-tests lists the metrics) | `new-d4` |

**Traps**

- ★ "It worked a dozen times by hand." Manual tries use the inputs you pictured, so edge cases stay untested. (S03) `[m4]`
- ★ "Accuracy is 97%, ship it." A stub that always predicts the majority class passes the same gate. (standard practice; docs: develop-tests lists the metrics) `[new-d4]`
- Claude writes the expected outputs and a judge grades against them. The set then has no human-checked reference, and the grader grades itself. (S03) `[new-d4]`

**Names, numbers, exact strings**

- Judge JSON: `strengths`, `weaknesses`, `reasoning` (50 words maximum), and `score` from 1 to 10. (S02) `[m4]`
- Case and result fields: `input`, `expected_behavior`; per-case result keys `output`, `test_case`, `score`. (S02, S04) `[new-d4]`

**Course checkpoints and hedged claims**

- Meeting-transcript case → "A summary that lists all three action items with their owners" → name the output, not the input. (S04) `[m4]`
- Bug-report case → bug and repro steps, without the unrelated aside → leave out the noise. (S04) `[m4]`
- Unit and functional pass, end-to-end fails → Option C: join `c["content"]` and test `retrieve()` into `build_prompt()` → the handoff is broken. (S07) `[m4]`
- Defect 1: no eval, only demo runs → a graded holdout set on every change → a regression needs a baseline. (S17, S18) `[m4]`


### 4.2 Failure-Mode Diagnosis — 5% (≈ 3.0 items)

**★ Must know**

- An integration test exercises the handoff between two components. Most silent failures hide at this seam. (S05, S06) `[m4]`
- Read the trace to the first step with a wrong value. If the assembled prompt holds the right context and the answer is wrong, the fault is in model output. (S05, S06) `[new-d4]`
- If the prompt or tool result is empty, malformed, or incomplete, the fault is in the integration layer, even when the final symptom looks like a model fault. (S05, S06) `[new-d4]`
- A refusal arrives as HTTP 200 with `stop_reason: "refusal"` and often shows up as a parse error later. Check `stop_reason` before you parse. (M2 S02, S08) `[new-d4]`
- A recovery fixes the cause only when it acts at the layer where the failure starts. A regex, a retry, a bigger model, a lower temperature, and more prompt text treat the symptom. (S02, S06; M2 S02) `[new-d4]`

**Also know**

- The failure type points to the fix: format to output instructions, wrong retrieved facts to retrieval, long-input failures to context handling. (S02) `[m4]`
- A test shows that a failure exists. A trace of each step shows where it happened. (S05) `[m4]`
- Hallucination looks like a confident, specific claim with no source in the prompt. Check for 0 chunks, malformed context, and swallowed tool errors before you blame the model. (S06, S08) `[new-d4]`
- Under-acting looks like a "done" reply with no `tool_use` block. Check the request's tools list first, because too few tools force an invented path. (M2 S16) `[new-d4]`
- Context loss looks like repeated calls, a forgotten constraint, or wrong tool picks after many turns. The API does not silently drop old turns, so check what the app sends. (M2 S07, S13, S14) `[new-d4]`
- Format drift looks like the right content in a changing shape. Check that the request still carries the system prompt that holds the output contract. (M2 S02) `[new-d4]`
- Inconsistent output looks like one input giving different decisions with correct context. The prompt has no rule for that variant, so add a rule, an example, and an eval case. (M2 S02) `[new-d4]`

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Unit and functional tests pass, end-to-end fails | Fix the handoff and add an integration test | Fix the parser or reword the prompt | The fault is at the seam. (S06, S07) | `m4` |
| The assembled prompt holds the right clause, and the answer contradicts it | Verbatim supporting quote per claim; retract any claim without one | Retriever fix, handoff test, bigger `max_tokens` | The trace shows that integration worked. (S06; docs: Reduce hallucinations) | `new-d4` |
| 0 chunks or malformed context, then a confident answer | Fix retrieval or the handoff; code returns "no source found" on empty context | "Never guess" prompt line, bigger model, lower temperature | The model fills an empty context from memory. (S06, S08) | `new-d4` |
| "Done" reply with no `tool_use` block, and the tool is absent from the request | Register the tool on that route; test that "done" needs a tool call | "Always use tools" prompt line, temperature change | The request never offered the tool. (M2 S16) | `new-d4` |
| `JSONDecodeError`, and step 3 shows HTTP 200 with `stop_reason` refusal | Check `stop_reason` before parsing; log and route refusals | Regex extraction, raise `max_tokens`, prompt line | There is no JSON to parse. (M2 S02, S08) | `new-d4` |

**Traps**

- ★ Fixing the symptom: a regex that pulls the label from prose, a retry on a parse error, a bigger model, or a lower temperature. Each leaves the cause in place. (S02, S06; M2 S02) `[new-d4]`
- ★ Blaming the model first. Open the prompt that the model actually received in the trace before you change any prompt text. (S05, S06) `[new-d4]`
- "Temperature 0 guarantees the same output." It makes output more repeatable but not identical, and the newest models reject non-default sampling settings. Confirm at build time. (M1 S02) `[new-d4]`

**Names, numbers, exact strings**

- Trace line: `step N name ok|FAIL ms -> result`. Read these stop reasons first: `refusal`, `max_tokens`, `tool_use`, `end_turn`. (S05; M2 S02, S28) `[new-d4]`
- Hallucination techniques in the docs: allow "I don't know", extract word-for-word quotes (for documents over 20k tokens), and verify with citations and retract unsupported claims. They reduce hallucination but do not eliminate it. (docs: Reduce hallucinations) `[new-d4]`


---

## Domain 8: Tools and MCP — 10% (≈ 6.0 items)

**In one breath:** Tool descriptions are the selection mechanism. Shape each result to the minimum the model needs and return structured errors. Pick the lightest mechanism: built-in, custom tool, Skill, or MCP server (reuse across apps). Know stdio vs HTTP transport and MCP scope.


### 8.1 Tool Design and Response Shaping — 3.333% (≈ 2.0 items)

**★ Must know**

- `tool_use` → Claude wants to call tools. → Run them, send all `tool_result` blocks in one `user` message, and call again. `[api-facts]`
- A tool needs `name`, `description`, and `input_schema` (JSON Schema). Describe each property, and use `enum` for fixed values. `[api-facts]`
- Claude uses the description to decide when to call the tool. State when to call it, not only what it does. `[api-facts]`
- `{"type": "auto"}` → Default. Claude decides whether to use tools. `[api-facts]`
- Answer all calls of a response together: all `tool_result` blocks in one `user` message, each with the matching `tool_use_id`. `[api-facts]`
- When a tool fails, return a `tool_result` with `"is_error": true` and an informative message. Claude typically tries another approach or asks for clarification. `[api-facts]`
- Your own tools and the client tools (bash, text editor, memory) run in your harness. Server tools (code execution, web search, web fetch, tool search) run on Anthropic infrastructure. `[api-facts]`
- Promote an action from bash to a dedicated tool to gate, render, audit, or parallelize it. A `send_email` tool is easy to gate; a `curl` string is not. `[api-facts]`
- Gate tools with side effects (email, database changes, payments) behind human approval. Tool inputs are untrusted model output, so validate them first. `[api-facts]`
- Claude does not run tools. Claude requests a call; your code executes it and returns the result. (S07) `[m2a]`
- Write each description in two parts: when to use the tool, and when not to. Both overlapping tools need the boundary. (S07, S08) `[m2a]`
- Claude routes on name plus description. Parameter types are only a secondary signal. (S07) `[m2a]`
- Mark a field required only when the call makes no sense without it. Over-marking makes Claude fabricate values; give optional fields defaults in code. (S07) `[m2a]`
- Independent calls can go out as several `tool_use` blocks in one turn; return all their results together. Dependent calls need separate turns. (S07, S16) `[m2a]`
- If two tools need ever-longer descriptions to stay apart, merge them into one tool with a type parameter. (S07, S08) `[m2a]`
- Over-tooling is the more common failure. Start with the minimum tool set, and add a tool only for a confirmed gap. (S16) `[m2a]`
- If the operator rejects a call, still append a `tool_result` with the same `tool_use_id`. The model answer uses "Update rejected by operator." (S18) `[m2b]`
- A restrictive write-tool description says when not to call the tool, what must be true first, and what the tool must never do. (S18) `[m2b]`
- Most wrong-tool selections come from the description. Two tools that both say "use this to find information" look the same to Claude, even with different schemas. (S27) `[m2b]`
- Put an exclusion condition ("Do not use this for …") in every description at design time. Do not wait for the first wrong call in a log. (S23, S27) `[m2b]`
- Return a failed tool call as a `tool_result` with `is_error: true`. Never return a silent empty result. (S08) `[m4]`
- Shape a tool result in the tool's code. Return only the fields the model needs, plus a stable identifier. A prompt that says "ignore the other fields" still pays for every token. (outside course: platform.claude.com define-tools; S13 for context cost) `[new-mx]`
- Return a failure as `is_error: true` with a message that says what went wrong and what format is expected. A bare "failed" gives Claude nothing to change. (S08; instructive message is outside course: platform.claude.com handle-tool-calls) `[new-mx]`

**Also know**

- `{"type": "any"}` → Claude must use at least one tool. `[api-facts]`
- `{"type": "tool", "name": "..."}` → Claude must use the named tool. `[api-facts]`
- `{"type": "none"}` → Claude cannot use tools. `[api-facts]`
- By default, Claude can request several tools per response. `"disable_parallel_tool_use": true` allows at most one. `[api-facts]`
- (model-specific) Opus 5.5, Sonnet 5.5, Fable 5.1/5.2, and Mythos 5.1/5.2 return 400 for `any` and `tool`. Use `auto`, name the tool in the prompt, and set `strict: true`. `[api-facts]`
- `auto` does not guarantee a call. Check for a `tool_use` block, and re-prompt if none came back. `[api-facts]`
- Bash and text editor tools are schema-less. Declare only `type` and `name`, with no `input_schema`. `[api-facts]`
- Bash: use an allowlist of executables, because a blocklist is not sufficient. File tools: reject any `path` that escapes the project root. `[api-facts]`
- Too many tools can confuse the model. Use tool search when many tools exist but few apply per request. `[api-facts]`
- Set `is_error` to true on a `tool_result` when the tool call fails. (S07) `[m2a]`
- Exclusion conditions need the full conversation history. If you truncate prior turns, the exclusion logic fails silently. (S07) `[m2a]`

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Wrong pick between two similar tools | When and when-not sentences in both descriptions | Renaming; a bigger model | Overlap gives no routing signal (S07, S08) | `m2a` |
| Write tool runs too early or too broadly | Restrictive description with preconditions and exclusions | Bare description | The model routes on description language (S18) | `m2b` |
| Two tools with similar descriptions get confused | Purpose plus exclusion condition in each description | More distinct input schemas | Claude selects tools by description (S27) | `m2b` |
| A tool throws during execution | `tool_result` with `is_error: true` | Empty result | Claude can react only to a visible failure. (S08) | `m4` |
| A tool result is bigger than the next step needs | Trim in the tool's code and return a stable ID; use an instructive `is_error` message | "Ignore other fields" in the prompt; a larger window; a bare "failed" | The model sees only what the tool returns (S13, S08) | `new-mx` |

**Traps**

- "Add the exclusion to one tool only." Both tools need the boundary. (S08) `[m2a]`
- Distinct input schemas do not fix identical descriptions. (S27) `[m2b]`
- ★ A tool wrapper that swallows the error and returns empty. The model treats it as data and answers wrongly with confidence. (S08) `[m4]`

**Names, numbers, exact strings**

- Tool schema: `name`, `description`, and `input_schema` with its `required` array. Also `is_error` and `disable_parallel_tool_use`. (S07) `[m2a]`
- Description length: three to four sentences on what the tool does, when to use it, and what it returns. (S07) `[m2a]`
- Model `update_record` description: "Use this to update a specific field on a customer record. Only call this tool after a read_record call has confirmed the current value and the proposed change has been reviewed. Do not use this for bulk updates or schema changes." (S18) `[m2b]`
- Fixed `get_customer_data` description: "Use this to retrieve full account and contact details for a customer by customer ID. Do not use this for order history or transaction records." (S23) `[m2b]`
- Tool failure block: `"type": "tool_result"`, `tool_use_id`, `"is_error": True`, and a `content` message. (S08) `[m4]`
- Tool definition fields: `name` (pattern `^[a-zA-Z0-9_-]{1,128}$`), `description`, `input_schema`; optional `input_examples`, `strict`, `defer_loading`, `cache_control`. (outside course: platform.claude.com define-tools) `[new-mx]`

**Course checkpoints and hedged claims**

- S18 gap 1: write the `update_record` description → restrictive, with a precondition and exclusions → a bare one lets the agent write before it reads. `[m2b]`
- S18 gap 2 detail: the operator answers "no" → append a rejection `tool_result` with the same ID, then `continue` → the loop stays valid. `[m2b]`
- S22/S23 bug 1, schema: description "Gets data." → state the intent and an exclusion → Claude cannot tell it from other retrieval tools. `[m2b]`


### 8.2 MCP Server Development and Integration — 3.333% (≈ 2.0 items)

**★ Must know**

- An MCP server exposes tools, resources, and prompts. Claude Code has a built-in MCP client. (S12) `[m3]`
- stdio runs the server as a local subprocess over standard input and output. Use it for local tools and personal scripts. (S12) `[m3]`
- HTTP is the recommended transport for any server that does not run locally. SSE is legacy, superseded by HTTP. (S12) `[m3]`
- Scope decides who loads the server: local (`~/.claude.json`), user, project (`.mcp.json`), or enterprise (admin-managed). (S12) `[m3]`
- A shared team server needs HTTP plus project or enterprise scope. Match transport to where the server runs before you choose scope. (S12, S20) `[m3]`
- Tools are model-controlled, resources are application-controlled, and prompts are user-invoked. Reference data that the user picks for context is a resource. (S12; control split is outside course: modelcontextprotocol.io server concepts) `[new-mx]`
- The API MCP connector reaches only HTTP-exposed servers. Host a stdio server over HTTP before a backend can use it. (M2 S07) `[new-mx]`

**Also know**

- MCP tool definitions use context even when no tool is called. Register only the servers you actively use. (S07) `[m2a]`
- A resource is read-only data the client fetches into context by address. A templated resource takes a parameter. (S12) `[m3]`
- An MCP prompt is a vetted instruction template that clients invoke by name. The server maintains it in one place. (S12) `[m3]`
- A project-scoped stdio server spawns a subprocess on each clone. Each teammate needs the runtime, such as Node for `npx`. (S12) `[m3]`

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Personal tool on your machine only | stdio + local scope | project scope | Runs only on your machine (S12, S14) | `m3` |
| Remote server for everyone who clones the repo | HTTP + project (`.mcp.json`) | stdio, SSE, local scope | Configuration travels with the code (S12, S14) | `m3` |
| Personal utility in all your projects | user scope | project scope | Personal; not in the repo (S12) | `m3` |
| Server every developer in the org must have | HTTP + enterprise scope | per-developer setup | Admin pushes it (S12, S14) | `m3` |
| Read-only data that the user selects for context | A resource (templated if it takes a parameter) | A tool the model calls; a prompt | The client fetches it by address (S12) | `new-mx` |

**Traps**

- ★ stdio for a remote server, or project scope for a private experiment. (S14) `[m3]`
- A `print()` call in a stdio server. Standard output carries the protocol, so a stray line breaks the connection; log to stderr. (outside course: modelcontextprotocol.io build-server) `[new-mx]`

**Names, numbers, exact strings**

- MCP Connector: `mcp_toolset`, `default_config`, `defer_loading`, `enabled`. Clients list tools with `ListToolsRequest`. (S07) `[m2a]`
- Transports: stdio for local servers, Streamable HTTP for remote servers. The SSE-only transport is deprecated. (S07) `[m2a]`
- Files: `.mcp.json` (project scope) and `~/.claude.json` (local scope, per-project entry). (S12) `[m3]`
- MCP methods: `tools/list` and `tools/call`; `resources/list`, `resources/templates/list`, and `resources/read`; `prompts/list` and `prompts/get`. (outside course: modelcontextprotocol.io server concepts) `[new-mx]`

**Course checkpoints and hedged claims**

- The MCP Connector needs the `mcp-client-2025-11-20` beta header and supports only HTTP-exposed servers. (S07) `[m2a]`
- Course conflict on stdio servers: "via the SDK" versus "Claude Desktop or Claude Code as the client". (S07) `[m2a]`
- S14: local SQLite tool → stdio + Local; hosted code search → HTTP + Project; experiment → stdio or HTTP + Local; org scanner → HTTP + Enterprise. `[m3]`
- MCP resource support varies by client. Verify that your client can inject resources. (S12) `[m3]`
- Inconsistency: S12 and S20 call a stdio server in `.mcp.json` not shareable. S12 also says each clone spawns its own subprocess. (S12, S20) `[m3]`


### 8.3 Capability Mechanism Selection — 3.333% (≈ 2.0 items)

**★ Must know**

- MCP moves tool definitions out of each application into a server. You build once, and every MCP client gets access. (S12) `[m3]`
- In the API MCP connector, `mcp_toolset` `enabled` flags decide which tools the model sees. Permission rules decide which exposed tools may run. (S12) `[m3]`

**Also know**

- Use a well-maintained MCP server when it covers your operations. Write schemas by hand for precise scope or description control. (S07) `[m2a]`
- Narrowing the tool set and sharpening the descriptions are two separate levers. Use both. (S07) `[m2a]`
- An MCP server package documents each tool input. The installing team sets the scope, so the server installs without code edits. (S02) `[m5]`

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Procedure needed only sometimes | skill | CLAUDE.md | Loads on demand (S05, S08) | `m3` |
| Several apps need the same external service | MCP server | per-app tool wiring | Build once (S12) | `m3` |
| API connector exposes unneeded tools | `mcp_toolset` `enabled` flags | prompt "use only X" | Hidden tools never reach the model (S12) | `m3` |
| MCP server must fit each customer (S02) | Parameters for scopes, paths, credentials by reference | Code edits or forks per install | It installs without code edits. | `m5` |


---

## Domain 3: Claude Code — 8% (≈ 4.8 items)

**In one breath:** 8% of the exam, up from 3%. Know the permission modes, the CLAUDE.md hierarchy and precedence, settings.json scopes, headless mode, and which mechanism fits a team workflow: Skill, plugin, Rules file, hook, subagent, or slash command.


### 3.1 Claude Code Operation — 4% (≈ 2.4 items)

**★ Must know**

- Claude Code works in three phases: explore, plan, code. It writes only after you review and approve the plan. (S02) `[m3]`
- `plan` mode holds the agent in the explore phase. It blocks all file edits and shell commands until you release it. (S02) `[m3]`
- `acceptEdits` auto-approves reads, file edits, and `mkdir`, `touch`, `rm`, `rmdir`, `mv`, `cp`, `sed` in the working directory. Other commands, outside writes, and protected paths still prompt. (S02) `[m3]`
- `dontAsk` runs only allow-listed tools and read-only commands. It auto-denies everything else, with no confirmation queue. (S02) `[m3]`
- Terminal, VS Code, JetBrains and the desktop app read the same CLAUDE.md files and settings files. A web session reads the repo files in its clone but only some settings. (docs: overview, settings) `[new-d3]`
- `claude -p` runs non-interactively. `--output-format json` returns one result with the session ID. `stream-json` (with `--verbose`) returns newline-delimited events as they happen. (docs: headless) `[new-d3]`
- Settings live at four levels: user `~/.claude/settings.json`, project `.claude/settings.json` (committed), local `.claude/settings.local.json` (personal, git-ignored), and enterprise `managed-settings.json` (cannot be overridden). (S02) `[new-d3]`
- `plan` mode holds Claude in the explore phase and blocks edits to your source until you release it. The course says it also blocks shell commands; current docs let it run read-only commands to explore. (S02, docs: permission-modes) `[new-d3]`
- `/clear` starts empty. Use it when the next task is unrelated. `/compact` keeps a summary. Use it for the same feature near the context ceiling. Put facts that must persist in CLAUDE.md. (M2 S13) `[new-d3]`
- Claude Code concatenates every CLAUDE.md it finds; none overrides another. User `~/.claude/CLAUDE.md` is personal for all projects. `./CLAUDE.local.md` is personal for one project. Subdirectory files load on demand. (docs: memory) `[new-d3]`

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Trusted local refactor; shell needs a human eye | `acceptEdits` + deny rules | `bypassPermissions` | Edits flow; other commands prompt (S02, S19) | `m3` |
| Unattended CI; only approved tools may run | `dontAsk` + allow rules | `default`, `bypassPermissions` | Denies the rest; nothing waits (S02) | `m3` |
| One person wants fewer prompts for one command in one repo | allow rule in `.claude/settings.local.json` | committed `.claude/settings.json`; `bypassPermissions` | Personal and git-ignored; opens only that command (S02) | `new-d3` |
| A script needs live progress events and a final session ID | `claude -p --output-format stream-json --verbose` | `json` output; terminal scraping | Events arrive as they happen (docs: headless) | `new-d3` |
| Next task is unrelated and old context is noise | `/clear`, with conventions in CLAUDE.md | `/compact`; an "ignore it" instruction | Clearing drops the old context (M2 S13) | `new-d3` |

**Traps**

- `acceptEdits` as protection against deletes. It auto-approves `rm` in the working directory; only `default` prompts for it. (S03) `[m3]`
- ★ `--output-format json` for streaming. It prints one result at the end; only `stream-json` emits events as they happen. (docs: headless) `[new-d3]`
- ★ Per-surface configuration copies or a sync script. Terminal, VS Code, JetBrains and desktop read the same project files. (docs: overview, settings) `[new-d3]`

**Names, numbers, exact strings**

- Modes: `default`, `acceptEdits`, `plan`, `auto`, `dontAsk`, `bypassPermissions`. (S02) `[m3]`
- `bypassPermissions` still prompts for catastrophic deletes such as `rm -rf /` and `rm -rf ~`. (S02) `[m3]`
- `auto` blocks by default: production deploys and migrations, mass deletes, credential exfiltration, and force-push to main. (S02) `[m3]`
- `claude -p`, `--output-format text|json|stream-json`, `--verbose`, `--continue`, `--resume <session-id>`. (docs: headless) `[new-d3]`
- CLAUDE.md files: `~/.claude/CLAUDE.md` (user), `./CLAUDE.md` (project), `./CLAUDE.local.md` (local, add to `.gitignore`), and the managed-policy file. Settings: `.claude/settings.local.json`. (docs: memory; S02) `[new-d3]`

**Course checkpoints and hedged claims**

- `auto` is a research preview. Availability depends on plan, model version, and admin settings. (S02) `[m3]`
- Inconsistency: S19 says `acceptEdits` gates destructive shell commands. S02 and S03 say it auto-approves `rm` in the working directory. (S02, S03, S19) `[m3]`


### 3.2 Claude Code Customization and Extension — 4% (≈ 2.4 items)

**★ Must know**

- Rules files live in `.claude/rules/`. A `paths` glob in YAML frontmatter loads them only when Claude works with matching files. (S05) `[m3]`
- The frontmatter scopes a rules file, not its folder. A rules file without `paths` loads at launch, like CLAUDE.md. (S05) `[m3]`
- A plugin carries only what it bundles. An author's local deny rule or hook does not travel unless the bundle lists it. (S08) `[m3]`
- A clean install does not prove the plugin runs. Execution resolves paths and variables on each machine. (S10) `[m3]`
- Use `$CLAUDE_PROJECT_DIR` for project scripts and `${CLAUDE_PLUGIN_ROOT}` for bundled scripts. Never hard-code the author's absolute paths. (S10, S11) `[m3]`
- A hook fires every time, whatever the model decides. A CLAUDE.md instruction is followed most of the time. Use `PostToolUse` for formatters, tests, and audit logs. (S05) `[new-d3]`
- The skill description is the matching criterion. A vague description fails to load the skill. `disable-model-invocation: true` makes a skill run only on an explicit `/skill-name`. (S08) `[new-d3]`
- Subagents start clean: they do not see skills you invoked in the main session. To preload a skill, list it in `skills` in a custom subagent's frontmatter. Built-in agents preload none. (S05, docs: sub-agents) `[new-d3]`
- Match each concern to its own mechanism: skill (on demand), subagent (isolated investigation), rules file with `paths` (one part of the codebase), hook (every time). Putting all of them in CLAUDE.md makes one file that is hard to maintain. (S05, S20) `[new-d3]`
- A plugin bundles skills, hooks, subagents, and MCP servers into one versioned install from a marketplace. Choose it when a working setup lives on one machine and must reach the team. (S08) `[new-d3]`
- A managed marketplace allowlist restricts sources but registers nothing. Pair it with `extraKnownMarketplaces` in managed settings to push a marketplace to all users. (S08) `[new-d3]`

**Also know**

- Keep CLAUDE.md to constraints that change behavior. Move procedures to Skills and history to a reference document read on demand. (S05, S06) `[m3]`
- A managed marketplace allowlist restricts sources but registers nothing. Pair it with `extraKnownMarketplaces` to push a marketplace to all users. (S08) `[m3]`

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Guidance for one part of the codebase | `.claude/rules/` file with `paths` | CLAUDE.md; subfolder without `paths` | Loads only for matching files (S05) | `m3` |
| An action must run on every edit or every turn | hook (`PostToolUse`, `Stop`, `SessionStart`) | CLAUDE.md line; skill | The hook fires regardless of the model (S05) | `new-d3` |
| A workflow must run only when a person types its name | skill with `disable-model-invocation: true` | CLAUDE.md "never auto-run"; shorter description | Configuration removes automatic loading (S08) | `new-d3` |
| A setup on one laptop must reach many repos, versioned | plugin through a marketplace | hand copies; README; CLAUDE.md merge | One versioned install (S08) | `new-d3` |

**Traps**

- ★ A subfolder of `.claude/rules/` as scoping. Only `paths` frontmatter scopes a rules file. (S05) `[m3]`
- ★ A stronger CLAUDE.md line, capitals, or a skill for an every-time action. Only a hook runs every time. (S05) `[new-d3]`
- ★ A managed allowlist alone to push a marketplace. It restricts sources but registers nothing. (S08) `[new-d3]`
- ★ Expecting a subagent to inherit the parent's skills, or a prompt line or bigger model to supply one. List the skill in the custom subagent. (S05) `[new-d3]`

**Names, numbers, exact strings**

- Commands: `/init`, `/hooks`, `/skill-name`, `/plugin marketplace add <owner/repo>`, namespaced `/payments:run-tests`. (S05, S08) `[m3]`
- `disable-model-invocation: true` makes a skill run only on an explicit call. `.claude/commands/` is legacy. (S08) `[m3]`
- `disable-model-invocation: true`; `/skill-name`; `/payments:run-tests`; `.claude/commands/` is legacy and skills are the recommended format. (S08) `[new-d3]`
- `extraKnownMarketplaces`; `/plugin marketplace add <owner/repo>`; folders `.claude/skills`, `.claude/agents`, `.claude/rules/`. (S08, S05) `[new-d3]`

**Course checkpoints and hedged claims**

- S11: skill calls `/Users/alexmorgan/...` → use `CLAUDE_PROJECT_DIR` → a network drive or `~` still depends on one machine. `[m3]`
- Exact managed-marketplace setting names: "review the reference layer". (S08) `[m3]`
- Inconsistency: the S20B glossary scopes rules files by directory. S05 says only `paths` frontmatter scopes them. (S05, S20B) `[m3]`


---

## Domain 7: Security and Safety — 8% (≈ 4.8 items)

**In one breath:** Prompt wording is not a control. Enforce with removed capability, scoped credentials, hooks, and human sign-off. Untrusted content stays apart from instructions. Keys stay server-side, one per environment and workspace, and get rotated.


### 7.1 Prompt Injection and Jailbreak Defense — 2.667% (≈ 1.6 items)

**★ Must know**

- Treat fetched and user-supplied content as data to examine, never as instructions to follow. (S14) `[m4]`
- Trusting your users does not stop injection. The hostile text arrives through the content that the agent reads. (S14, S15) `[m4]`
- The reliable boundary is what the agent is allowed to do, not the wording of the prompt. (S14) `[m4]`
- Content fetched by one component is untrusted at the next. The receiver treats it as data, not instructions. (S14, S15) `[m5]`
- A tool argument can carry stolen data, such as a URL query string or an email recipient. Enforce an allowlist in code or in a `PreToolUse` hook before the tool runs. (S14) `[new-mx]`
- A rendered Markdown image or link makes the user's browser send a request. Sanitize the reply in application code and allow only your own domains. (S14, applied to the renderer) `[new-mx]`
- Text inside an image is content that someone else wrote. Treat it as data, and gate each consequential tool in code. (S14) `[new-mx]`

**Also know**

- The model reads its context as one token stream. It has no built-in boundary between trusted instructions and untrusted data. (S14) `[m4]`
- Any content that someone else can write is a vector: shared documents, database records, email bodies, and tool output. (S14) `[m4]`
- Delimiters around untrusted content help, but they are a soft boundary. Content can mimic them or argue for an exception. (S14) `[m4]`
- A jailbreak attacks the model's safety constraints, and an injection hijacks the app's instructions. Both need input checks and action limits. (S14) `[m4]`

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Agent reads pages, files, or email | Treat content as data; a hook gates actions | Trusting users or a prompt line | Injection arrives through content. (S14, S15) | `m4` |
| Fetched content feeds the next call (S15, S16) | Wrap it as data (`treat_as_data`) | Pass it through as prompt text | Untrusted content must not act as instructions. | `m5` |
| Injected text can steer a tool argument or a rendered link | An allowlist enforced in code before the tool runs or in the renderer | A prompt rule; a blocklist; removing the tool | Code holds when the model is steered, and the function survives (S14) | `new-mx` |

**Traps**

- ★ "Our users are internal, so the inputs are trusted." The injection comes from the page, not from the user. (S15) `[m4]`
- ★ A firmer system-prompt line or delimiters as the only defense. Both are soft boundaries. (S14) `[m4]`
- A write destination taken from fetched content, such as `page.suggested_path`. Untrusted data then decides where the agent writes. (S17) `[m4]`
- A polite system-prompt line, a lower temperature, or a bigger model is not a seam control. (outside course: blueprint distractor pattern) `[m5]`
- ★ A blocklist of the attacker's domain, or a prompt line about "no data in URLs". The attacker picks a new domain; only an allowlist in code holds. (S14) `[new-mx]`

**Course checkpoints and hedged claims**

- Defect 3: `write_file(page.suggested_path, ...)` → fixed `/workspace/output/summary.txt` plus a `PreToolUse` hook that denies and audits → untrusted data must not pick the path. (S17, S18) `[m4]`
- Injection training and classifiers are probabilistic. No agent that reads untrusted content is fully immune. (S14) `[m4]`


### 7.2 Deterministic Guardrails and Least Privilege — 2.667% (≈ 1.6 items)

**★ Must know**

- Put the HITL gate inside the loop, before the tool executes. Gate on the tool name, so reads pass through and writes pause for approval. (S18) `[m2b]`
- One up-front approval cannot gate an update that the model has not proposed yet. Approval after `execute_tool` is too late; the irreversible work is done. (S18) `[m2b]`
- If a tool can take an irreversible action, design its HITL checkpoint before you wire the loop. Do not add it after the first bad write. (S27) `[m2b]`
- A subagent does inherit the parent's permission context. Delegation does not reset the permission scope. (S19) `[m2b]`
- `bypassPermissions` approves every call and drops the protected-path guard. Use it only in an isolated, disposable container or VM. (S02, S03) `[m3]`
- Permission mode is a risk decision, not a speed decision. (S20) `[m3]`
- Place a human gate by worst-case cost. Ask what breaks if this action runs without a person checking it. (S02) `[m3]`
- Never let the agent be the only gate on code marked sensitive. A person reviews before merge, however confident the agent sounds. (S02) `[m3]`
- The agent follows a CLAUDE.md instruction most of the time. A hook runs every time, because it fires independently of the model. (S05) `[m3]`
- `PreToolUse` runs before the call. Exit code `2` blocks the call, and the stderr text becomes the feedback Claude sees. (S05, S07) `[m3]`
- `PostToolUse` runs after the call and cannot block it. Use it for formatters, test runs, and audit logs. (S05) `[m3]`
- A permission rule can name one MCP tool as `mcp__server__tool`. A deny on that tool overrides an allow on the server. (S12) `[m3]`
- Back a CLAUDE.md "no inline credentials" rule with a `PreToolUse` hook on `.mcp.json` writes. The instruction signals; the hook enforces. (S13) `[m3]`
- Regulated customers ask about identity, data residency, access logging, and configuration lock. Answer these before deployment. (S15, S20) `[m3]`
- Enterprise managed settings lock the configuration. A `PostToolUse` hook logs every tool call for the audit. (S15) `[m3]`
- Give the agent identity the narrowest permissions the task needs. Least privilege bounds the blast radius of a steered agent. (S14) `[m4]`
- A rule in a prompt is not enforced. A `PreToolUse` hook that runs before the tool is an enforced control. (S14) `[m4]`
- Regulated customers ask about data residency, audit logging, and managed configuration. Name all three during scoping. (S14) `[m4]`
- OS-level sandboxing isolates the filesystem and network at the process level. It holds when a hook is missing or bypassed. (S14) `[m4]`
- A trust boundary is a seam where data or instructions move between deployment environments. Map every seam before you connect anything. (S14) `[m5]`
- Components that pass their own tests have no seam-level controls. Each crossing needs an explicit boundary control. (S15) `[m5]`
- The app is only as contained as its most privileged seam. Scope each component to the least privilege its role needs. (S14, S19) `[m5]`

**Also know**

- A regulated-data constraint picks the endpoint, credentials, region, and log path before any prompt or tool design. (S16) `[m2a]`
- Data residency needs a regional HTTP endpoint and a platform deployment pinned to that region. (S15) `[m3]`
- Precedence is deny, then ask, then allow. One deny rule blocks the action, whatever the allow rules say. (S14) `[m4]`
- Security is layered. A layered defense degrades when one layer fails, but a single control collapses. (S14) `[m4]`
- Seam controls: input validation and call identity at the API entry; least privilege and access logging on the MCP server. (S14) `[m5]`
- A regulated review checks audit logging, residency decisions, and permission controls across the whole application. (S14) `[m5]`

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Agent is about to write, delete, or send | In-loop approval gate on the tool name, before execution | One up-front approval; approval after execution | Only an in-loop gate sees the concrete proposed call (S18) | `m2b` |
| Fewer prompts on a live workstation | `auto` + deny rules on sensitive paths | `bypassPermissions` | Bypass drops every prompt and the path guard (S03) | `m3` |
| One high-cost write in an auto-approve session | person approves before the write | review after merge | The session default does not decide one action (S04) | `m3` |
| Broad MCP server, narrow agent rights | deny on the write tool | server-wide allow | Tool deny beats server allow (S12) | `m3` |
| Auditors need every tool call recorded | `PostToolUse` audit hook | CLAUDE.md "log your actions" | The model cannot skip it (S15) | `m3` |
| Finance or healthcare customer | Scope residency, audit logging, and managed configuration | Waiting for the review | Their absence reads as a risk. (S14) | `m4` |
| A path or endpoint that no hook covers | OS-level sandboxing | One more rule-level hook | The OS boundary holds when a rule is missing. (S14) | `m4` |
| MCP server holds broad access (S16) | `least_privilege_read_only` plus access logs | `full_access` | The most privileged seam sets containment. | `m5` |
| A seam cannot be secured (S14) | Escalate to a human owner | Ship around it | An open seam must not ship. | `m5` |

**Traps**

- ★ A CLAUDE.md line for a "must" or "never" need. Instructions land most of the time; hooks and deny rules enforce. (S05, S13) `[m3]`
- ★ A `PostToolUse` hook to block an action. It fires after the call; only `PreToolUse` with exit `2` blocks. (S07) `[m3]`
- ★ `bypassPermissions` "because the task is routine". It silences the one prompt that matters. (S03) `[m3]`
- Trusting a confident agent, or its own review, on sensitive code. A person reviews before merge. (S02) `[m3]`
- A fix at the wrong layer. A hook is not error handling, and a retry wrapper is not a security boundary. (S18) `[m4]`
- ★ "Each component passed its own tests" says nothing about the seam between them. (S15) `[m5]`
- One over-scoped component is the weak point, even when all others are scoped. (S14) `[m5]`

**Names, numbers, exact strings**

- Hook events: `PreToolUse`, `PostToolUse`, `UserPromptSubmit`, `Stop`, `Notification` (permission request or 60 seconds idle), `SessionStart`, `SessionEnd`. (S05) `[m3]`
- `mcp__server__tool`, for example `mcp__github__create_issue`. Connector: `mcp_toolset` with a per-tool `enabled` flag. (S12) `[m3]`
- Hook output: `hookSpecificOutput`, `hookEventName: "PreToolUse"`, `permissionDecision` (`"deny"` or `"allow"`), and `permissionDecisionReason`. (S14) `[m4]`
- S16 tokens: `treat_as_data` and `least_privilege_read_only` are correct; `run_as_instructions` and `full_access` are distractors. (S16) `[m5]`

**Course checkpoints and hedged claims**

- The HIPAA BAA excludes Console, Workbench, beta features, and consumer plans. Verify the eligible feature list. (S16) `[m2a]`
- S18 gap 2: add HITL code → an in-loop check on `block.name == "update_record"` before `execute_tool` → earlier or later approval cannot gate the real call. `[m2b]`
- S04 Part 2: edit to a deployment config that production services read → a person approves before the write → hard to undo. `[m3]`
- S07: block reads of `.env.production` → `PreToolUse` plus a stdin-reading script that exits `2` → `PostToolUse` cannot block; exit 0 allows all. `[m3]`
- Verify the `mcp__server__tool` syntax and the MCP connector beta header before publishing. (S12) `[m3]`
- Typo: S13 says the hook "exits with code" to block. S05 and S07 give exit code `2`. (S05, S07, S13) `[m3]`
- Fetch-and-write agent → all four: `PreToolUse` hook, deny rule, environment-variable secret, audit log → each enforces one control. (S16) `[m4]`
- Zero data retention (ZDR) eligibility varies by model and platform, even under a ZDR agreement. Confirm it at scoping, per model at the Anthropic Trust Center and per platform. (S14) `[m4]`
- Sandbox setup uses Claude Code settings. The full documentation is at code.claude.com. (S14) `[m4]`
- S16, API → Claude Code task → MCP server: blank 1 `treat_as_data`, blank 2 `least_privilege_read_only` → closes both seams. `[m5]`
- ZDR and HIPAA BAA eligibility: confirm per component with the Anthropic Trust Center and platform.claude.com before scoping. (S14) `[m5]`


### 7.3 API Key and Credential Handling — 2.667% (≈ 1.6 items)

**★ Must know**

- Never write a credential inline in `.mcp.json`. The file holds only a variable reference, such as `Bearer ${WAREHOUSE_MCP_TOKEN}`. (S12, S13) `[m3]`
- A committed key stays in repository history. Treat it as compromised and rotate it; a later overwrite does not remove it. (S13) `[m3]`
- Rotation is the only response to a leaked key. Code that reads the value by name rotates without code changes. (S15) `[m3]`
- Use an environment variable for a local, short-lived secret. Use a secret store for a shared or audited secret. (S15) `[m3]`
- Choose authentication by identity model: OAuth for user identity, an environment-variable API key for service identity. (S15) `[m3]`
- Keep secrets in environment variables or a secret manager, never in committed configuration. (S14) `[m4]`
- Call the Claude API from your own back end, never from browser code. Anyone who uses a page can read a credential in its code. Keep keys out of source control, client-side code, and prompts. (Authentication docs, Developer API keys docs) `[new-d6]`
- An Admin API key (`sk-ant-admin01-`) manages the organization and cannot call Claude. It reaches members, invites, workspaces, Developer API keys, and usage reports. A Developer API key calls Claude. (Admin API keys docs) `[new-d6]`
- Scope each key to one workspace. Give development, staging, and production their own workspaces, keys, and rate and spend limits. Use a service account key for an unattended workload. (Workspaces docs, Developer API keys docs) `[new-d6]`
- Never commit secrets. Load the API key from an environment variable or a secret manager, and add `.env` to `.gitignore`. `[swe-foundations]`
- No API key is in code, tests, or logs. `[swe-foundations]`

**Also know**

- A 401 can come from an OAuth token sent in `x-api-key`; use `Authorization: Bearer`. A stale `ANTHROPIC_API_KEY` wins over `ANTHROPIC_AUTH_TOKEN`. `[api-facts]`
- The default client reads `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, or an `ant auth login` profile. Do not hard-code keys. `[api-facts]`
- Scope each credential narrowly, and record which services use it. Then a rotation breaks nothing unexpected. (S15) `[m3]`
- A committed secret stays in repository history. The fix is rotation, and a key baked into source cannot be rotated. (S14) `[m4]`
- Anything that can edit the agent's auth configuration can act as that identity. Protect role edits like secrets. (S14) `[m4]`
- Parameterize credentials by reference in agent templates and MCP servers. (S02) `[m5]`
- Attribute usage per key: the Usage and Cost API filters by `api_key_ids[]`. It needs an Admin credential, so only the monitoring job holds it. A key scoped to one workspace cannot call it. That API is legacy; the Usage and Cost Analytics API is the newer one. (Usage and Cost API docs) `[new-d6]`
- `401` means a missing or invalid credential. `403` means a valid credential without permission for the action. `[swe-foundations]`
- Add secret scanning to pre-commit hooks or CI to block keys before they land. `[swe-foundations]`
- Use separate dev, staging, and production environments with separate API keys. Promote the same build through each one. `[swe-foundations]`
- Redact secrets and personal data before you write logs. `[swe-foundations]`

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Authorization tied to each user | OAuth | shared API key | Identity is part of authorization (S15) | `m3` |
| Service account, such as a CI job | API key in an environment variable | OAuth; key in a file | Runner injects the secret (S15, S17) | `m3` |
| Secret shared by many services or audited | secret store | per-host copies | One rotation; reads recorded (S15) | `m3` |
| Agent needs an API key | Environment variable or secret manager | Committed configuration | Committed keys stay in history and block rotation. (S14) | `m4` |
| A browser, or an app that users can inspect, needs Claude | A back end that holds the key and calls the API | Obfuscating, fetching, or capping a key in the client | The client can read whatever it holds. (Authentication docs) | `new-d6` |

**Traps**

- ★ Overwriting a leaked key in a new commit. History keeps the key, so rotate it. (S13) `[m3]`
- Rotating, then writing the new key back into the same file. The storage defect comes back. (S17) `[m3]`
- A committed key deleted in a new commit. It stays in history, so you must rotate it. (S14) `[m4]`
- ★ Hide, delay, or cap a key that the browser still holds: obfuscation, a key fetched at page load, `localStorage`, or a spend cap. Remove the key from the client. (Authentication docs) `[new-d6]`
- The Admin API key as "the key with the most access", or an organization-scoped key where one workspace is enough. Use the narrowest key that works. (Admin API keys docs, Developer API keys docs) `[new-d6]`

**Names, numbers, exact strings**

- `"Authorization": "Bearer ${WAREHOUSE_MCP_TOKEN}"`. OAuth signal: `401 Unauthorized`. GitHub MCP uses a PAT; Linear MCP uses OAuth. (S12, S13, S15) `[m3]`
- Secret reference: `os.environ["SERVICE_API_KEY"]`. (S14, S16) `[m4]`
- Admin key prefix `sk-ant-admin01-`. Header `anthropic-workspace-id`. Workspace ID prefix `wrkspc_`. Key status: `active`, `inactive`, `archived`. SDK variable: `ANTHROPIC_API_KEY`. (Admin API keys docs, Developer API keys docs, Workspaces docs) `[new-d6]`

**Course checkpoints and hedged claims**

- S17: two 401s, plaintext key file on CI → rotate, inject as CI environment variable, reference it → rotation alone keeps the file defect. `[m3]`
- For an iOS or macOS app, the Authentication docs also list App Attest, which needs no key inside the app. A back end that holds the key remains the general answer. (Authentication docs) `[new-d6]`


---

## Appendix: lines without a skill tag


**m1 · trap**

- "Temperature 0 gives identical output." False. It is more repeatable, never guaranteed. (S02, S07)
- "Multi-shot retrains the model." False. Examples are in the prompt only. (S07)
- "Multi-shot lowers token cost." False. It adds tokens on every call. (S07)
- "Streaming (or a bigger window) replaces the batch decision." False. Streaming only helps a person who watches. (S07)
- "The model drops the oldest turns to make room." False. Oversize input errors; mid-generation overflow truncates. (S07)
- "Extended thinking is a different model" or "reasoning is fixed per account." False. It is a per-call setting. (S06)
- "Use `budget_tokens`." Deprecated; 400 on the newest models. Use adaptive thinking and effort. (S03)
- "The SDK reaches a different API than REST." False. Same API, same model. (S05)
- "TypeScript needs an async client class." False. It has none; the client is Promise-based. (S05)
- "Count words to price a feature." Wrong unit. Count tokens. (S02)

**m4 · must-know**

- Write a design document before any code. It records success criteria, failure handling, the cost and latency budget, and the trust boundary. (S02)
- Set hard cost and latency budgets before you choose the architecture. (S02)

**m5 · must-know**

- A maintainer accepts what they can verify: focused code, a runnable example, a test, and a short assumptions statement. (S05, S19)
- Rights and attribution come first. They are a gate before any technical review. (S05)
- Match the contribution to its channel. The Claude Cookbook takes focused patterns; a tool or fix goes to its own repository. (S05, S07)
- A functional requirement names what the system must do, with enough detail to check. (S07A)
- A business problem is not yet a requirement. Derive checkable behaviors from it, such as "never auto-send without human approval". (S07A)
- A specific requirement becomes an eval line and a review criterion. A vague goal cannot be designed against or verified. (S07A)
- Infrastructure requirements are non-functional constraints. The business problem seldom states them, so you derive them. (S07A)
- Latency, scale, residency, and identity most often decide the platform. Capture them before anyone picks a platform. (S07A)
- Measure latency where the user is. For residency, name the regulation; for identity, name who acts and what is auditable. (S07A)
- Record the behaviors, the constraints, and the regulation behind each constraint. The record shows the platform follows from requirements, not familiarity. (S07A)
- The life cycle has seven phases: requirements, design, build, test, deploy, operate, iterate. (S07C)
- Design chooses the platform, model, and trust boundaries. Test runs evals, unit, integration, and end-to-end checks. (S07C)
- Deploy pins the version and gates promotion on the eval. Operate instruments cost, latency, and errors, and enforces guardrails. (S07C)
- Iterate feeds production findings back into requirements. (S07C)
- A gate is the decision to move to the next phase. Regulated engagements keep control at the gates. (S07C)
- No build before the platform meets residency. No full production before the version clears the eval against the pinned baseline. (S07C)
- A one-off experiment may collapse phases. A regulated deployment cannot. (S07C)

**m5 · decision**

- Focused tool, or a fix to an existing example (S07) | Its own repository, plus a test | A whole-app submission | Each is reviewed where it lives.
- Whole application to share (S05, S07) | One extracted pattern for the Cookbook | The whole application | The Cookbook reviews one pattern.
- Platform residency not confirmed yet (S07C) | Hold the design-to-build gate | Build on the team default now | Late discovery forces a rebuild.

**m5 · trap**

- "The code works; I use it every day." The reviewer still cannot verify it, so it waits. (S06)
- A prose description is not proof. The bar is "a runnable example plus a test that proves the behavior". (S05)
- Removing customer details prepares an example. It does not replace the rights check. (S05)
- "Fast and accurate" and "quickly enough" are not checkable requirements. (S07B)
- Residency and "approved cloud provider" are infrastructure. Human approval is functional. A prompt template is a design choice. (S07B)
- Writing the eval suite and rubric is test. Gating promotion on its result is deploy. (S07D)
- The residency rule is a requirement. The platform that satisfies it is a design choice. (S07D)

**m5 · names**

- Contribution readiness: focused code, runnable example, test, environment assumptions, confirmed rights. (S19B)

**m5 · checkpoint**

- S07-A: focused one-API tool → the tool's own repository; add a test → the wrapper still needs proof.
- S07-B: whole app with UI and scripts → Cookbook, after extracting one focused pattern → the review fits one pattern.
- S07B-Q1, EU bank: functional = "a summary that a human approves before it is stored" → checkable; "fast and accurate" is not.
- S07B-Q2, same bank: infrastructure = "Transcript data is processed in the EU" → tied to a regulation; a prompt template is design.
- S07D: pin+retain → deploy; eval gate → deploy; region rule → requirements; cost/latency metrics → operate; Bedrock choice → design.

**swe-foundations · must-know**

- Validate data at each trust boundary: inbound requests, tool inputs, and model output.
- (Claude context) Structured outputs (`output_config.format`) and strict tool use (`strict: true`) constrain Claude's output to your schema.
- (Claude context) A schema does not enforce every business rule, for example numeric ranges. Check those rules in code.
- (Claude context) Do not assume that `content[0]` is text. A response is a list of typed blocks, such as `thinking`, `text`, and `tool_use`.
- WebSockets (RFC 6455) keep one full-duplex channel open after an HTTP upgrade. Use them when both sides send data continuously, such as live audio.
- WebSockets need more infrastructure: upgrade-aware load balancers, heartbeats, and reconnect logic.
- (Claude context) Common design: the backend streams from Claude and relays tokens to the browser by SSE or WebSocket. The API key stays on the server.
- Semantic versioning is `MAJOR.MINOR.PATCH`: breaking change, compatible feature, compatible bug fix.
- (Claude context) A prompt or model change is a behavior change. It needs the same review and eval gate as code.
- If a key reaches a shared repository, revoke and replace it at once. A history rewrite alone does not remove the risk.
- (Claude context) Unit tests mock the Claude client, so they are fast, free, and deterministic.
- (Claude context) Evals run the real model on a fixed dataset and score the outputs. Gate on score thresholds, not on exact text.
- (Claude context) Model output is non-deterministic, so a few samples prove little. Use enough cases to show a real change.
- Canary or staged rollout: send a small share of traffic to the new version, compare metrics, then increase the share.
- Untrusted text (user input, web pages, tool results) stays separate from instructions.
- Tests mock the client and cover each error path.
- Refactoring changes internal structure and keeps observable behavior the same. A behavior change is not a refactor.
- Put tests in place first. For legacy code, write characterization tests that record what the code does today.
- (Claude context) For a prompt, the eval suite is the characterization test. Record a baseline score before you edit.
- Small-scale refactors: rename, extract a function, remove duplication, replace magic values with named constants.
- (Claude context) Split one giant prompt into focused prompts or a chain of steps. Compare each step's eval score with the baseline.
- Large-scale: use the strangler fig pattern. Put a facade in front of the old system and move one capability at a time.
- Avoid a big-bang rewrite. It puts all the risk in one cutover and often loses behavior that nobody wrote down.
- (Claude context) Shadow mode runs the new path on real traffic but returns the old result. Compare both outputs offline.
- The chain: business goal, then functional and infrastructure requirements, then architecture, then acceptance tests and evals.
- A business problem, such as "help support agents answer faster", is not yet a requirement. Derive the requirements from it.
- A functional requirement is a checkable statement of behavior, for example "classify each ticket into one of four queues".
- A vague goal, such as "fast and accurate", cannot be designed against or verified. Rewrite it with a measure.
- Infrastructure (non-functional) requirements are constraints that the deployment must meet. The business problem rarely states them.
- Derive infrastructure requirements from four questions: latency, scale, residency, and identity.
- Latency: how fast, measured where the user is? Scale: how many requests, and at what peak?
- Residency: where is the data processed, under which regulation? Identity: who acts, with which credentials, and what is audited?
- Capture infrastructure requirements at the start, before someone chooses a platform for other reasons.
- A prompt template, a model, or a platform is a design choice, not a requirement. It must follow from the requirements.
- A short requirements record lists behaviors, constraints, and the regulation behind each constraint. It lets you defend the platform choice.
- (Claude context) Each functional requirement becomes an eval case and a review criterion.
- (Claude context) A human-approval step, such as "a person approves each summary before it is stored", is a functional requirement.
- Generic phases: plan, design, build, test, deploy, operate, maintain, and retire.
- (Claude context) The course uses: requirements, design, build, test, deploy, operate, iterate. Iterate feeds production findings back into requirements.
- Frameworks: waterfall (sequential phases), agile (short iterations), DevOps (continuous delivery and operations), ITIL (IT service management).
- A gate is a decision to move from one phase to the next. A regulated project must not skip a gate.
- Example gates: no build until the platform meets the residency rule; no full production until the eval passes against the pinned baseline.
- Placement: a residency rule is requirements, a platform choice is design, and writing the eval suite and rubric is test.
- Placement: pinning the full model ID and keeping the prior version is deploy. Gating promotion on the eval is also deploy.
- Placement: instrumenting cost, latency, and errors in production, and enforcing guardrails, is operate.
- Maintain covers bug fixes, SDK and dependency upgrades, API version changes, and model migrations.
- (Claude context) Anthropic deprecates a model first and retires it later. A retired model ID returns `404` `not_found_error`.
- (Claude context) Track deprecation notices. Run your evals on the successor model, and migrate before the retirement date.
- (Claude context) A new model or API version can reject old parameters with a `400` error. Test each upgrade in staging first.
- (Claude context) Prompt drift: untracked prompt edits or a model change move behavior away from the tested baseline. Version control and evals catch it.
- (Claude context) Eval regression: a change drops scores below the baseline. The deploy gate blocks it; scheduled eval runs catch slow drift.
- Retire: move users off, revoke API keys, archive prompts and evals, and delete data under the retention policy.
