# CCDV-F fast path (★ lines only, heaviest domains first)

This is the short version of `cram-guide.md`. It keeps every ★ rule, every decision rule, and the starred traps and names. Read it top to bottom once. Then drill with `trainer.html`.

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

- "Fix the description" after an ID validation error. Correct routing proves the description works; the pairing broke. (S09) `[m2a]`
- "We split it into chunks" is not batching. Chunking is serialization with extra steps. (S25) `[m2b]`
- Do not assume that batch results come back in submission order. Match them on `custom_id`. (S25) `[m2b]`
- Familiarity trap: "easy-to-build and allowed-to-ship are different criteria". (S12) `[m5]`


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

- "It runs, so it is reusable." Running and reusable are different finishing states. (S03) `[m5]`
- "The repo has CLAUDE.md, so every surface follows it." Only Claude Code and the Agent SDK load it. (M2 S16) `[new-mx]`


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

- "It installed cleanly, so it works." Absolute paths and undeclared environment variables fail at run time. (S10) `[m3]`
- "On AWS" is not "inside the AWS boundary". Claude Platform on AWS runs inference outside it. (S08) `[m5]`

**Names, numbers, exact strings**

- `claude-haiku-4-5` is a convenience alias (pre-4.6 example). `claude-haiku-4-5-20251001` is a pinned snapshot. (S08) `[m5]`
- Six platforms: first-party API; Claude Platform on AWS; Claude in Amazon Bedrock; Claude on Amazon Bedrock (legacy); Vertex AI; third-party. (S08, S19B) `[m5]`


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

- "Retry the same request" after a validation error. A corrupted turn in history fails again on every retry. (S11) `[m2a]`
- `time.sleep(0)` in a retry loop. Instant retries count as new requests and deepen the limit. (S09, S10) `[m4]`

**Names, numbers, exact strings**

- Stream events in order: `message_start`, `content_block_start`, `content_block_delta`, `content_block_stop`, `message_delta`, `message_stop`. (S10) `[m2a]`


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

- "Parallel agents finish sooner." On coupled work, the bill multiplies and quality barely moves. (S12) `[m4]`


### 1.2 Agent SDK Construction and Hooks — 5.667% (≈ 3.4 items)

**★ Must know**

- Choose the wiring path by deployment and compliance constraints, not by prototype speed. (S16) `[m2a]`
- Managed Agents sessions are stored server-side. PHI or ZDR work goes to the Agent SDK or a raw loop on a covered configuration. (S16) `[m2a]`
- Put a human-in-the-loop check before any irreversible tool call. Ask: what is the worst outcome without a human check? (S16, S17) `[m2a]`
- A hook's `matcher` selects tool names. A `Bash` matcher never fires for Write or Edit. Match the tools that carry the data you check, such as `"Write|Edit"` for `file_path`. (S05) `[new-mx]`
- On `PreToolUse`, exit code `2` blocks the call, and so does a JSON `permissionDecision` of `deny`. Exit `1` is a non-blocking error. A `PostToolUse` hook cannot block, because the tool already ran. (S05; the rest is outside course: code.claude.com hooks reference) `[new-mx]`
- In the Agent SDK, `allowed_tools` only pre-approves. Unlisted tools stay available, and `bypassPermissions` approves them too. For a read-only agent, pair the list with `dontAsk`. (outside course: code.claude.com agent-sdk permissions) `[new-mx]`
- An `AgentDefinition` needs `description` and `prompt`. If you omit `tools`, the subagent inherits every tool. List `tools` to restrict it. (outside course: code.claude.com agent-sdk subagents) `[new-mx]`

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

- "`allowed_tools` makes the agent read-only." It only pre-approves. Use `dontAsk`, or remove tools with `disallowed_tools`. (outside course: code.claude.com agent-sdk permissions) `[new-mx]`
- A hook that prints a warning, or that ends with `exit 1`, or that sits on `PostToolUse`. None of them blocks the call. (S05, S07) `[new-mx]`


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

- "Use a bigger context window." The course says a bigger window does not solve an oversized task. (S13) `[m2a]`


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

- "Increase `max_tokens`" for a context problem. It controls output length, not how much context Claude reads. (S15) `[m2a]`
- Test thumbnails hide the production cost. A high-resolution original on the newest models can cost many times more. (S27) `[m2b]`
- Incomplete results at session four looked like a tool selection failure. The real cause was the memory architecture. (S20) `[m2b]`


