# Software engineering foundations for Claude developers — refresher

Scope: skills 2.4 (7.4%), 5.2 (6.1%), 2.1 (3.4%), and 2.2 (2.8%). The tag gives the skill ID. ★ marks points that are very likely to be tested.

## REST and HTTP (verbs, idempotency, status-code classes, headers such as retry-after, timeouts)

- [2.1] (Claude context) The Claude API is an HTTP REST API. You `POST` a JSON body to `/v1/messages` and read a JSON response.
- [2.4] ★ (Claude context) The official SDKs are thin layers over that REST API. They handle auth, request building, retries, typed errors, and parsing.
- [2.4] (Claude context) The SDK and raw REST reach the same API and the same model. The SDK does not raise your rate limits.
- [2.4] ★ An idempotent method has the same effect if you send it once or many times. `GET`, `PUT`, and `DELETE` are idempotent; `POST` is not.
- [2.4] ★ To retry a `POST` with side effects safely, send an idempotency key. The server detects the repeat and returns the first result.
- [2.4] ★ (Claude context) Make side-effecting tools idempotent, for example refunds. Executors and agent loops retry, so one action can arrive twice.
- [2.4] Status-code classes: `2xx` success, `3xx` redirection, `4xx` client error (fix the request), `5xx` server error (often transient).
- [7.3] `401` means a missing or invalid credential. `403` means a valid credential without permission for the action.
- [2.4] ★ (Claude context) Retry `429` `rate_limit_error`, `500` `api_error`, and `529` `overloaded_error`. Do not retry `400`, `401`, `402`, `403`, `404`, or `413`.
- [2.4] (Claude context) A spend-cap `429` has no `retry-after` header, and retries fail until access resumes. Alert a person instead.
- [2.4] ★ The `retry-after` header gives the wait in seconds or as an HTTP date. Honor it before your own backoff value.
- [2.4] Set a timeout on every network call. Without one, a stuck call can block a worker for an unlimited time.
- [2.4] (Claude context) The Python SDK default timeout is 10 minutes. It refuses a non-streaming call that it expects to take longer, so stream long generations.

## JSON (schemas, validation, defensive parsing)

- [6.3] JSON Schema states the expected shape: `type`, `properties`, `required`, `enum`, and `additionalProperties: false`.
- [6.3] (Claude context) A tool's `input_schema` is a JSON Schema. Claude uses it to build the tool arguments.
- Validate data at each trust boundary: inbound requests, tool inputs, and model output.
- [6.3] ★ (Claude context) Treat model output as untrusted input. Parse it with a JSON parser, validate it against the schema, and never `eval` it.
- ★ (Claude context) Structured outputs (`output_config.format`) and strict tool use (`strict: true`) constrain Claude's output to your schema.
- [6.3] ★ (Claude context) Check `stop_reason` before you parse. On `max_tokens` the JSON can be incomplete; on `refusal` it may not match the schema.
- (Claude context) A schema does not enforce every business rule, for example numeric ranges. Check those rules in code.
- [6.3] ★ Fail loudly on a parse error. A `try/except` that returns an empty object hides the fault and corrupts downstream data.
- (Claude context) Do not assume that `content[0]` is text. A response is a list of typed blocks, such as `thinking`, `text`, and `tool_use`.

## Asynchronous programming (concurrency vs parallelism, async/await, bounded concurrency, backoff with jitter, timeouts, cancellation)

- [2.1] ★ Concurrency: many tasks are in progress and take turns while they wait. Parallelism: tasks run at the same instant on several cores.
- [2.1] API calls are I/O-bound, so `async`/`await` concurrency fits them. CPU-bound work needs processes or worker threads.
- [2.1] Do not block the event loop. A synchronous HTTP call or `time.sleep()` inside `async` code stops every other task.
- [2.1] ★ (Claude context) Python has `AsyncAnthropic` for non-blocking calls. The TypeScript client is Promise-based and has no separate async class.
- [2.4] ★ Bound concurrency with a semaphore, a worker pool, or a queue. Set the limit from your rate limits (RPM, ITPM, OTPM).
- [2.4] ★ (Claude context) An unbounded `asyncio.gather()` over thousands of prompts sends one burst, and the burst causes `429` errors.
- [2.4] ★ Retry transient faults with capped exponential backoff plus random jitter. Jitter stops clients from retrying together in a retry storm.
- [2.4] ★ (Claude context) The SDKs already retry `429` and `5xx` with backoff (default `max_retries=2`). Do not add a second retry loop.
- [2.4] Stacked retry layers multiply calls: 5 outer attempts × 3 SDK attempts = 15 calls per user request.
- [2.4] Give each operation an overall deadline. After the deadline, stop retrying and return a clear error.
- [2.3] Cancel work that nobody needs, for example a stream after the user leaves. This releases connections and workers.
- [2.1] ★ (Claude context) The async client makes concurrent real-time calls. The Message Batches API suits offline bulk work: up to 24 hours, lower per-token cost.

