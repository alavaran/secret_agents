
from langgraph.graph import StateGraph, START, END

from schemas import AgentState

from nodes import (
    input_node,
    planning_node,
    actor_node,
    state_updater_node,
    finalize_node,
)


def route_after_planning(state):
    action = state["next_action"]

    print("\n[ROUTER DEBUG]")
    print("Tool:", action.get("tool_name"))
    print("Done:", action.get("done"))
    print("Steps:", state["steps_taken"])

    if action.get("done", False):
        print("[ROUTER] Going to finalize")
        return "finalize"

    if state["steps_taken"] >= state["max_steps"]:
        print("[ROUTER] Maximum steps reached")
        return "finalize"

    print("[ROUTER] Going to actor")
    return "actor"


builder = StateGraph(AgentState)

builder.add_node("input", input_node)
builder.add_node("planner", planning_node)
builder.add_node("actor", actor_node)
builder.add_node("state_updater", state_updater_node)
builder.add_node("finalize", finalize_node)

builder.add_edge(START, "input")
builder.add_edge("input", "planner")

builder.add_conditional_edges(
    "planner",
    route_after_planning,
    {
        "actor": "actor",
        "finalize": "finalize",
    },
)

builder.add_edge("actor", "state_updater")
builder.add_edge("state_updater", "planner")

builder.add_edge("finalize", END)

agent_graph = builder.compile()