### 6.2 Prompt Revision — 3.75% (≈ 2.2 items)

**★ Must know**

- Diagnose the failure type before you re-prompt. Then add the one technique that matches it. (S02) `[m2a]`
- Wrong shape, such as prose instead of a label or JSON, means a missing output constraint. (S02) `[m2a]`
- Scope drift or tone shift that grows over turns means an underspecified system prompt. (S02) `[m2a]`
- Right task but invented structure means you need few-shot examples. Examples show a pattern that a description cannot pin down. (S02) `[m2a]`
- Longer is not better. The model matches output length and style to the input, so a verbose prompt adds latency, not accuracy. (S03) `[m2a]`

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Right content, wrong shape; the parser breaks | Output constraint, plus few-shot pairs | More description; "be concise" | Shape is structural (S02, S03) | `m2a` |

**Traps**

- "Add more words", "be concise", or "please format this correctly". Rewording does not add the missing structure. (S02, S03) `[m2a]`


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

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Machine-readable output at volume | Structured outputs with `output_config.format` | "Return only JSON" plus parse-and-retry | The API enforces the schema (S02) | `m2a` |
| Output must parse as JSON or code | Code-graded check | Exact string match | A valid reordering fails a string match. (S02) | `m4` |

**Traps**

- "The schema is guaranteed, so skip the checks." Refusals and `max_tokens` truncation still return unmatched output. (S02) `[m2a]`


### 6.4 Grounding and Source Citation — 3.75% (≈ 2.2 items)

**★ Must know**

- Send each source as its own `document` block with `citations: {"enabled": true}`. The API returns citations with guaranteed valid pointers to the provided documents. Quotes that the model types in free text carry no such guarantee. (Citations docs) `[new-d6]`
- Citations and structured outputs are incompatible. Citations on a `document` or `search_result` block plus `output_config.format` return 400. (Citations docs) `[new-d6]`
- A `search_result` block (`source`, `title`, `content` text blocks, `citations`) lets Claude cite your own retrieved passages. It goes in a tool result or a user message, never an assistant message. (Search results docs) `[new-d6]`
- Give Claude an exit: permission to say "I don't know", or an exact "not found" reply. For long documents (over 20k tokens), ask for word-for-word quotes first, then answer only from them. (Reduce hallucinations docs) `[new-d6]`
- Put long documents at the top and the question last (up to 30% better quality in tests). Wrap each document in `<document>` with `<source>` and `<document_content>`. (Prompting best practices docs) `[new-d6]`
- Choose full context or retrieval by corpus size, cost, and freshness. A small, stable corpus that you query often goes whole into the prompt as a cached prefix. A huge or fast-changing corpus needs retrieval at query time. Put `cache_control` on the top-level `document` block: response citation blocks cannot be cached, but source documents can. (Prompt caching docs, Citations docs, M2 S13) `[new-d6]`

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Answers must be traceable to supplied documents | `document` blocks with `citations.enabled` | A prompt that asks the model to type quotes and section numbers | API-parsed pointers are valid by construction. (Citations docs) | `new-d6` |
| Small, stable corpus, many questions a minute | Whole corpus in context as a cached prefix | A chunking and embedding pipeline | Cache reads cost a fraction, and there is no index to sync. (Prompt caching docs) | `new-d6` |
| Huge corpus, or pages edited hourly | A search tool at query time that returns `search_result` blocks | Full corpus in every prompt, or a nightly index | It does not fit, and an edit breaks the cache or the index. (M2 S13, Search results docs) | `new-d6` |
| Per-field sources and a JSON shape | `field: value` lines with citations, parsed in code | Citations together with `output_config.format` | That pair returns 400. (Citations docs) | `new-d6` |

**Traps**

- "Add a rule: never invent a quote." A bigger model or a second self-review pass is the same mistake. Only API citations give verifiable pointers. (Citations docs) `[new-d6]`
- Citations plus a JSON schema, then a retry or a higher `max_tokens`. A 400 here is a design conflict, and a JSON-only prompt suppresses citations. (Citations docs) `[new-d6]`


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


### 5.2 Model Tier Selection and Release Planning — 4% (≈ 2.4 items)

