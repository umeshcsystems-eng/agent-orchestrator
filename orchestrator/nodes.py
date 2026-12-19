"""The four nodes of the graph: plan -> act -> reflect -> (act | plan | finish).

STEP-01 keeps these deterministic (no LLM) so we can prove the graph's shape
and routing with fast, repeatable tests. STEP-02 swaps `plan` and `reflect`
to Claude while keeping the same inputs and outputs.
"""
from __future__ import annotations

import re

from .fake_tools import TOOLS, ToolError
from .state import AgentState, Observation, Reflection, Step

JOB_ID_PATTERN = re.compile(r"\bJ-\d{5}\b")


# --------------------------------------------------------------------------- plan
def plan(state: AgentState) -> dict:
    """Turn the goal into an ordered list of tool steps (or re-plan after a failure)."""
    is_replan = bool(state.get("plan"))
    match = JOB_ID_PATTERN.search(state["goal"])
    job_id = match.group(0) if match else None

    # Remember failures across re-plans, so we never retry a job id we know is bad.
    job_lookup_failed = any(o["tool"] == "get_job" and not o["ok"]
                            for o in state.get("observations", []))

    if job_id and not job_lookup_failed:
        steps: list[Step] = [
            {"id": 1, "tool": "get_job", "args": {"job_id": job_id},
             "purpose": "Ship date, stage and % complete"},
            {"id": 2, "tool": "get_open_pos", "args": {"job_id": job_id},
             "purpose": "Find late purchased parts"},
            {"id": 3, "tool": "get_labor_vs_budget", "args": {"job_id": job_id},
             "purpose": "Find departments over budget"},
        ]
    else:
        # No usable job id: fall back to showing what jobs exist.
        steps = [{"id": 1, "tool": "list_open_jobs", "args": {},
                  "purpose": "Job id missing or unknown; list open jobs"}]
        job_id = None

    return {
        "plan": steps,
        "cursor": 0,
        "job_id": job_id,
        "replans": state.get("replans", 0) + (1 if is_replan else 0),
        "reflection": None,
    }


# --------------------------------------------------------------------------- act
def act(state: AgentState) -> dict:
    """Run exactly one step of the plan and record what happened."""
    step = state["plan"][state["cursor"]]
    tool = TOOLS[step["tool"]]
    try:
        data = tool(**step["args"])
        obs: Observation = {"step_id": step["id"], "tool": step["tool"],
                            "ok": True, "data": data, "error": None}
    except ToolError as exc:
        obs = {"step_id": step["id"], "tool": step["tool"],
               "ok": False, "data": None, "error": str(exc)}

    return {
        "observations": [obs],          # appended, thanks to the reducer
        "cursor": state["cursor"] + 1,
        "iterations": state.get("iterations", 0) + 1,
    }


# --------------------------------------------------------------------------- reflect
def reflect(state: AgentState) -> dict:
    """Judge the last result: keep going, re-plan, or stop."""
    last = state["observations"][-1]
    if not last["ok"]:
        verdict: Reflection = {"verdict": "replan",
                               "reason": f"{last['tool']} failed: {last['error']}"}
    elif state["cursor"] < len(state["plan"]):
        verdict = {"verdict": "continue",
                   "reason": f"{len(state['plan']) - state['cursor']} step(s) left"}
    else:
        verdict = {"verdict": "done", "reason": "all planned steps succeeded"}
    return {"reflection": verdict}


# --------------------------------------------------------------------------- finish
def finish(state: AgentState) -> dict:
    """Write the answer. Status is 'escalated' if we stopped before 'done'."""
    reflection = state.get("reflection") or {}
    done = reflection.get("verdict") == "done"
    by_tool = {o["tool"]: o["data"] for o in state["observations"] if o["ok"]}

    lines: list[str] = []
    if "get_job" in by_tool:
        job = by_tool["get_job"]
        projected = round(job["actual_hours"] / job["percent_complete"])
        overrun = projected / job["budget_hours"] - 1
        lines.append(f"{job['job_id']} ({job['title']}, {job['customer']}) ships "
                     f"{job['ship_date']}, FAT {job['fat_date']}, "
                     f"{job['percent_complete']:.0%} complete.")
        lines.append(f"Labor: {job['actual_hours']:,} of {job['budget_hours']:,} h used; "
                     f"projected {projected:,} h ({overrun:+.0%} vs budget).")
    for po in by_tool.get("get_open_pos", []):
        if po["days_late"] > 0:
            lines.append(f"Late part: {po['po_id']} {po['item']} from {po['supplier']}, "
                         f"now due {po['revised_date']} ({po['days_late']} days late).")
    for row in by_tool.get("get_labor_vs_budget", []):
        if row["variance_hours"] > 0:
            lines.append(f"Over budget: {row['department']} "
                         f"+{row['variance_hours']} h.")
    if "list_open_jobs" in by_tool:
        ids = ", ".join(j["job_id"] for j in by_tool["list_open_jobs"])
        lines.append(f"Could not find that job. Open jobs: {ids}.")
    if not done:
        lines.append(f"ESCALATED to a human: {reflection.get('reason', 'stopped early')}.")

    return {"status": "done" if done else "escalated",
            "final_answer": "\n".join(lines)}
