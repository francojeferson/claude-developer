# API mechanics — exact facts reference

Source: the Claude API reference files in the `claude-api` skill bundle 2.1.334 (`shared/`, `python/claude-api/`). Every fact comes from them.
Legend: `[ID]` = blueprint skill. ★ = very likely tested. (beta) and (model-specific) = confirm before you rely on it.

## Messages API basics

- [2.4] ★ Every request needs `model`, `max_tokens`, and `messages`. A missing one returns 400 `invalid_request_error`.
- [2.1] ★ The API is stateless. Send the full conversation history on every request. The message-threads beta is the only exception.
- [2.1] ★ The first message must be `user`. Put the system prompt in the top-level `system` parameter.
- [2.1] `response.content` is a list of typed blocks (`text`, `thinking`, `tool_use`). Check `.type` before you read `.text`.
- [2.1] Vision: send an `image` block whose `source` is `base64` (with `media_type` and `data`) or `url`.
- [2.1] Log `response._request_id` (from the `request-id` header) when you report a failure.
- [2.1] (model-specific) A mid-conversation `{"role": "system"}` message adds operator instructions without editing `system`. It must follow a `user` message and cannot be `messages[0]`.
- [5.1] ★ Adaptive thinking, `thinking: {type: "adaptive"}`: Claude sets thinking depth per request and interleaves thinking between tool calls. There is no budget to tune.
- [5.1] ★ Effort, `output_config: {effort: ...}`: `low`, `medium`, `high`, `xhigh`, or `max`. It trades thoroughness against token efficiency.
- [5.1] ★ Lower effort gives fewer, more consolidated tool calls, less preamble, and terser confirmations. `medium` is often a good balance. Use `max` when correctness matters more than cost.
- [5.1] Older models use `thinking: {type: "enabled", budget_tokens: N}`. The minimum is 1024. `budget_tokens` >= `max_tokens` returns 400.
- [5.1] (model-specific) The newest models return 400 for `budget_tokens`, `temperature`, `top_p`, and `top_k`. On API version `2026-10-21`, the three sampling parameters return 400 on every model.
- [5.1] (model-specific) Claude Haiku 5.5 thinks by default, and its thinking counts toward `max_tokens`.

## stop_reason values and what your code must do for each

| [ID] `stop_reason` | Meaning | What your code must do |
|---|---|---|
| [2.1] ★ `end_turn` | Claude finished naturally. | Treat the response as final. In a tool loop, stop. |
| [2.1] ★ `max_tokens` | Output hit the `max_tokens` cap. | Treat output as possibly incomplete. Raise `max_tokens` or stream. Never run this turn's `tool_use` blocks. |
| [2.1] `stop_sequence` | Output hit a custom stop sequence. | Treat it as an expected stop. |
| [8.1] ★ `tool_use` | Claude wants to call tools. | Run them, send all `tool_result` blocks in one `user` message, and call again. |
| [1.3] ★ `pause_turn` | The server-side tool loop hit its limit (default 10 iterations). | Append the assistant content and re-send. Add no "Continue." message. |
| [6.3] ★ `refusal` | Claude refused for safety reasons. | Run no tools from this turn. Distrust schema output. Read `stop_details`. |

- [6.3] ★ A truncated tool input usually parses as a valid partial object. The `max_tokens` stop reason is what catches it.
- [6.3] A refusal can cut a `tool_use` block off mid-input. `stop_details` gives the `category` and `explanation`.
- [1.3] Cap `pause_turn` resumes with a `max_continuations` limit (for example, 5) to prevent infinite loops.

## The tool-use loop and tool_result rules

- [8.1] ★ A tool needs `name`, `description`, and `input_schema` (JSON Schema). Describe each property, and use `enum` for fixed values.
- [8.1] ★ Claude uses the description to decide when to call the tool. State when to call it, not only what it does.

| [ID] `tool_choice` | Behavior |
|---|---|
| [8.1] ★ `{"type": "auto"}` | Default. Claude decides whether to use tools. |
| [8.1] `{"type": "any"}` | Claude must use at least one tool. |
| [8.1] `{"type": "tool", "name": "..."}` | Claude must use the named tool. |
| [8.1] `{"type": "none"}` | Claude cannot use tools. |

