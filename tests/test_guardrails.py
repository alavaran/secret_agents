
import pytest

import nodes
from graph import route_after_planning


class FakeTool:
    """A tool mock for deterministic tests."""

    def __init__(self, result=None, error=None):
        self.result = result
        self.error = error

    def invoke(self, args):
        if self.error:
            raise self.error
        return self.result


def make_state():
    """Create a minimal valid agent state."""

    return {
        "goal": "Test guardrails",
        "messages": [],
        "plan": ["Execute a tool"],
        "current_step": 0,
        "observations": [],
        "tool_results": [],
        "notes": [],
        "done_criteria": [],
        "next_action": {
            "tool_name": "test_tool",
            "tool_args": {"value": "test"},
            "done": False,
        },
        "last_observation": "",
        "steps_taken": 0,
        "max_steps": 5,
        "final_answer": "",
        "finish_reason": "",
        "tool_success": True,
        "tool_errors": [],
        "action_history": [],
        "repeated_action_count": 0,
        "max_repeated_actions": 2,
    }


# 1. Successful tool execution

def test_actor_success(monkeypatch):
    state = make_state()

    monkeypatch.setitem(
        nodes.tools_by_name,
        "test_tool",
        FakeTool(result="Success"),
    )

    result = nodes.actor_node(state)

    assert result["tool_success"] is True
    assert result["last_observation"] == "Success"


# 2. Tool execution error

def test_actor_handles_tool_error(monkeypatch):
    state = make_state()

    monkeypatch.setitem(
        nodes.tools_by_name,
        "test_tool",
        FakeTool(error=RuntimeError("Test error")),
    )

    result = nodes.actor_node(state)

    assert result["tool_success"] is False
    assert "Test error" in result["last_observation"]
    assert len(result["tool_errors"]) == 1


# 3. Invalid tool arguments

def test_actor_handles_bad_arguments(monkeypatch):
    state = make_state()

    monkeypatch.setitem(
        nodes.tools_by_name,
        "test_tool",
        FakeTool(error=ValueError("Invalid arguments")),
    )

    result = nodes.actor_node(state)

    assert result["tool_success"] is False
    assert "Invalid arguments" in result["last_observation"]


# 4. Unknown tool

def test_actor_handles_unknown_tool():
    state = make_state()
    state["next_action"]["tool_name"] = "unknown_tool"

    result = nodes.actor_node(state)

    assert result["tool_success"] is False
    assert "Unknown tool" in result["last_observation"]


# 5. Repeated action detection

def test_state_updater_detects_repeated_action():
    state = make_state()

    state["action_history"] = [
        {
            "tool_name": "test_tool",
            "tool_args": {"value": "test"},
            "success": True,
        }
    ]

    state["repeated_action_count"] = 1
    state["last_observation"] = "Same result"
    state["tool_success"] = True

    result = nodes.state_updater_node(state)

    assert result["repeated_action_count"] == 2
    assert result["finish_reason"] == "repeated_action_limit"


# 6. Step limit

def test_state_updater_stops_at_max_steps():
    state = make_state()

    state["steps_taken"] = 4
    state["max_steps"] = 5
    state["last_observation"] = "Success"

    result = nodes.state_updater_node(state)

    assert result["steps_taken"] == 5
    assert result["finish_reason"] == "max_steps_reached"


# 7. Router sends completed task to finalize

def test_router_finishes_when_planner_is_done():
    state = make_state()
    state["next_action"]["done"] = True

    assert route_after_planning(state) == "finalize"


# 8. Router stops after guardrail activation

def test_router_finishes_after_repeated_actions():
    state = make_state()
    state["repeated_action_count"] = 2

    assert route_after_planning(state) == "finalize"


def test_router_finishes_after_step_limit():
    state = make_state()
    state["steps_taken"] = 5

    assert route_after_planning(state) == "finalize"
