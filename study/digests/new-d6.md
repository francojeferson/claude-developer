# Grounding, citation, and API key handling (new skills 6.4 and 7.3) — cram digest

Source: Anthropic docs on platform.claude.com, read on 7 Dec 2026. The course barely covers these skills. Page names are in parentheses.

## Must-know rules

- [6.4] ★ Send each source as its own `document` block with `citations: {"enabled": true}`. The API returns citations with guaranteed valid pointers to the provided documents. Quotes that the model types in free text carry no such guarantee. (Citations docs)
- [6.4] `cited_text` does not count toward output tokens, so citations cost less than quoting in the answer. Enabling citations adds slightly to input tokens. (Citations docs)
- [6.4] ★ Citations and structured outputs are incompatible. Citations on a `document` or `search_result` block plus `output_config.format` return 400. (Citations docs)
- [6.4] For a source per field, ask for one `field: value` line per field with citations, and parse the lines in code. Check each field for a value and a citation, because the API does not guarantee either. (Citations docs)
- [6.4] A request cannot mix documents that have citations enabled with documents that do not. Search results follow the same all-or-nothing rule. (Citations docs, Search results docs)
- [6.4] Plain text and PDF documents are chunked into sentences. A custom content document is not chunked: each text block is one citable chunk. `title` and `context` are never cited. (Citations docs)
- [6.4] ★ A `search_result` block (`source`, `title`, `content` text blocks, `citations`) lets Claude cite your own retrieved passages. It goes in a tool result or a user message, never an assistant message. (Search results docs)
- [6.4] ★ Give Claude an exit: permission to say "I don't know", or an exact "not found" reply. For long documents (over 20k tokens), ask for word-for-word quotes first, then answer only from them. (Reduce hallucinations docs)
- [6.4] Verify after drafting: find a supporting quote for each claim, and remove any claim with none. Restrict the model to the provided documents. These steps reduce hallucination but do not eliminate it. (Reduce hallucinations docs)
- [6.4] ★ Put long documents at the top and the question last (up to 30% better quality in tests). Wrap each document in `<document>` with `<source>` and `<document_content>`. (Prompting best practices docs)
- [6.4] ★ Choose full context or retrieval by corpus size, cost, and freshness. A small, stable corpus that you query often goes whole into the prompt as a cached prefix. A huge or fast-changing corpus needs retrieval at query time. Put `cache_control` on the top-level `document` block: response citation blocks cannot be cached, but source documents can. (Prompt caching docs, Citations docs, M2 S13)
- [6.4] When a search returns nothing, return a plain text block such as "No results found." instead of raising an error. (Search results docs)
- [7.3] ★ Call the Claude API from your own back end, never from browser code. Anyone who uses a page can read a credential in its code. Keep keys out of source control, client-side code, and prompts. (Authentication docs, Developer API keys docs)
- [7.3] ★ An Admin API key (`sk-ant-admin01-`) manages the organization and cannot call Claude. It reaches members, invites, workspaces, Developer API keys, and usage reports. A Developer API key calls Claude. (Admin API keys docs)
- [7.3] ★ Scope each key to one workspace. Give development, staging, and production their own workspaces, keys, and rate and spend limits. Use a service account key for an unattended workload. (Workspaces docs, Developer API keys docs)
- [7.3] Attribute usage per key: the Usage and Cost API filters by `api_key_ids[]`. It needs an Admin credential, so only the monitoring job holds it. A key scoped to one workspace cannot call it. That API is legacy; the Usage and Cost Analytics API is the newer one. (Usage and Cost API docs)

## Decision rules (scenario → choice)

| Scenario signal | Choose | Do NOT choose | Why |
| --- | --- | --- | --- |
| [6.4] Answers must be traceable to supplied documents | `document` blocks with `citations.enabled` | A prompt that asks the model to type quotes and section numbers | API-parsed pointers are valid by construction. (Citations docs) |
| [6.4] Small, stable corpus, many questions a minute | Whole corpus in context as a cached prefix | A chunking and embedding pipeline | Cache reads cost a fraction, and there is no index to sync. (Prompt caching docs) |
| [6.4] Huge corpus, or pages edited hourly | A search tool at query time that returns `search_result` blocks | Full corpus in every prompt, or a nightly index | It does not fit, and an edit breaks the cache or the index. (M2 S13, Search results docs) |
| [6.4] Per-field sources and a JSON shape | `field: value` lines with citations, parsed in code | Citations together with `output_config.format` | That pair returns 400. (Citations docs) |
| [7.3] A browser, or an app that users can inspect, needs Claude | A back end that holds the key and calls the API | Obfuscating, fetching, or capping a key in the client | The client can read whatever it holds. (Authentication docs) |

## Traps and distractor patterns

- [6.4] ★ "Add a rule: never invent a quote." A bigger model or a second self-review pass is the same mistake. Only API citations give verifiable pointers. (Citations docs)
- [6.4] ★ Citations plus a JSON schema, then a retry or a higher `max_tokens`. A 400 here is a design conflict, and a JSON-only prompt suppresses citations. (Citations docs)
- [6.4] "Always use RAG" or "always use long context". Decide by corpus size, cost, and freshness. A weekly summary or a nightly index is stale. (M2 S13, Prompt caching docs)
- [7.3] ★ Hide, delay, or cap a key that the browser still holds: obfuscation, a key fetched at page load, `localStorage`, or a spend cap. Remove the key from the client. (Authentication docs)
- [7.3] The Admin API key as "the key with the most access", or an organization-scoped key where one workspace is enough. Use the narrowest key that works. (Admin API keys docs, Developer API keys docs)

## Names, numbers, exact strings

- [6.4] `citations: {"enabled": true}`. Citation types: `char_location` (plain text), `page_location` (PDF, 1-indexed pages), `content_block_location` (custom content), `search_result_location`. Field: `cited_text`. Streaming: `citations_delta`. (Citations docs, Search results docs)
- [6.4] `search_result` fields: `type`, `source`, `title`, `content`, `citations`. Document tags: `<document>`, `<source>`, `<document_content>`. Exact replies: "No relevant quotes found." and "No results found." (Search results docs, Reduce hallucinations docs)
- [7.3] Admin key prefix `sk-ant-admin01-`. Header `anthropic-workspace-id`. Workspace ID prefix `wrkspc_`. Key status: `active`, `inactive`, `archived`. SDK variable: `ANTHROPIC_API_KEY`. (Admin API keys docs, Developer API keys docs, Workspaces docs)

## Hedged or model-dependent claims

- [6.4] The "knowledge base under 200,000 tokens (about 500 pages) can go whole in the prompt" figure comes from a 2024 Anthropic post. Compare corpus tokens with the current model window and price. (anthropic.com/news/contextual-retrieval)
- [7.3] For an iOS or macOS app, the Authentication docs also list App Attest, which needs no key inside the app. A back end that holds the key remains the general answer. (Authentication docs)
