# CCDV-F cheat sheet — read it the hour before the exam

70 items (60 scored; 10 unscored and not marked) · 120 min, about 1.7 min per item · pass = scaled 720/1000 on the **total** score · closed book · blank = 0 · count the answers each item wants.
Marks (from 7 Dec 2026): **Apps & Integration 20%** · Agents 17% · Prompt/Context 15% · Model Selection 12% · Evals 10% · Tools/MCP 10% · Claude Code 8% · Security 8%.

## The 12 reflexes

| # | If the item says… | Pick this | Not this |
| ---: | --- | --- | --- |
| 1 | "must", "never", "guarantee" | **Enforce**: `PreToolUse` hook (exit `2` blocks), deny rule, remove the tool, scoped credential, human gate *before* the call | A prompt line, a CLAUDE.md line, "confirm first" in the prompt |
| 2 | Hidden instructions in a page, file, email, tool output | Content is **data**. Keep it apart from instructions. Least privilege. Hook on actions. | Temperature, a polite system line, a bigger model, "our users are trusted" |
| 3 | Same capability for several apps/teams | **MCP server** | Prompt logic, pasted data, a built-in tool |
| 3b | One app only → custom tool. Procedure loaded only when relevant → **Skill**. Bundle for the whole team → **plugin**. Files/shell → built-in. | | |
| 4 | Nobody waits, cost matters, bulk | **Batches API** (≈50%, ≤24 h, `custom_id`, results out of order, no multi-turn tools) | Parallel sync calls, lower `max_tokens`, smallest model |
| 5 | A user watches | **Streaming** (perceived latency; total time is the same) | Batch |
| 6 | Same long preamble on every call | **Cache the stable prefix**: stable first, volatile last, `cache_control` `ephemeral` | Caching live state; a smaller model |
| 7 | Wrong output shape / edge case | **Output constraint + few-shot**, or structured outputs (`output_config.format`, `strict: true`) | More words, "be concise", raise temperature |
| 8 | Path known in advance | **Workflow** | Agent |
| 8b | Goal known, path unknown | **Agent** (loop + exit conditions + human gate before irreversible calls) | A workflow with 40 branches |
| 9 | Context bloat / degrades after N turns | **Prune tool output, compact before the cap, subagent, external memory** | Raise `max_tokens`, bigger window |
| 10 | Wrong tool chosen | **Description**: when to use / when NOT to use, on *both* tools. Merge if they need ever-longer text. | Rename, more tools, bigger model |
| 11 | `429` / `529` / `5xx` | Backoff + jitter + cap, honor `retry-after` | Instant retry loop |
| 11b | `400` / `401` / `403` / `404` | Fail fast. Fix the request or the key. | Any retry |
| 12 | Which model? | Start **Sonnet**. Up to Opus only if the eval misses. Down to Haiku only if the eval allows. | "Biggest model to be safe" |

## Loop and stream mechanics

- The API is **stateless**: you resend history every call.
- `stop_reason`: `end_turn` = done · `tool_use` = run the tool, send `tool_result` (same `tool_use_id`) in the next **user** turn, call again · `max_tokens` = truncated · `refusal` = HTTP `200`, raise and log · `model_context_window_exceeded` = partial output · `pause_turn` = server tool paused (outside course).
- Append the **whole** assistant turn (with `tool_use` and thinking blocks, unchanged) before the `tool_result`. Answer every `tool_use`. Return parallel results together.
- Failed tool → `tool_result` with `is_error: true`. Never return an empty result.
- Stream: `message_start` → `content_block_start` → `content_block_delta` (`text_delta`, `input_json_delta`) → `content_block_stop` → `message_delta` (has `stop_reason`) → `message_stop`.
  Run a tool after `content_block_stop`. Commit the turn to history only after `message_stop`. If the stream breaks, discard the partial turn and retry from the last complete turn.
- Structured output is not a success guarantee: still check `stop_reason` for `refusal` and `max_tokens`.
- Temperature 0 is **not** deterministic. Newest models reject `temperature`/`top_p`/`top_k` (400). `budget_tokens` is deprecated; use adaptive thinking + effort. Thinking only for hard multi-step work.
- SDK = thin layer over the same REST API. Python `AsyncAnthropic`; TypeScript client is already Promise-based. Streaming uses server-sent events over HTTP.

## Cost numbers