## Streaming transports: SSE vs WebSockets vs polling (the Claude API streams with server-sent events over HTTP)

- [2.1] ★ (Claude context) The Messages API streams with server-sent events (SSE) on the HTTP response. Set `stream: true`, or use the SDK stream helper.
- [2.1] ★ SSE is one-way, from server to client, on a normal HTTP response with the `text/event-stream` content type.
- [2.4] (Claude context) Events: `message_start`; then `content_block_start`, `content_block_delta`, `content_block_stop` per block; then `message_delta` (with `stop_reason`) and `message_stop`.
- [2.1] (Claude context) A stream can fail after the `200` status. The fault then comes as an `error` event, so handle errors inside the stream loop.
- [2.1] Streaming cuts perceived latency because the first tokens show at once. The full answer does not finish sooner.
- ★ WebSockets (RFC 6455) keep one full-duplex channel open after an HTTP upgrade. Use them when both sides send data continuously, such as live audio.
- WebSockets need more infrastructure: upgrade-aware load balancers, heartbeats, and reconnect logic.
- [2.1] Polling asks the server for news at intervals. It is simple but slow, and it suits long jobs such as a batch status check.
- ★ (Claude context) Common design: the backend streams from Claude and relays tokens to the browser by SSE or WebSocket. The API key stays on the server.
- [2.1] A proxy that buffers responses breaks SSE. Configure the proxy to pass the stream through.

## Version control and release hygiene (branches, pull requests, tags, semantic versioning, pinning, secrets never committed, prompts and model IDs under version control)

- [2.3] ★ Merge through a pull request that needs a review and passing CI checks. Branch protection enforces both rules.
- [2.3] Keep branches short-lived and commits small. Do not mix a refactor and a behavior change in one commit.
- [2.3] Tag each release, for example `v2.3.0`. A tag is an exact point for a redeploy or a rollback.
- ★ Semantic versioning is `MAJOR.MINOR.PATCH`: breaking change, compatible feature, compatible bug fix.
- [2.1] Pin dependencies with a lock file, such as `uv.lock` or `package-lock.json`. Upgrade the SDK on purpose, with tests.
- [2.3] ★ (Claude context) Pin the full model ID in one version-controlled config value, not in literals across many files.
- [2.3] ★ (Claude context) Treat prompts as code. Keep them in the repository, give them versions, and review each change in a pull request.
- (Claude context) A prompt or model change is a behavior change. It needs the same review and eval gate as code.
- [7.3] ★ Never commit secrets. Load the API key from an environment variable or a secret manager, and add `.env` to `.gitignore`.
- ★ If a key reaches a shared repository, revoke and replace it at once. A history rewrite alone does not remove the risk.
- [7.3] Add secret scanning to pre-commit hooks or CI to block keys before they land.

## SDLC integration (CI running tests and evals, environments, canary or staged rollout, feature flags, rollback, observability)

- [2.3] ★ CI runs on every pull request: lint, unit tests, integration tests, and the eval suite. A failed gate blocks the merge.
- (Claude context) Unit tests mock the Claude client, so they are fast, free, and deterministic.
- ★ (Claude context) Evals run the real model on a fixed dataset and score the outputs. Gate on score thresholds, not on exact text.
- (Claude context) Model output is non-deterministic, so a few samples prove little. Use enough cases to show a real change.
- [7.3] Use separate dev, staging, and production environments with separate API keys. Promote the same build through each one.
- ★ Canary or staged rollout: send a small share of traffic to the new version, compare metrics, then increase the share.
- [2.3] Blue-green deployment keeps two production environments and moves all traffic in one step.
- [2.3] ★ Feature flags separate deploy from release. A flag turns a new prompt or model on for some users, and off at once.
- [2.3] ★ Plan rollback before release. Keep the prior model ID, prompt version, and build ready to redeploy.
- [2.3] (Claude context) For each call, log the model ID, prompt version, token usage, latency, `stop_reason`, error type, and `request-id`.
- [7.3] Redact secrets and personal data before you write logs.

## Code review for Claude-calling code (what a reviewer checks)

- [7.3] ★ No API key is in code, tests, or logs.
- [2.1] ★ The code catches the SDK's typed exceptions, most specific first. It does not match strings in error messages.
- [2.4] ★ Retryable errors (`429`, `5xx`, network) and other `4xx` errors take separate paths. No handler swallows an error.
- [2.4] There is one retry layer, with backoff, a cap, and a timeout.
- [2.1] Concurrency is bounded. There is no unlimited fan-out of API calls.
- [2.3] The model ID and the prompt come from versioned config.
- [6.3] ★ The code checks `stop_reason` and validates parsed output before use. It never runs `eval` on model text.
- Untrusted text (user input, web pages, tool results) stays separate from instructions.
- [2.4] Side-effecting tools are idempotent and use least privilege. Destructive actions need human approval.
- [2.3] ★ A pull request that changes a prompt or a model includes eval results against the baseline.
- Tests mock the client and cover each error path.

