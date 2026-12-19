"""Wires the nodes into a LangGraph StateGraph.

    START -> plan -> act -> reflect --continue--> act
                                     --replan---> plan
                                     --done-----> finish -> END
"""
from __future__ import annotations

from langgraph.graph import END, START, StateGraph

from .nodes import act, finish, plan, reflect
from .routing import route_after_reflect
from .state import AgentState


def build_graph():
    builder = StateGraph(AgentState)

    builder.add_node("plan", plan)
    builder.add_node("act", act)
    builder.add_node("reflect", reflect)
    builder.add_node("finish", finish)

    builder.add_edge(START, "plan")
    builder.add_edge("plan", "act")
    builder.add_edge("act", "reflect")
    builder.add_conditional_edges(
        "reflect",
        route_after_reflect,
        {"act": "act", "plan": "plan", "finish": "finish"},
    )
    builder.add_edge("finish", END)

    return builder.compile()
