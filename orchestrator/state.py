"""The shared state that flows through the agent graph.

Every node receives the current state and returns a *partial* update (a dict
with only the keys it changed). LangGraph merges that update into the state.
Most keys are simply overwritten; `observations` uses a reducer (operator.add)
so each update is appended instead of replacing the list.
"""
from __future__ import annotations

import operator
from typing import Annotated, Any, Literal, TypedDict


class Step(TypedDict):
    """One step of a plan: which tool to call, with what, and why."""
    id: int
    tool: str
    args: dict[str, Any]
    purpose: str


class Observation(TypedDict):
    """What happened when a step ran."""
    step_id: int
    tool: str
    ok: bool
    data: Any
    error: str | None


class Reflection(TypedDict):
    """The reflect node's judgement after each act."""
    verdict: Literal["continue", "replan", "done"]
    reason: str


class AgentState(TypedDict, total=False):
    # Input
    goal: str
    job_id: str | None

    # Plan + progress
    plan: list[Step]
    cursor: int                      # index of the next step to run
    observations: Annotated[list[Observation], operator.add]  # append-only
    reflection: Reflection | None

    # Safety counters
    iterations: int                  # how many times `act` has run
    replans: int                     # how many times `plan` re-planned

    # Output
    status: Literal["running", "done", "escalated"]
    final_answer: str | None


def initial_state(goal: str) -> AgentState:
    return {
        "goal": goal,
        "job_id": None,
        "plan": [],
        "cursor": 0,
        "observations": [],
        "reflection": None,
        "iterations": 0,
        "replans": 0,
        "status": "running",
        "final_answer": None,
    }
