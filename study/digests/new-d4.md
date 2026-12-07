# Domain 4 (Eval, Testing, Debugging) — new cram lines for skills 4.1 and 4.2

## Must-know rules

- [4.1] ★ A golden set is a fixed, versioned set of inputs with human-checked expected outputs or behaviors. The course says "eval"; the exam guide says "golden set". (S02, S03; term from Exam Guide v1.1)
- [4.1] ★ Scores compare only on the same cases. If you change a case, bump the set version and re-score the baseline. Claude may draft cases, but a human checks each expected output. (S02, S03)
- [4.1] ★ A regression test re-runs the same fixed cases after every change. It compares per case with a pinned baseline, and a case that passed and now fails blocks the merge. (S02, S11)
- [4.1] ★ Pick the metric that matches the stated goal. On a rare class, gate on precision and recall for that class, not on overall accuracy. (standard practice; docs: develop-tests lists the metrics and says to mirror real traffic)
- [4.1] Build the set to mirror real traffic, then add edge cases: irrelevant input, very long input, harmful input, and ambiguous cases. A consistency goal needs paraphrase groups and a similarity score inside each group. (docs: develop-tests)
- [4.1] ★ A behavioral check grades what the run did, not only what it said. Assert on the trace: the required tool call ran, with the right arguments, before the answer. (S05)
- [4.2] ★ Read the trace to the first step with a wrong value. If the assembled prompt holds the right context and the answer is wrong, the fault is in model output. (S05, S06)
- [4.2] ★ If the prompt or tool result is empty, malformed, or incomplete, the fault is in the integration layer, even when the final symptom looks like a model fault. (S05, S06)
- [4.2] Hallucination looks like a confident, specific claim with no source in the prompt. Check for 0 chunks, malformed context, and swallowed tool errors before you blame the model. (S06, S08)
- [4.2] Under-acting looks like a "done" reply with no `tool_use` block. Check the request's tools list first, because too few tools force an invented path. (M2 S16)
- [4.2] Context loss looks like repeated calls, a forgotten constraint, or wrong tool picks after many turns. The API does not silently drop old turns, so check what the app sends. (M2 S07, S13, S14)
- [4.2] Format drift looks like the right content in a changing shape. Check that the request still carries the system prompt that holds the output contract. (M2 S02)
- [4.2] Inconsistent output looks like one input giving different decisions with correct context. The prompt has no rule for that variant, so add a rule, an example, and an eval case. (M2 S02)
- [4.2] ★ A refusal arrives as HTTP 200 with `stop_reason: "refusal"` and often shows up as a parse error later. Check `stop_reason` before you parse. (M2 S02, S08)
- [4.2] ★ A recovery fixes the cause only when it acts at the layer where the failure starts. A regex, a retry, a bigger model, a lower temperature, and more prompt text treat the symptom. (S02, S06; M2 S02)

## Decision rules (scenario → choice)

| Scenario signal | Choose | Do NOT choose | Why |
| --- | --- | --- | --- |
| [4.2] The assembled prompt holds the right clause, and the answer contradicts it | Verbatim supporting quote per claim; retract any claim without one | Retriever fix, handoff test, bigger `max_tokens` | The trace shows that integration worked. (S06; docs: Reduce hallucinations) |
| [4.2] 0 chunks or malformed context, then a confident answer | Fix retrieval or the handoff; code returns "no source found" on empty context | "Never guess" prompt line, bigger model, lower temperature | The model fills an empty context from memory. (S06, S08) |
| [4.2] "Done" reply with no `tool_use` block, and the tool is absent from the request | Register the tool on that route; test that "done" needs a tool call | "Always use tools" prompt line, temperature change | The request never offered the tool. (M2 S16) |
| [4.1] One class is 3% of cases, and a stub that never predicts it scores 97% | Precision and recall for that class on a real-traffic set | Higher accuracy bar, more routine cases | Accuracy hides the rare class. (standard practice; docs: develop-tests lists the metrics) |
| [4.2] `JSONDecodeError`, and step 3 shows HTTP 200 with `stop_reason` refusal | Check `stop_reason` before parsing; log and route refusals | Regex extraction, raise `max_tokens`, prompt line | There is no JSON to parse. (M2 S02, S08) |

## Traps

- [4.2] ★ Fixing the symptom: a regex that pulls the label from prose, a retry on a parse error, a bigger model, or a lower temperature. Each leaves the cause in place. (S02, S06; M2 S02)
- [4.1] ★ "Accuracy is 97%, ship it." A stub that always predicts the majority class passes the same gate. (standard practice; docs: develop-tests lists the metrics)
- [4.2] ★ Blaming the model first. Open the prompt that the model actually received in the trace before you change any prompt text. (S05, S06)
- [4.1] Claude writes the expected outputs and a judge grades against them. The set then has no human-checked reference, and the grader grades itself. (S03)
- [4.2] "Temperature 0 guarantees the same output." It makes output more repeatable but not identical, and the newest models reject non-default sampling settings. Confirm at build time. (M1 S02)

## Names, numbers, exact strings

- [4.1] Case and result fields: `input`, `expected_behavior`; per-case result keys `output`, `test_case`, `score`. (S02, S04)
- [4.2] Trace line: `step N name ok|FAIL ms -> result`. Read these stop reasons first: `refusal`, `max_tokens`, `tool_use`, `end_turn`. (S05; M2 S02, S28)
- [4.2] Hallucination techniques in the docs: allow "I don't know", extract word-for-word quotes (for documents over 20k tokens), and verify with citations and retract unsupported claims. They reduce hallucination but do not eliminate it. (docs: Reduce hallucinations)
