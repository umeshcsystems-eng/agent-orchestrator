"""Decides where the graph goes after `reflect`.

>>> YOUR TASK (STEP-01): implement `route_after_reflect`. <<<
The rules are in docs/tickets/STEP-01-agent-graph.md and are checked by
tests/test_routing.py. Run `pytest -q` until everything is green.
"""
from __future__ import annotations

from typing import Literal

from .state import AgentState

# Safety limits. Pick your own values and justify them in the ADR (docs/adr/0001).
MAX_ITERATIONS = 8   # max times `act` may run in one request
MAX_REPLANS = 2      # max times we may re-plan after a failure

Route = Literal["act", "plan", "finish"]


def route_after_reflect(state: AgentState) -> Route:
    """Return the name of the next node: "act", "plan" or "finish"."""
    # TODO(you): ~10 lines. Read state["reflection"]["verdict"],
    # state["iterations"] and state["replans"], and apply the four rules
    # from the ticket. Check the safety stop first.
    raise NotImplementedError("STEP-01: implement route_after_reflect")
