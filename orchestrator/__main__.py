"""Run the agent from the command line.

    python -m orchestrator "Why is J-26041 at risk of shipping late?"
    python -m orchestrator --diagram      # print the graph as Mermaid
"""
from __future__ import annotations

import argparse
import json

from .graph import build_graph
from .state import initial_state


def main() -> None:
    parser = argparse.ArgumentParser(prog="orchestrator")
    parser.add_argument("goal", nargs="?", default="Why is J-26041 at risk of shipping late?")
    parser.add_argument("--diagram", action="store_true", help="print Mermaid diagram and exit")
    args = parser.parse_args()

    graph = build_graph()
    if args.diagram:
        print(graph.get_graph().draw_mermaid())
        return

    print(f"GOAL: {args.goal}\n")
    final = None
    # stream_mode="updates" yields {node_name: partial_update} after every node
    for update in graph.stream(initial_state(args.goal), stream_mode="updates"):
        for node, change in update.items():
            summary = {k: v for k, v in change.items() if k not in ("observations", "plan")}
            if "plan" in change:
                summary["plan"] = [f"{s['id']}. {s['tool']}" for s in change["plan"]]
            if "observations" in change:
                o = change["observations"][-1]
                summary["observation"] = f"{o['tool']} ok={o['ok']}" + (f" ({o['error']})" if o["error"] else "")
            if node == "finish":
                summary.pop("final_answer", None)
                final = change
            print(f"[{node:>7}] {json.dumps(summary, default=str)}")

    print(f"\nSTATUS: {final['status']}\n{final['final_answer']}")


if __name__ == "__main__":
    main()