- [8.1] By default, Claude can request several tools per response. `"disable_parallel_tool_use": true` allows at most one.
- [8.1] (model-specific) Opus 5.5, Sonnet 5.5, Fable 5.1/5.2, and Mythos 5.1/5.2 return 400 for `any` and `tool`. Use `auto`, name the tool in the prompt, and set `strict: true`.
- [8.1] `auto` does not guarantee a call. Check for a `tool_use` block, and re-prompt if none came back.
- [1.3] ★ Manual loop: call the API, run the tools, append the results, and repeat until `stop_reason` is `end_turn`.
- [1.3] ★ Append the full `response.content`, not only its text. It keeps the `tool_use` blocks that your results answer.
- [8.1] ★ Answer all calls of a response together: all `tool_result` blocks in one `user` message, each with the matching `tool_use_id`.
- [8.1] ★ When a tool fails, return a `tool_result` with `"is_error": true` and an informative message. Claude typically tries another approach or asks for clarification.
- [1.2] (beta) The SDK tool runner runs this loop. It supports approval gates, result changes, streaming, and a `max_iterations` cap.
- [1.2] Approval gates do not need a manual loop. Use a manual loop only for control the runner does not expose, such as a custom transport.
- [8.1] ★ Your own tools and the client tools (bash, text editor, memory) run in your harness. Server tools (code execution, web search, web fetch, tool search) run on Anthropic infrastructure.
- [8.1] Bash and text editor tools are schema-less. Declare only `type` and `name`, with no `input_schema`.
- [8.1] ★ Promote an action from bash to a dedicated tool to gate, render, audit, or parallelize it. A `send_email` tool is easy to gate; a `curl` string is not.
- [8.1] ★ Gate tools with side effects (email, database changes, payments) behind human approval. Tool inputs are untrusted model output, so validate them first.
- [8.1] Bash: use an allowlist of executables, because a blocklist is not sufficient. File tools: reject any `path` that escapes the project root.
- [8.1] Too many tools can confuse the model. Use tool search when many tools exist but few apply per request.
- [1.3] Programmatic tool calling runs tool calls inside a script in the code-execution container. Only the final output enters Claude's context.
- [1.3] Context editing (beta) prunes stale tool results. Compaction (beta) summarizes near the limit. Memory keeps state across sessions.

## Streaming: event sequence and what each event carries

- [2.1] ★ `client.messages.stream()` accumulates state and gives `text_stream` and `get_final_message()`. `messages.create(..., stream=True)` gives raw events and no final message.

| [ID] Event (file order) | What it carries |
|---|---|
| [2.1] `message_start` | Message metadata. Fires once, at the beginning. |
| [2.4] `content_block_start` | A new `text`, `thinking`, or `tool_use` block begins. |
| [2.4] `content_block_delta` | Incremental content: `text_delta`, `thinking_delta`, or `input_json_delta`. |
| [2.4] `content_block_stop` | The block is complete. |
| [2.4] ★ `message_delta` | Message-level updates: `stop_reason` and usage. |
| [2.4] `message_stop` | The message is complete. Fires once, at the end. |

- [2.4] ★ Tool input streams as `content_block_start`, then `input_json_delta` fragments, then `content_block_stop`.
- [2.1] By default, the API buffers and validates each tool-input parameter before it streams it. `eager_input_streaming: true` streams it at once, without validation.
- [6.3] With eager streaming, validate the parsed input against the schema before you run the tool. Python raises `ValueError` only for JSON it cannot parse.
- [2.4] ★ The Python SDK raises `ValueError` for a non-streaming request that it estimates will take over about 10 minutes. Stream, or set `timeout` explicitly.
- [2.4] ★ Default to streaming. `get_final_message()` gives the complete response with timeout protection.
- [2.4] An interrupted stream can leave incomplete content. Wrap the whole stream to catch `APIConnectionError`, `RateLimitError`, and `APIStatusError`.