**★ Must know**

- Four tiers: Fable (most capable), Opus, Sonnet (balanced default), Haiku (speed and cost). (S03) `[m1]`
- Start with Sonnet. Move up only when an eval shows a miss. Move down to Haiku only when an eval shows the quality drop is acceptable. (S03) `[m1]`
- Start with Sonnet. Step up to Opus only when an eval shows that Sonnet misses the quality bar. (S10A) `[m4]`
- The most common and most expensive mistake is the most capable model by default. (S10A) `[m4]`
- For mixed traffic, use a default model plus an override on a cheap signal. For uniform traffic, pin one model. (S10A) `[m4]`
- Aliases such as `opus` and `sonnet` evolve over time. They can resolve to different versions on different platforms. (S08, S19B) `[m5]`
- Promote through the eval. Send some traffic to the new version, compare with the pinned baseline, then promote or roll back. (S08) `[m5]`

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Which tier first? | Sonnet; let an eval move you up or down | Biggest model by default | Course default (S03) | `m1` |
| Mixed simple and complex traffic | Default model plus an Opus override | One model for all traffic | One model overpays or underperforms. (S10B) | `m4` |
| Production calls an alias such as `model="opus"` (S09) | Pinned full ID, retained prior version, eval gate | Parser hotfix with the alias kept | The hotfix leaves the deployment unpinned. | `m5` |
| A newer snapshot is available (S08) | Partial traffic, compare with pinned baseline, promote or roll back | Switch everything at once | The eval is the deployment gate. | `m5` |

**Traps**

- "Use the biggest model to be safe." The course calls this the most common and most expensive mistake. (S10A) `[m4]`
- An alias gives "the latest model for free". The price is an untracked change to your output. (S09) `[m5]`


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

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Same system prompt and tools on every turn | Prompt caching on the stable prefix | A smaller model only to cut cost | Highest-leverage cost cut (S13) | `m2a` |
| Requests more than five minutes apart | `ttl` `1h` | default cache lifetime | Default expires before reuse (S12) | `m3` |
| Long fixed prompt reused many times a minute | Prompt caching on the stable prefix | Caching live-state content | A hit needs an identical prefix within the TTL. (S11) | `m4` |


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

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Open-ended quality, such as a faithful summary | Calibrated LLM-as-judge with a rubric | Code check for a non-empty string | Only a judge can score faithfulness. (S02) | `m4` |
| One class is 3% of cases, and a stub that never predicts it scores 97% | Precision and recall for that class on a real-traffic set | Higher accuracy bar, more routine cases | Accuracy hides the rare class. (standard practice; docs: develop-tests lists the metrics) | `new-d4` |

**Traps**

- "It worked a dozen times by hand." Manual tries use the inputs you pictured, so edge cases stay untested. (S03) `[m4]`
- "Accuracy is 97%, ship it." A stub that always predicts the majority class passes the same gate. (standard practice; docs: develop-tests lists the metrics) `[new-d4]`


### 4.2 Failure-Mode Diagnosis — 5% (≈ 3.0 items)

**★ Must know**

- An integration test exercises the handoff between two components. Most silent failures hide at this seam. (S05, S06) `[m4]`
- Read the trace to the first step with a wrong value. If the assembled prompt holds the right context and the answer is wrong, the fault is in model output. (S05, S06) `[new-d4]`
- If the prompt or tool result is empty, malformed, or incomplete, the fault is in the integration layer, even when the final symptom looks like a model fault. (S05, S06) `[new-d4]`
- A refusal arrives as HTTP 200 with `stop_reason: "refusal"` and often shows up as a parse error later. Check `stop_reason` before you parse. (M2 S02, S08) `[new-d4]`
- A recovery fixes the cause only when it acts at the layer where the failure starts. A regex, a retry, a bigger model, a lower temperature, and more prompt text treat the symptom. (S02, S06; M2 S02) `[new-d4]`

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Unit and functional tests pass, end-to-end fails | Fix the handoff and add an integration test | Fix the parser or reword the prompt | The fault is at the seam. (S06, S07) | `m4` |
| The assembled prompt holds the right clause, and the answer contradicts it | Verbatim supporting quote per claim; retract any claim without one | Retriever fix, handoff test, bigger `max_tokens` | The trace shows that integration worked. (S06; docs: Reduce hallucinations) | `new-d4` |
| 0 chunks or malformed context, then a confident answer | Fix retrieval or the handoff; code returns "no source found" on empty context | "Never guess" prompt line, bigger model, lower temperature | The model fills an empty context from memory. (S06, S08) | `new-d4` |
| "Done" reply with no `tool_use` block, and the tool is absent from the request | Register the tool on that route; test that "done" needs a tool call | "Always use tools" prompt line, temperature change | The request never offered the tool. (M2 S16) | `new-d4` |
| `JSONDecodeError`, and step 3 shows HTTP 200 with `stop_reason` refusal | Check `stop_reason` before parsing; log and route refusals | Regex extraction, raise `max_tokens`, prompt line | There is no JSON to parse. (M2 S02, S08) | `new-d4` |

