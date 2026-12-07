# New skills 1.2, 2.2, 7.1, 8.1, 8.2 — gap-fill cram digest

Source: course screens named in parentheses. A line marked "outside course" comes from a docs page that was read when this digest was written: code.claude.com (agent-sdk hooks, permissions, subagents; hooks reference), platform.claude.com (define tools, handle tool calls), or modelcontextprotocol.io. Verify those lines before you rely on them.

## Must-know rules

- [1.2] ★ A hook's `matcher` selects tool names. A `Bash` matcher never fires for Write or Edit. Match the tools that carry the data you check, such as `"Write|Edit"` for `file_path`. (S05)
- [1.2] ★ On `PreToolUse`, exit code `2` blocks the call, and so does a JSON `permissionDecision` of `deny`. Exit `1` is a non-blocking error. A `PostToolUse` hook cannot block, because the tool already ran. (S05; the rest is outside course: code.claude.com hooks reference)
- [1.2] ★ In the Agent SDK, `allowed_tools` only pre-approves. Unlisted tools stay available, and `bypassPermissions` approves them too. For a read-only agent, pair the list with `dontAsk`. (outside course: code.claude.com agent-sdk permissions)
- [1.2] ★ An `AgentDefinition` needs `description` and `prompt`. If you omit `tools`, the subagent inherits every tool. List `tools` to restrict it. (outside course: code.claude.com agent-sdk subagents)
- [7.1] ★ A tool argument can carry stolen data, such as a URL query string or an email recipient. Enforce an allowlist in code or in a `PreToolUse` hook before the tool runs. (S14)
- [7.1] ★ A rendered Markdown image or link makes the user's browser send a request. Sanitize the reply in application code and allow only your own domains. (S14, applied to the renderer)
- [7.1] ★ Text inside an image is content that someone else wrote. Treat it as data, and gate each consequential tool in code. (S14)
- [8.1] ★ Shape a tool result in the tool's code. Return only the fields the model needs, plus a stable identifier. A prompt that says "ignore the other fields" still pays for every token. (outside course: platform.claude.com define-tools; S13 for context cost)
- [8.1] ★ Return a failure as `is_error: true` with a message that says what went wrong and what format is expected. A bare "failed" gives Claude nothing to change. (S08; instructive message is outside course: platform.claude.com handle-tool-calls)
- [8.2] ★ Tools are model-controlled, resources are application-controlled, and prompts are user-invoked. Reference data that the user picks for context is a resource. (S12; control split is outside course: modelcontextprotocol.io server concepts)
- [8.2] ★ The API MCP connector reaches only HTTP-exposed servers. Host a stdio server over HTTP before a backend can use it. (M2 S07)
- [2.2] ★ CLAUDE.md and skills are filesystem features of Claude Code and the Agent SDK. A raw Messages API call loads none, so your code must send the text in the system prompt. (M2 S16)
- [2.2] ★ The model reads everything in the request. Keep one history per customer session, because a shared list carries one customer's data to the next. (S12)

## Decision rules (scenario → choice)

| Scenario signal | Choose | Do NOT choose | Why |
| --- | --- | --- | --- |
| [1.2] A hook must stop a file edit or a command | `PreToolUse`, a matcher on the tools that carry the path, and exit `2` or a `deny` decision | `PostToolUse`; exit `1`; a `Bash` matcher for file tools | Only an earlier event with a blocking result stops the call (S05) |
| [7.1] Injected text can steer a tool argument or a rendered link | An allowlist enforced in code before the tool runs or in the renderer | A prompt rule; a blocklist; removing the tool | Code holds when the model is steered, and the function survives (S14) |
| [8.1] A tool result is bigger than the next step needs | Trim in the tool's code and return a stable ID; use an instructive `is_error` message | "Ignore other fields" in the prompt; a larger window; a bare "failed" | The model sees only what the tool returns (S13, S08) |
| [8.2] Read-only data that the user selects for context | A resource (templated if it takes a parameter) | A tool the model calls; a prompt | The client fetches it by address (S12) |
| [2.2] Conventions or session state must reach a Messages API service | Send the text in the system prompt and build each request from one session | A CLAUDE.md in the repo; one shared `messages` list | The API loads no files, and it reads whatever you send (M2 S16, S12) |

## Traps and distractor patterns

- [1.2] ★ "`allowed_tools` makes the agent read-only." It only pre-approves. Use `dontAsk`, or remove tools with `disallowed_tools`. (outside course: code.claude.com agent-sdk permissions)
- [1.2] ★ A hook that prints a warning, or that ends with `exit 1`, or that sits on `PostToolUse`. None of them blocks the call. (S05, S07)
- [7.1] ★ A blocklist of the attacker's domain, or a prompt line about "no data in URLs". The attacker picks a new domain; only an allowlist in code holds. (S14)
- [8.2] A `print()` call in a stdio server. Standard output carries the protocol, so a stray line breaks the connection; log to stderr. (outside course: modelcontextprotocol.io build-server)
- [2.2] ★ "The repo has CLAUDE.md, so every surface follows it." Only Claude Code and the Agent SDK load it. (M2 S16)

## Names, numbers, exact strings to memorize

- [1.2] SDK hook registration: `hooks={"PreToolUse": [HookMatcher(matcher="Write|Edit", hooks=[callback])]}`. A callback returns `permissionDecision` of `allow`, `deny`, `ask`, or `defer`, plus `permissionDecisionReason`. (outside course: code.claude.com agent-sdk hooks)
- [8.2] MCP methods: `tools/list` and `tools/call`; `resources/list`, `resources/templates/list`, and `resources/read`; `prompts/list` and `prompts/get`. (outside course: modelcontextprotocol.io server concepts)
- [8.1] Tool definition fields: `name` (pattern `^[a-zA-Z0-9_-]{1,128}$`), `description`, `input_schema`; optional `input_examples`, `strict`, `defer_loading`, `cache_control`. (outside course: platform.claude.com define-tools)
