# ADR 0001 · Use a plan → act → reflect graph

**Status:** Accepted · **Date:** 2026-12-19 · **Author:** Umesh Chandra

## Context
Project managers need answers that combine several ERP lookups (job, purchase orders, labor). A single LLM call can't fetch data; a free-running tool loop is hard to test, can loop forever and is hard to audit. We need a structure we can test without an LLM today and swap Claude into tomorrow.

## Decision
Model the agent as an explicit LangGraph `StateGraph` with four nodes:

- **plan:** Generate an ordered list of tool steps required to answer the question. On a re-plan, use what has already failed (e.g. a job id that does not exist) so the same mistake is not repeated.
- **act:** Execute exactly one tool step and record its result (`ok`, `data`, `error`) in the graph state.
- **reflect:** Evaluate the latest result and return a verdict: `continue`, `replan` or `done`.
- **finish:** Compile the final answer from the accumulated results, or mark the run `escalated` with the reason it stopped.

The decision to stop is not left to the model. After every `reflect`, a pure routing function (`route_after_reflect`) applies hard limits first, then follows the verdict. Any run that reaches `finish` without a `done` verdict is escalated to a human. Tool execution is deterministic and kept separate from LLM reasoning wherever possible.

The graph state tracks:
- The original question (`goal`) and the job it refers to (`job_id`)
- The current plan and the next step to run (`plan`, `cursor`)
- Every tool result, including failures and their error messages (`observations`, append-only)
- The latest verdict (`reflection`)
- Safety counters (`iterations`, `replans`)
- The outcome (`status`: done or escalated; `final_answer`)

## Options considered
| Option | Pros | Cons |
|---|---|---|
| Single prompt, no tools | Simple to implement; low complexity | Cannot retrieve live ERP data; answers may be fabricated |
| ReAct loop (LLM picks the next tool each turn) | Flexible; adapts to intermediate results | Harder to test and audit; unpredictable execution; risk of unbounded loops |
| **Plan → act → reflect graph** (chosen) | Explicit control flow; testable nodes; bounded execution; auditable state; model-independent orchestration | More initial implementation effort; requires explicit state management and routing logic |

## Limits
- **`MAX_ITERATIONS = 8`**: each `act` counts as one iteration. The longest plan today is 3 tool calls; 8 allows a full plan, a re-plan and another full plan with headroom, while capping a runaway run at a known cost in time and tokens.
- **`MAX_REPLANS = 2`**: the first re-plan uses new information (e.g. "job not found" → list open jobs); the second covers a one-off failure. If a third attempt is needed, the cause is usually systemic (ERP down, bad request), and more retries only add cost and hide the problem, so a human should take over. Proven by `test_repeated_failures_escalate`.
- The safety stop is checked before the verdict, so no verdict can override it.
- When a limit is reached, the agent stops and escalates instead of continuing.
- The agent must never fabricate ERP data to complete an answer.
- *Planned (STEP-02):* per-tool timeouts, structured tool errors, and a test that every number in the answer appears in a tool result.

## Consequences
**What gets easier**
- Each node and every route can be tested without an LLM, using the fixture: 12 tests run in under a second.
- Execution is predictable and bounded, so failures are easy to reproduce and debug.
- Project managers get answers built from actual ERP results, not assumptions.
- Every tool call and result is kept in state; *planned (STEP-05):* a persistent step log with replay.

**What gets harder**
- Every new capability means editing the graph, the routing and their tests.
- A fixed plan can't take shortcuts the way a ReAct loop can; it may run a step that turns out to be unnecessary.
- State must be designed up front, and changes to it touch several nodes.

**Who handles an escalation**
- An escalated run goes to the job's project manager (e.g. D. Okafor for J-26041), with the reason it stopped in the answer. If the cause is a system failure (ERP timeout), the ERP owner is looped in.
- Today the status appears in the run output; *planned (STEP-04 / Day 4):* human-review checkpoint and notification through the API.