## Refactoring (small and large scale; behavior-preserving; tests first; strangler pattern)

- ★ Refactoring changes internal structure and keeps observable behavior the same. A behavior change is not a refactor.
- ★ Put tests in place first. For legacy code, write characterization tests that record what the code does today.
- ★ (Claude context) For a prompt, the eval suite is the characterization test. Record a baseline score before you edit.
- [2.3] Work in small steps and keep the tests green. Commit each step, so you can revert it alone.
- Small-scale refactors: rename, extract a function, remove duplication, replace magic values with named constants.
- ★ (Claude context) Split one giant prompt into focused prompts or a chain of steps. Compare each step's eval score with the baseline.
- [2.3] (Claude context) Put all SDK calls behind one client module. Then the model ID, retries, and logging change in one place.
- ★ Large-scale: use the strangler fig pattern. Put a facade in front of the old system and move one capability at a time.
- [2.3] Branch by abstraction: add an interface, build the new code behind it, then switch the callers.
- ★ Avoid a big-bang rewrite. It puts all the risk in one cutover and often loses behavior that nobody wrote down.
- (Claude context) Shadow mode runs the new path on real traffic but returns the old result. Compare both outputs offline.

## Requirements (business goal → functional and non-functional/infrastructure requirement → architecture → acceptance test or eval)

- ★ The chain: business goal, then functional and infrastructure requirements, then architecture, then acceptance tests and evals.
- A business problem, such as "help support agents answer faster", is not yet a requirement. Derive the requirements from it.
- ★ A functional requirement is a checkable statement of behavior, for example "classify each ticket into one of four queues".
- ★ A vague goal, such as "fast and accurate", cannot be designed against or verified. Rewrite it with a measure.
- ★ Infrastructure (non-functional) requirements are constraints that the deployment must meet. The business problem rarely states them.
- ★ Derive infrastructure requirements from four questions: latency, scale, residency, and identity.
- Latency: how fast, measured where the user is? Scale: how many requests, and at what peak?
- Residency: where is the data processed, under which regulation? Identity: who acts, with which credentials, and what is audited?
- Capture infrastructure requirements at the start, before someone chooses a platform for other reasons.
- ★ A prompt template, a model, or a platform is a design choice, not a requirement. It must follow from the requirements.
- A short requirements record lists behaviors, constraints, and the regulation behind each constraint. It lets you defend the platform choice.
- (Claude context) Each functional requirement becomes an eval case and a review criterion.
- ★ (Claude context) A human-approval step, such as "a person approves each summary before it is stored", is a functional requirement.

## Systems life cycle (plan, design, build, test, deploy, operate, maintain, retire; what changes for Claude apps: model deprecation, prompt drift, eval regression)

- Generic phases: plan, design, build, test, deploy, operate, maintain, and retire.
- ★ (Claude context) The course uses: requirements, design, build, test, deploy, operate, iterate. Iterate feeds production findings back into requirements.
- Frameworks: waterfall (sequential phases), agile (short iterations), DevOps (continuous delivery and operations), ITIL (IT service management).
- ★ A gate is a decision to move from one phase to the next. A regulated project must not skip a gate.
- Example gates: no build until the platform meets the residency rule; no full production until the eval passes against the pinned baseline.
- ★ Placement: a residency rule is requirements, a platform choice is design, and writing the eval suite and rubric is test.
- ★ Placement: pinning the full model ID and keeping the prior version is deploy. Gating promotion on the eval is also deploy.
- ★ Placement: instrumenting cost, latency, and errors in production, and enforcing guardrails, is operate.
- Maintain covers bug fixes, SDK and dependency upgrades, API version changes, and model migrations.
- ★ (Claude context) Anthropic deprecates a model first and retires it later. A retired model ID returns `404` `not_found_error`.
- ★ (Claude context) Track deprecation notices. Run your evals on the successor model, and migrate before the retirement date.
- (Claude context) A new model or API version can reject old parameters with a `400` error. Test each upgrade in staging first.
- ★ (Claude context) Prompt drift: untracked prompt edits or a model change move behavior away from the tested baseline. Version control and evals catch it.
- (Claude context) Eval regression: a change drops scores below the baseline. The deploy gate blocks it; scheduled eval runs catch slow drift.
- Retire: move users off, revoke API keys, archive prompts and evals, and delete data under the retention policy.