## Errors: status code → error type → retryable? → what to do

| [ID] Code | Error type | Retryable? | Common cause | What to do |
|---|---|---|---|---|
| [2.4] ★ 400 | `invalid_request_error` | No | Bad JSON or parameters, bad message order, input over the context window | Fix and validate the request |
| [4.1] 401 | `authentication_error` | No | Missing, invalid, or revoked API key | Set `ANTHROPIC_API_KEY` |
| [2.4] 402 | `billing_error` | No | Billing or payment problem | Do not retry |
| [4.1] 403 | `permission_error` | No | Credential not allowed (organization, workspace, region) | Check access in the Console |
| [4.1] ★ 404 | `not_found_error` | No | Model ID typo, retired model, model not available to you, bad endpoint | Use exact IDs; call `GET /v1/models` |
| [2.4] ★ 413 | `request_too_large` | No | Body too large, for example images | Resize images, truncate history, split documents |
| [2.4] ★ 429 | `rate_limit_error` | Yes, except a spend-cap 429 | RPM, ITPM, or OTPM limit; monthly spend cap | Back off; honor `retry-after` |
| [2.4] ★ 500 | `api_error` | Yes | Anthropic service issue | Retry with exponential backoff |
| [2.4] ★ 529 | `overloaded_error` | Yes | API temporarily overloaded | Back off, spread requests, queue, or try another model |

- [2.4] ★ Input over the context window is 400 `invalid_request_error` (`prompt is too long`), not 413.
- [2.4] ★ A spend-cap 429 has no `retry-after` header, and `error.details.error_code` is `enforced_spend_limit_reached`. Retries fail until access resumes.
- [4.1] A missing model and a model that you cannot use return the same 404. A beta header that is not enabled returns 400, not 403.
- [7.3] A 401 can come from an OAuth token sent in `x-api-key`; use `Authorization: Bearer`. A stale `ANTHROPIC_API_KEY` wins over `ANTHROPIC_AUTH_TOKEN`.
- [4.1] Error body: `{"type": "error", "error": {"type": ..., "message": ...}, "request_id": ...}`.
- [2.4] ★ Catch typed exceptions, not message strings: `BadRequestError`, `AuthenticationError`, `PermissionDeniedError`, `NotFoundError`, `RateLimitError`, `InternalServerError`, `APIConnectionError`.
- [2.4] ★ Order `except` clauses from the most specific subclass to the base class (`APIStatusError`). A single catch-all discards the error category.
- [2.4] In Python, `APIConnectionError` (no response) is a sibling of `APIStatusError`. Every `APIStatusError` subclass exposes `.type`, the error type string.

## Retries, timeouts, SDK defaults

