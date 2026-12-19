# STEP-01 · Define the agent graph (plan → act → reflect)

**Sprint:** Day 1 of 4 · **Estimate:** 3–4 h · **Owner:** Umesh · **Reviewer:** Claude (AI pair)

## User story
As a **project manager at Ridgeway Automation**, I want to ask *"Why is J-26041 at risk of shipping late?"* and get an answer built from ERP facts (job, purchase orders, labor), so I can act before the ship date slips.

## Scope
Only the **shape** of the agent: its state, its four nodes and the routing between them. Nodes are deterministic stubs reading a JSON fixture. No LLM, no database, no Redis yet. Getting the skeleton right first means every later step plugs into a graph that is already tested.

```
START → plan → act → reflect ──continue──→ act
                         ├──replan────→ plan
                         └──done──────→ finish → END
```

## Routing rules (`route_after_reflect`)
1. **Safety stop first:** if `iterations >= MAX_ITERATIONS` → `finish`, whatever the verdict.
2. Verdict `done` → `finish`.
3. Verdict `replan` → `plan` if `replans < MAX_REPLANS`, otherwise `finish`.
4. Verdict `continue` → `act`.

`finish` marks the run `escalated` (hand to a human) whenever it is reached without a `done` verdict.

## Your tasks
- [x] **T1 · Setup.** Create the venv, install, run `pytest -q`. Expect **10 failures**: that's the work.
- [x] **T2 · Routing.** Implement `route_after_reflect` in `orchestrator/routing.py` (~10 lines) until `tests/test_routing.py` is green.
- [x] **T3 · Your own test.** Write `test_repeated_failures_escalate` in `tests/test_graph.py` (hints in its docstring). Remove the `skip` line.
- [x] **T4 · Decisions.** Fill in the `(you)` parts of `docs/adr/0001-plan-act-reflect.md`.
- [x] **T5 · Ship it.** Branch `feature/step-01-agent-graph`, commit, push, open a PR. Send the PR link or `git diff main` to your reviewer.

## Acceptance criteria
- `pytest -q` → **12 passed**, 0 skipped.
- `python -m orchestrator` prints the plan/act/reflect trace and names **PO-77012** and **Controls engineering +92 h**.
- `python -m orchestrator "Status of J-99999?"` re-plans once and lists the open jobs.
- An endless-failure run stops with status `escalated` (your T3 test proves it).

## Out of scope (later tickets)
Claude-powered plan/reflect and typed tool registry (STEP-02) · Redis memory (STEP-03) · human approval for risky actions (STEP-04) · step logs and replay (STEP-05) · FastAPI + Celery service (Day 4).