- Cache **read 0.1×**, write **1.25×** (5-min TTL) or **2×** (1-h TTL). Default TTL 5 min, refreshed on each hit. Up to 4 breakpoints. Order: tools → system → messages. Minimum prefix is model-dependent (course: 1,024 on most). One changed character before the breakpoint = miss. Check `cache_read_input_tokens`.
- Batch ≈50% off · ≤24 h · 100,000 requests or 256 MB.
- Image tokens = ⌈w/28⌉ × ⌈h/28⌉. Test thumbnails hide production cost.
- Orchestrator–worker ≈ **15×** tokens. Use only for independent parts. Coupled work (coding) = one agent.

## Config, Claude Code, MCP (feeds 2.2, 2.3, 3.x, 7.x, 8.x)

- Modes: `plan` (no edits, no shell) · `default` · `acceptEdits` (edits **and** `rm/mv/cp/sed` in cwd auto-approved) · `auto` (classifier; preview) · `dontAsk` (allow-list only; CI) · `bypassPermissions` (everything; disposable VM only).
- Precedence: **deny > ask > allow**. Enterprise managed deny cannot be removed.
- `.claude/settings.json` = team (committed). `.claude/settings.local.json` = personal. CLAUDE.md loads every session: keep it short.
- `.claude/rules/*.md` + `paths:` frontmatter = scoped. A folder is **not** scope. A skill = `.claude/skills/<name>/SKILL.md`; the description is the match criterion.
- Hooks: `PreToolUse` can block (exit `2`, stderr = feedback). `PostToolUse` cannot block (format, test, audit).
- Subagent: clean context, returns a summary, **no** inherited skills (list them), **does** inherit permissions. Explore/Plan skip CLAUDE.md. Agent SDK: set `settingSources` explicitly.
- MCP: stdio = local subprocess. HTTP = remote and shared (SSE is legacy). Scope: local · user · project (`.mcp.json`) · enterprise. Secrets as `${ENV_VAR}`, never inline. Leaked key → **rotate** (git history keeps it). OAuth = per-user identity. API key in env var or secret store = service identity. Redirect URIs are registered per host.
- Plugin: skills + hooks + subagents + MCP in one versioned install. No absolute paths: use `${CLAUDE_PLUGIN_ROOT}` / `$CLAUDE_PROJECT_DIR`. A clean install does not prove it runs.

## Platforms and pinning (feeds 2.3)

- Customer's existing cloud, identity, and compliance decide. Bedrock = inside the AWS boundary. Vertex = inside GCP. **Claude Platform on AWS = inference outside the AWS boundary.** First-party = newest features. Compliance pass/fail ends the debate. Compare **total cost per call**, not token price. Measure latency from the customer's region.
- **Pin the full model ID**, retain the previous version, promote through the eval gate. Version prompts with code. Aliases drift.

## Errors, evals, security

- Retry owner: one. SDK already retries 429/5xx twice with backoff. Timeouts on long requests → stream.
- Eval first. Change one thing at a time. Code grader for structure; judge for open quality; calibrate the judge on human labels. Integration tests catch seam bugs. Traces find where it broke.
- Least privilege. OS sandbox holds when a hook is missing. Secrets: env var or secret manager. Layered defence; one control collapses.

## New in the 7 Dec blueprint

- **Evals (10%)**: golden set + code checks on every commit + a judge calibrated on human labels + a regression run before any model or prompt change. Read per-case results.
- **Failure modes**: hallucination · refusal (`stop_reason: refusal`, HTTP `200`) · under-acting · context loss · format drift · inconsistent output. Ask first: integration layer or model output? Fix the cause.
- **Grounding**: documents first, question last, allow "not found", cite the source. Small stable corpus → full context, cached. Large or changing corpus → retrieve.
- **Claude Code extension**: procedure → Skill · team bundle → plugin · path-scoped rule → Rules file · must-happen action → hook · isolated context → subagent · shortcut → slash command.
- **Keys**: server-side proxy, never a browser or app. One workspace-scoped key per environment. Rotate. Watch use per key.
- **Streaming**: the stop reason is in `message_delta`. `content_block_stop` ends a block, not the message.

## The standard wrong answers

`increase max_tokens` · `raise temperature` · `bigger model` · `one more prompt line` · `retry` · `try/except that swallows` · `alias/latest` · `one up-front approval` · `approval after the action` · `stdio for a shared remote server` · `trust internal users` · `it ran, so it is reusable` · `it installed, so it works`.

**Last 20 minutes:** re-read every "Select TWO/THREE" item. Count the picks. Answer every blank.
