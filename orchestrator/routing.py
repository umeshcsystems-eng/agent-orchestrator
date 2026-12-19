"""Decides where the graph goes after `reflect`.

The rules are in docs/tickets/STEP-01-agent-graph.md and are checked by
tests/test_routing.py.
"""
from __future__ import annotations

from typing import Literal

from .state import AgentState

# Safety limits. Justify the values in docs/adr/0001.
MAX_ITERATIONS = 8   # max times `act` may run in one request
MAX_REPLANS = 2      # max times we may re-plan after a failure

Route = Literal["act", "plan", "finish"]


def route_after_reflect(state: AgentState) -> Route:
    """Return the name of the next node: "act", "plan" or "finish"."""
    # Rule 1: safety stop. Checked first so nothing can override it.
    if state.get("iterations", 0) >= MAX_ITERATIONS:
        return "finish"

    verdict = state["reflection"]["verdict"]

    # Rule 2: reflect says the goal is answered.
    if verdict == "done":
        return "finish"

    # Rule 3: something failed. Re-plan if we still have budget, else give up.
    if verdict == "replan":
        if state.get("replans", 0) < MAX_REPLANS:
            return "plan"
        return "finish"

    # Rule 4: "continue", so run the next step of the plan.
    return "act"