**Traps**

- Fixing the symptom: a regex that pulls the label from prose, a retry on a parse error, a bigger model, or a lower temperature. Each leaves the cause in place. (S02, S06; M2 S02) `[new-d4]`
- Blaming the model first. Open the prompt that the model actually received in the trace before you change any prompt text. (S05, S06) `[new-d4]`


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

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Wrong pick between two similar tools | When and when-not sentences in both descriptions | Renaming; a bigger model | Overlap gives no routing signal (S07, S08) | `m2a` |
| Write tool runs too early or too broadly | Restrictive description with preconditions and exclusions | Bare description | The model routes on description language (S18) | `m2b` |
| Two tools with similar descriptions get confused | Purpose plus exclusion condition in each description | More distinct input schemas | Claude selects tools by description (S27) | `m2b` |
| A tool throws during execution | `tool_result` with `is_error: true` | Empty result | Claude can react only to a visible failure. (S08) | `m4` |
| A tool result is bigger than the next step needs | Trim in the tool's code and return a stable ID; use an instructive `is_error` message | "Ignore other fields" in the prompt; a larger window; a bare "failed" | The model sees only what the tool returns (S13, S08) | `new-mx` |

**Traps**

- A tool wrapper that swallows the error and returns empty. The model treats it as data and answers wrongly with confidence. (S08) `[m4]`


### 8.2 MCP Server Development and Integration — 3.333% (≈ 2.0 items)

**★ Must know**

- An MCP server exposes tools, resources, and prompts. Claude Code has a built-in MCP client. (S12) `[m3]`
- stdio runs the server as a local subprocess over standard input and output. Use it for local tools and personal scripts. (S12) `[m3]`
- HTTP is the recommended transport for any server that does not run locally. SSE is legacy, superseded by HTTP. (S12) `[m3]`
- Scope decides who loads the server: local (`~/.claude.json`), user, project (`.mcp.json`), or enterprise (admin-managed). (S12) `[m3]`
- A shared team server needs HTTP plus project or enterprise scope. Match transport to where the server runs before you choose scope. (S12, S20) `[m3]`
- Tools are model-controlled, resources are application-controlled, and prompts are user-invoked. Reference data that the user picks for context is a resource. (S12; control split is outside course: modelcontextprotocol.io server concepts) `[new-mx]`
- The API MCP connector reaches only HTTP-exposed servers. Host a stdio server over HTTP before a backend can use it. (M2 S07) `[new-mx]`

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Personal tool on your machine only | stdio + local scope | project scope | Runs only on your machine (S12, S14) | `m3` |
| Remote server for everyone who clones the repo | HTTP + project (`.mcp.json`) | stdio, SSE, local scope | Configuration travels with the code (S12, S14) | `m3` |
| Personal utility in all your projects | user scope | project scope | Personal; not in the repo (S12) | `m3` |
| Server every developer in the org must have | HTTP + enterprise scope | per-developer setup | Admin pushes it (S12, S14) | `m3` |
| Read-only data that the user selects for context | A resource (templated if it takes a parameter) | A tool the model calls; a prompt | The client fetches it by address (S12) | `new-mx` |

**Traps**

- stdio for a remote server, or project scope for a private experiment. (S14) `[m3]`


### 8.3 Capability Mechanism Selection — 3.333% (≈ 2.0 items)

**★ Must know**

- MCP moves tool definitions out of each application into a server. You build once, and every MCP client gets access. (S12) `[m3]`
- In the API MCP connector, `mcp_toolset` `enabled` flags decide which tools the model sees. Permission rules decide which exposed tools may run. (S12) `[m3]`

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

