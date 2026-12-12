
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import PydanticOutputParser

from schemas import AgentState, PlannerDecision
from settings import API_KEY, BASE_URL, MODEL_NAME
from prompts import PLANNER_PROMPT, FINALIZER_PROMPT
from tools import tools_by_name


# ---------- LLM ----------

llm = ChatOpenAI(
    api_key=API_KEY,
    base_url=BASE_URL,
    model=MODEL_NAME,
    temperature=0,
)

planner_parser = PydanticOutputParser(
    pydantic_object=PlannerDecision
)


# ---------- INPUT NODE ----------

def input_node(state: AgentState) -> dict:
    """Initialize the agent state."""

    goal = state["goal"].strip()

    if not goal:
        raise ValueError("Goal cannot be empty")

    return {
        "goal": goal,
        "messages": [],
        "plan": [],
        "current_step": 0,
        "observations": [],
        "tool_results": [],
        "notes": [],
        "done_criteria": [],
        "next_action": {},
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


# ---------- PLANNER NODE ----------

def planning_node(state: AgentState) -> dict:
    """Analyze the goal and choose the next action."""

    print("\n[PLANNER] Thinking...")

    context = f"""
User goal:
{state['goal']}

Current plan:
{state['plan']}

Current step:
{state['current_step']}

Working memory notes:
{state['notes']}

Previous tool results:
{state['tool_results']}

Observations:
{state['observations']}

Done criteria:
{state['done_criteria']}

Tool errors:
{state['tool_errors']}

Steps taken:
{state['steps_taken']} / {state['max_steps']}
"""

    prompt = f"""
{PLANNER_PROMPT}

{planner_parser.get_format_instructions()}

{context}
"""

    response = llm.invoke(prompt)
    decision = planner_parser.parse(response.content)

    print("\n[PLAN]")
    for index, step in enumerate(decision.plan, start=1):
        print(f"{index}. {step}")

    print("\n[NEXT ACTION]")
    print("Description:", decision.next_action)
    print("Tool:", decision.tool_name)
    print("Arguments:", decision.tool_args)
    print("Done:", decision.done)

    if decision.done:
        print("[PLANNER] Task completed")

    return {
        "plan": decision.plan,
        "next_action": decision.model_dump(),
        "messages": [response],
    }


# ---------- ACTOR NODE ----------

def actor_node(state: AgentState) -> dict:
    """Execute the tool selected by the planner."""

    action = state["next_action"]

    tool_name = action.get("tool_name")
    tool_args = action.get("tool_args", {})

    print("\n[ACTOR]")
    print("Tool:", tool_name)
    print("Arguments:", tool_args)

    try:
        if tool_name not in tools_by_name:
            raise ValueError(f"Unknown tool: {tool_name}")

        if not isinstance(tool_args, dict):
            raise ValueError("Tool arguments must be a dictionary")

        tool = tools_by_name[tool_name]
        result = tool.invoke(tool_args)

        observation = str(result)

        print("\n[OBSERVATION]")
        print(observation)

        return {
            "last_observation": observation,
            "tool_success": True,
        }

    except Exception as error:
        error_message = (
            f"Tool execution failed: "
            f"{type(error).__name__}: {error}"
        )

        print("\n[TOOL ERROR]")
        print(error_message)

        return {
            "last_observation": error_message,
            "tool_success": False,
            "tool_errors": (
                state.get("tool_errors", []) + [error_message]
            ),
        }


# ---------- STATE UPDATER NODE ----------

def state_updater_node(state: AgentState) -> dict:
    """Save observations and update working memory."""

    observation = state["last_observation"]
    action = state["next_action"]

    tool_name = action.get("tool_name", "unknown")
    tool_args = action.get("tool_args", {})
    success = state.get("tool_success", False)

    next_step = state["steps_taken"] + 1

    # Save observation
    observations = list(state["observations"])
    observations.append(observation)

    # Save tool result
    tool_results = list(state["tool_results"])
    tool_results.append({
        "step": next_step,
        "tool_name": tool_name,
        "tool_args": tool_args,
        "result": observation,
        "success": success,
    })

    # Track action history
    action_history = list(state.get("action_history", []))

    current_action = {
        "tool_name": tool_name,
        "tool_args": tool_args,
        "success": success,
    }

    repeated_count = 0

    if action_history:
        previous_action = action_history[-1]

        if (
            previous_action["tool_name"] == tool_name
            and previous_action["tool_args"] == tool_args
        ):
            repeated_count = (
                state.get("repeated_action_count", 0) + 1
            )

    action_history.append(current_action)
    action_history = action_history[-10:]

    # Update working memory
    notes = list(state["notes"])
    notes.append(
        f"Step {next_step}: {tool_name}. "
        f"Success: {success}. "
        f"Result: {observation[:200]}"
    )
    notes = notes[-5:]

    # Initialize done criteria
    done_criteria = list(state["done_criteria"])

    if not done_criteria:
        done_criteria = [
            "All requested information has been retrieved",
            "Required calculations or searches are completed",
            "Final answer is supported by observations",
        ]

    # Determine stopping reason
    finish_reason = ""

    if repeated_count >= state["max_repeated_actions"]:
        finish_reason = "repeated_action_limit"

    elif next_step >= state["max_steps"]:
        finish_reason = "max_steps_reached"

    print("\n[STATE UPDATER]")
    print("Completed step:", next_step)
    print("Tool success:", success)
    print("Repeated actions:", repeated_count)
    print("Finish reason:", finish_reason or "not finished")

    return {
        "observations": observations,
        "tool_results": tool_results,
        "notes": notes,
        "done_criteria": done_criteria,
        "action_history": action_history,
        "repeated_action_count": repeated_count,
        "steps_taken": next_step,
        "current_step": state["current_step"] + 1,
        "finish_reason": finish_reason,
    }


# ---------- FINALIZE NODE ----------

def finalize_node(state: AgentState) -> dict:
    """Generate the final answer and record the finish reason."""

    finish_reason = state.get("finish_reason")

    if not finish_reason:
        finish_reason = (
            "planner_completed"
            if state["next_action"].get("done")
            else "execution_finished"
        )

    observations = "\n\n".join(state["observations"])

    prompt = FINALIZER_PROMPT.format(
        goal=state["goal"],
        plan=state["plan"],
        observations=observations or "No tools were used.",
    )

    response = llm.invoke(prompt)

    print("\n[EXECUTION FINISHED]")
    print("Reason:", finish_reason)

    return {
        "final_answer": response.content,
        "finish_reason": finish_reason,
    }