- [2.4] ★ The Python SDK retries connection errors, 408, 409, 429, and >=500 with exponential backoff. The default is `max_retries=2`; `0` turns retries off.
- [2.4] ★ In custom retry code, do not retry 4xx errors other than 429. Fix the request.
- [2.4] ★ The default request timeout is 10 minutes. On timeout, the SDK raises `APITimeoutError` and retries per `max_retries`.
- [2.4] `client.with_options(timeout=..., max_retries=...)` overrides one call without changing the client. `anthropic.Timeout(...)` sets separate `connect`, `read`, and `write` limits.
- [7.3] The default client reads `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, or an `ant auth login` profile. Do not hard-code keys.
- [2.1] `AsyncAnthropic` is the async client. `ANTHROPIC_LOG=debug` turns on SDK logging.
- [2.4] (model-specific) Some 400s never clear on a retry of the same body. An example is a thinking block "bound to a different conversation".

## Prompt caching: rules, minimum sizes, TTLs, pricing multipliers, placement, silent invalidators, usage fields

- [5.3] ★ Caching is a prefix match. A one-byte change at any position invalidates the cache from that position onward.
- [5.3] ★ Render order is `tools` → `system` → `messages`. A breakpoint on the last system block caches tools and system together.
- [5.3] ★ `cache_control: {"type": "ephemeral"}` sets a breakpoint with the default 5-minute TTL. `"ttl": "1h"` sets one hour.
- [5.3] ★ A request allows at most 4 breakpoints: on system text blocks, tool definitions, or message content blocks.
- [5.3] Top-level `cache_control` enables automatic caching. It marks the last cacheable block, moves forward each turn, and uses one of the 4 slots.
- [5.3] Use explicit breakpoints when the prompt ends in unique content or blocks need different TTLs. Longer TTLs must come before shorter ones.

| [ID] Minimum cacheable prefix (model-specific) | Models |
|---|---|
| [5.3] 512 tokens (the file says to confirm in the docs) | Opus 5.5, Opus 5, Fable and Mythos 5/5.1/5.2, Sonnet 5.5, Haiku 5.5 |
| [5.3] 1,024 tokens | Opus 4.8, Sonnet 5, Sonnet 4.6, Sonnet 4.5, Opus 4.1, Opus 4, Sonnet 4 |
| [5.3] 2,048 tokens | Opus 4.7, Mythos Preview, Haiku 3.5 |
| [5.3] 4,096 tokens | Opus 4.6, Opus 4.5, Haiku 4.5 |

- [5.3] ★ Below the minimum, nothing caches and no error appears: `cache_creation_input_tokens` is 0. The minimum is not monotonic across generations.

| [ID] Price item | Multiplier of base input price |
|---|---|
| [5.3] ★ Cache write, 5-minute TTL | 1.25× |
| [5.3] ★ Cache write, 1-hour TTL | 2× |
| [5.3] ★ Cache read | About 0.1× (model-specific: 0.05× on Opus 5.5 and Sonnet 5.5; 0.025× on Fable and Mythos 5.1/5.2) |

- [5.3] ★ Break-even: the 5-minute TTL pays off at two requests (1.35× versus 2×). The 1-hour TTL needs three (2.2× versus 3×).
- [5.3] A read refreshes the timer at no cost. The lifetime counts from the start of the request, so generation time uses it up.
- [5.3] ★ TTL by start-to-start gap: under 5 minutes, 5-minute; 5 to 60 minutes, 1-hour; over an hour, neither helps directly.
- [5.3] ★ Shared prefix, varying suffix: put the breakpoint at the end of the shared part, not at the end of the prompt.
- [5.3] Multi-turn: put the breakpoint on the last block of the newest turn. If the prompt differs from its start on every request, do not cache.
- [5.3] ★ Keep the system prompt frozen; put dates, names, and modes later in `messages`. Do not change tools or model mid-conversation; caches are model-scoped.
- [5.3] Forks (summaries, subagents) must copy the parent's `system`, `tools`, and `model` exactly to read its cache.
- [5.3] ★ Silent invalidators: `datetime.now()`, `uuid4()`, `json.dumps()` without `sort_keys=True`, iterating a `set`, user IDs, conditional sections, per-user tool sets.
- [5.3] Fix an invalidator: move it after the last breakpoint, make it deterministic (sort tools by name), or delete it.

| [ID] Change | What it invalidates |
|---|---|
| [5.3] ★ Tool definitions (add, remove, reorder) or model switch | Tools, system, and messages caches |
| [5.3] System prompt content; web-search or citations toggle | System and messages caches |
| [5.3] ★ `tool_choice` or images | Messages cache only |
| [5.3] Message content | Messages cache only |
| [5.3] `thinking` or `effort` change | Messages cache; tools and system depend on the model |

- [5.3] (model-specific) To add an instruction mid-session, append a `role: "system"` message. Editing top-level `system` re-processes the whole history uncached.
- [5.3] ★ Parallel requests with one prefix all pay full price. Send one, wait for its first streamed token, then send the rest.
- [5.3] Each breakpoint looks back at most 20 positions for an earlier entry. In long turns, add a breakpoint about every 15 positions.
- [5.3] Pre-warm with a `max_tokens: 0` request, marker on the last shared block. It returns `content: []` and bills the write, not output.
- [5.3] `max_tokens: 0` is rejected with `stream: true`, `output_config.format`, forced `tool_choice`, `thinking.type: "enabled"`, or inside a batch.
- [5.3] Caches are per workspace (Claude API, Claude Platform on AWS, Foundry) or per organization (Bedrock, Google Cloud). Organizations never share them.

| [ID] `usage` field | Meaning |
|---|---|
| [5.3] `cache_creation_input_tokens` | Tokens written to the cache (about 1.25×) |
| [5.3] `cache_read_input_tokens` | Tokens read from the cache (about 0.1×) |
| [5.3] ★ `input_tokens` | Only the uncached remainder (full price) |

- [5.3] ★ Total prompt size = `input_tokens` + `cache_creation_input_tokens` + `cache_read_input_tokens`.
- [5.3] ★ Zero `cache_read_input_tokens` across identical-prefix requests means a silent invalidator. Diff the rendered request bytes.
- [5.3] Healthy loop: reads grow each turn, writes stay small, and `input_tokens` covers only the tail. Keep a test that a repeat request reads.

## Message Batches API: limits, pricing, result handling

- [2.1] ★ `POST /v1/messages/batches` runs Messages API requests asynchronously at 50% of standard prices, on all token usage.
- [2.1] ★ A batch holds up to 100,000 requests or 256 MB. Most batches finish within 1 hour; the maximum is 24 hours.
- [2.1] Results stay available for 29 days after creation.
- [2.1] ★ Batches fit bulk work where nobody waits. When a user waits, use a synchronous or streaming call.
- [2.1] Each request has a `custom_id` and `params`. Vision, tools, and caching work; `stream`, `speed`, `fallbacks`, and `max_tokens: 0` do not.
- [2.1] Poll `batches.retrieve(id)` until `processing_status` is `"ended"`. Then read `batches.results(id)` and match each result by `custom_id`.

| [ID] Result type | What to do |
|---|---|
| [2.1] `succeeded` | Read `result.message`. |
| [2.4] ★ `errored`, error type `invalid_request_error` | Validation error: fix the request, then retry. |
| [2.4] `errored`, other error type | Server error: safe to retry. |
| [2.1] `canceled` | The request was canceled. |
| [4.1] ★ `expired` | Resubmit. |

- [5.3] Batches work with caching: give every request the same `system` block with `cache_control`.

## Structured outputs, refusals, and output validation

- [6.3] ★ Structured outputs constrain the response to a JSON schema, so a response that finishes normally (`end_turn`) is valid and parseable.
- [6.3] ★ JSON outputs use `output_config.format`. Strict tool use (`strict: true`) guarantees schema-valid tool arguments.
- [6.3] ★ Python: `client.messages.parse(..., output_format=Model)` validates the reply against a Pydantic model. Read `response.parsed_output`.
- [6.3] Raw form: `output_config={"format": {"type": "json_schema", "schema": {...}}}`. The first block is then text with valid JSON.
- [6.3] ★ Every object needs `additionalProperties: false`. Unsupported: recursive schemas, `minimum`/`maximum`, `minLength`/`maxLength`, and complex array constraints.
- [6.3] The Python and TypeScript SDKs remove unsupported constraints and validate them client-side.
- [6.3] A new schema has a one-time compilation cost. The same schema then uses a 24-hour cache.
- [6.3] ★ On `stop_reason: "refusal"`, the output may not match the schema. On `"max_tokens"`, the output may be incomplete.
- [6.3] Not compatible with citations (400) or message prefilling. Compatible with Batches, streaming, token counting, and extended thinking.
- [6.3] (model-specific) In a CMEK organization, Fable and Mythos models lack structured outputs. Validate in code there.
- [6.3] ★ Validate parsed tool input before you run the tool. On failure, do not run it; return `is_error: true` with the raw input.

## Token counting and cost

- [5.3] ★ `client.messages.count_tokens()` (`POST /v1/messages/count_tokens`) returns `input_tokens`. Counts are model-specific, so pass the model you will use.
- [5.3] ★ Do not use `tiktoken`. It is OpenAI's tokenizer and undercounts Claude tokens by about 15-20% on typical text, more on code.
- [5.3] The endpoint is stateless. To diff two file versions, count each one and subtract.
- [5.3] Input cost estimate = counted `input_tokens` × input price. Output usage is `usage.output_tokens`; when streaming, read it from `message_delta`.

| [ID] Model (model-specific) | Input / output per 1M tokens | Use in the files |
|---|---|---|
| [5.2] `claude-opus-5-5` | $4 / $20 | Default for most tasks |
| [5.2] `claude-sonnet-5-5` | $2 / $10 | High-volume production |
| [5.2] `claude-haiku-5-5` | $0.10 / $0.50 | Simple, speed-critical tasks only |

- [5.3] Cost levers: cache reads, batches (50% off), lower effort, a smaller model for simple tasks, and programmatic tool calling.

## Third-party platforms (Bedrock, Vertex AI, Foundry): what differs

- [2.3] ★ Surfaces: first-party Claude API (1P), Claude Platform on AWS (P-AWS, Anthropic-operated, same-day parity), Amazon Bedrock, Vertex AI, Microsoft Foundry.
- [2.3] ★ Check the availability table before you build. If a feature is missing, use the first-party API or a different approach.

| [ID] Feature | 1P | P-AWS | Bedrock | Vertex | Foundry |
|---|---|---|---|---|---|
| [2.1] ★ Messages, streaming, tool use | Yes | Yes | Yes | Yes | Yes |
| [2.1] Prompt caching, token counting, structured outputs, effort | Yes | Yes | Yes | Yes | Yes |
| [2.1] ★ Message Batches | Yes | Yes | No | No | No |
| [2.1] Models API | Yes | Yes | No | No | No |
| [2.4] Files API, code execution | Yes | Yes | No | No | Hosted on Anthropic only |
| [2.1] Web search | Yes | Yes | No | Basic version only | Yes |
| [2.1] Web fetch | Yes | Yes | No | No | Yes |
| [2.1] Bash, text editor, memory tools | Yes | Yes | Yes | Yes | Yes |
| [2.1] MCP connector | beta | beta | No | No | beta |
| [2.1] Managed Agents | beta | beta | No | No | No |

- [5.3] On Bedrock, some older models reject top-level `cache_control` with 400. Use explicit breakpoints there.
- [5.3] The docs also send Bedrock users to AWS's prompt caching docs for minimums and usage-field names.

## "If you see X, think Y" (10 to 15 one-line rules)

1. [5.3] `cache_read_input_tokens` stays 0 on identical-prefix requests → a silent invalidator; diff the rendered bytes.
2. [5.3] A marker, no error, and `cache_creation_input_tokens: 0` → the prefix is below the model's minimum.
3. [5.3] Writes every request, reads never cover the shared part → move the breakpoint to the end of the shared portion.
4. [5.3] Tiny `input_tokens` with a huge context → add both cache fields; `input_tokens` is only the uncached part.
5. [2.3] Bulk work, nobody waiting, cost first → Message Batches API (50% off), but not on Bedrock, Vertex, or Foundry.
6. [2.1] Python `ValueError` for a large non-streaming `max_tokens` → stream and call `get_final_message()`.
7. [6.3] `max_tokens` stop with a `tool_use` block → do not run the tool; raise `max_tokens` and retry.
8. [1.3] `pause_turn` → append the assistant content and re-send, with no "Continue." message.
9. [6.3] `refusal` → run no tools from that turn, distrust schema output, read `stop_details`.
10. [2.4] 429 with no `retry-after` and `enforced_spend_limit_reached` → spend cap; stop retrying.
11. [4.1] 400 `prompt is too long` → trim context. 413 `request_too_large` → shrink the body, such as images.
12. [4.1] 404 `not_found_error` with `model: <id>` → fix the model ID; check `GET /v1/models`.
13. [8.1] A tool failed → a `tool_result` with `is_error: true`, not an exception or an empty result.
14. [8.1] "A human must approve X" → a dedicated tool gated in the harness, not a prompt line or a blocklist.
15. [5.3] A token estimate from `tiktoken` → wrong tokenizer; use `count_tokens` with the same model.