- `--output-format json` for streaming. It prints one result at the end; only `stream-json` emits events as they happen. (docs: headless) `[new-d3]`
- Per-surface configuration copies or a sync script. Terminal, VS Code, JetBrains and desktop read the same project files. (docs: overview, settings) `[new-d3]`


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

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Guidance for one part of the codebase | `.claude/rules/` file with `paths` | CLAUDE.md; subfolder without `paths` | Loads only for matching files (S05) | `m3` |
| An action must run on every edit or every turn | hook (`PostToolUse`, `Stop`, `SessionStart`) | CLAUDE.md line; skill | The hook fires regardless of the model (S05) | `new-d3` |
| A workflow must run only when a person types its name | skill with `disable-model-invocation: true` | CLAUDE.md "never auto-run"; shorter description | Configuration removes automatic loading (S08) | `new-d3` |
| A setup on one laptop must reach many repos, versioned | plugin through a marketplace | hand copies; README; CLAUDE.md merge | One versioned install (S08) | `new-d3` |

**Traps**

- A subfolder of `.claude/rules/` as scoping. Only `paths` frontmatter scopes a rules file. (S05) `[m3]`
- A stronger CLAUDE.md line, capitals, or a skill for an every-time action. Only a hook runs every time. (S05) `[new-d3]`
- A managed allowlist alone to push a marketplace. It restricts sources but registers nothing. (S08) `[new-d3]`
- Expecting a subagent to inherit the parent's skills, or a prompt line or bigger model to supply one. List the skill in the custom subagent. (S05) `[new-d3]`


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

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Agent reads pages, files, or email | Treat content as data; a hook gates actions | Trusting users or a prompt line | Injection arrives through content. (S14, S15) | `m4` |
| Fetched content feeds the next call (S15, S16) | Wrap it as data (`treat_as_data`) | Pass it through as prompt text | Untrusted content must not act as instructions. | `m5` |
| Injected text can steer a tool argument or a rendered link | An allowlist enforced in code before the tool runs or in the renderer | A prompt rule; a blocklist; removing the tool | Code holds when the model is steered, and the function survives (S14) | `new-mx` |

**Traps**

- "Our users are internal, so the inputs are trusted." The injection comes from the page, not from the user. (S15) `[m4]`
- A firmer system-prompt line or delimiters as the only defense. Both are soft boundaries. (S14) `[m4]`
- A blocklist of the attacker's domain, or a prompt line about "no data in URLs". The attacker picks a new domain; only an allowlist in code holds. (S14) `[new-mx]`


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

- A CLAUDE.md line for a "must" or "never" need. Instructions land most of the time; hooks and deny rules enforce. (S05, S13) `[m3]`
- A `PostToolUse` hook to block an action. It fires after the call; only `PreToolUse` with exit `2` blocks. (S07) `[m3]`
- `bypassPermissions` "because the task is routine". It silences the one prompt that matters. (S03) `[m3]`
- "Each component passed its own tests" says nothing about the seam between them. (S15) `[m5]`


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

**Decision rules (scenario → choice)**

| Scenario signal | Choose | Do NOT choose | Why | Src |
| --- | --- | --- | --- | --- |
| Authorization tied to each user | OAuth | shared API key | Identity is part of authorization (S15) | `m3` |
| Service account, such as a CI job | API key in an environment variable | OAuth; key in a file | Runner injects the secret (S15, S17) | `m3` |
| Secret shared by many services or audited | secret store | per-host copies | One rotation; reads recorded (S15) | `m3` |
| Agent needs an API key | Environment variable or secret manager | Committed configuration | Committed keys stay in history and block rotation. (S14) | `m4` |
| A browser, or an app that users can inspect, needs Claude | A back end that holds the key and calls the API | Obfuscating, fetching, or capping a key in the client | The client can read whatever it holds. (Authentication docs) | `new-d6` |

**Traps**

- Overwriting a leaked key in a new commit. History keeps the key, so rotate it. (S13) `[m3]`
- Hide, delay, or cap a key that the browser still holds: obfuscation, a key fetched at page load, `localStorage`, or a spend cap. Remove the key from the client. (Authentication docs) `[new-d6]`

