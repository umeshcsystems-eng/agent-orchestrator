# ADR 0001 · Use a plan → act → reflect graph

**Status:** Proposed · **Date:** 2026-12-19 · **Author:** (you)

## Context
Project managers need answers that combine several ERP lookups (job, purchase orders, labor). A single LLM call can't fetch data; a free-running tool loop is hard to test, can loop forever and is hard to audit. We need a structure we can test without an LLM today and swap Claude into tomorrow.

## Decision
Model the agent as an explicit LangGraph `StateGraph` with four nodes: `plan` (make a list of tool steps), `act` (run exactly one step), `reflect` (judge the result: continue / replan / done) and `finish` (write the answer or escalate). Routing after `reflect` is a pure function with hard limits.

## Options considered
| Option | Pros | Cons |
|---|---|---|
| Single prompt, no tools | (you) | (you) |
| ReAct loop (LLM picks the next tool each turn) | (you) | (you) |
| **Plan → act → reflect graph** (chosen) | (you) | (you) |

## Limits
- `MAX_ITERATIONS = ?` because (you)
- `MAX_REPLANS = ?` because (you)

## Consequences
- (you) What gets easier? What gets harder? What does "escalated" mean for a PM at Ridgeway, and who picks it up?
