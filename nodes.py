from langchain_openai import ChatOpenAI

from schemas import AgentState
from settings import API_KEY, BASE_URL, MODEL_NAME
from prompts import PLANNER_PROMPT
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.messages import ToolMessage

from langgraph.prebuilt import ToolNode

from prompts import PLANNER_PROMPT, FINALIZER_PROMPT
from tools import tools


from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.prebuilt import ToolNode

from schemas import AgentState
from settings import API_KEY, BASE_URL, MODEL_NAME
from tools import tools
from prompts import PLANNER_PROMPT, FINALIZER_PROMPT

from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.output_parsers import PydanticOutputParser

from schemas import PlannerDecision
from prompts import PLANNER_PROMPT, FINALIZER_PROMPT
from tools import tools_by_name

planner_parser = PydanticOutputParser(
    pydantic_object=PlannerDecision
)

llm = ChatOpenAI(
    api_key=API_KEY,
    base_url=BASE_URL,
    model=MODEL_NAME,
    temperature=0,
)

def finalize_node(state: AgentState) -> dict:
    """Prepare the result of the current workflow."""

    final_answer = (
        f"Goal: {state['goal']}\n\n"
        f"Proposed action: {state['next_action']}"
    )

    return {
        "final_answer": final_answer,
    }


llm_with_tools = llm.bind_tools(tools)

tool_node = ToolNode(
    tools,
    handle_tool_errors=True,
)

def observation_node(state: AgentState) -> dict:
    """Extract tool results from the conversation."""

    observations = []

    for message in state["messages"]:
        if message.type == "tool":
            observation = (
                f"Tool: {message.name}\n"
                f"Result: {message.content}"
            )

            observations.append(observation)

            print(f"\n[OBSERVATION]\n{observation}")

    return {
        "observations": observations,
    }


def finalize_node(state: AgentState) -> dict:
    """Generate the final answer using tool observations."""

    observations = "\n\n".join(
        state["observations"]
    )

    response = llm.invoke(
        FINALIZER_PROMPT.format(
            goal=state["goal"],
            observations=observations or "No tools were used.",
        )
    )

    return {
        "final_answer": response.content,
    }


def route_after_planning(state: AgentState) -> str:
    """Determine whether a tool should be executed."""

    last_message = state["messages"][-1]

    if last_message.tool_calls:
        return "tools"

    return "finalize"

tool_node = ToolNode(tools, handle_tool_errors=True)



def input_node(state):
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
    }



def planning_node(state):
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

Steps taken:
{state['steps_taken']} / {state['max_steps']}
"""


    prompt = f"""
{PLANNER_PROMPT}

{planner_parser.get_format_instructions()}

{context}
"""

    # Получаем решение от LLM
    response = llm.invoke(prompt)

    # Преобразуем ответ в Pydantic-модель
    decision = planner_parser.parse(response.content)

    # Выводим план
    print("\n[PLAN]")
    for index, step in enumerate(decision.plan, start=1):
        print(f"{index}. {step}")

    # Выводим следующее действие
    print("\n[NEXT ACTION]")
    print("Description:", decision.next_action)
    print("Tool:", decision.tool_name)
    print("Arguments:", decision.tool_args)
    print("Done:", decision.done)

    if decision.done:
        print("[PLANNER] Task completed")

    # Сохраняем решение в состоянии графа
    return {
        "plan": decision.plan,
        "next_action": decision.model_dump(),
        "messages": [response],
    }


def finalize_node(state):
    observations = "\n".join(state["observations"])

    prompt = FINALIZER_PROMPT.format(
        goal=state["goal"],
        plan=state["plan"],
        observations=observations,
    )

    response = llm.invoke(prompt)

    return {
        "final_answer": response.content,
    }


def route_after_planning(state):
    last_message = state["messages"][-1]

    if last_message.tool_calls:
        if state["steps_taken"] >= state["max_steps"]:
            return "finalize"

        return "actor"

    return "finalize"



def actor_node(state):
    action = state["next_action"]

    tool_name = action["tool_name"]
    tool_args = action["tool_args"]

    print("\n[ACTOR]")
    print(f"Tool: {tool_name}")
    print(f"Arguments: {tool_args}")

    try:
        tool = tools_by_name[tool_name]
        result = tool.invoke(tool_args)

        observation = str(result)

    except Exception as error:
        observation = f"Tool execution failed: {error}"

    print("\n[OBSERVATION]")
    print(observation)

    return {
        "last_observation": observation,
    }


def state_updater_node(state):
    observation = state["last_observation"]
    action = state["next_action"]

    # 1. Сохраняем observation
    observations = list(state["observations"])
    observations.append(observation)

    # 2. Сохраняем результат выполнения инструмента
    tool_results = list(state["tool_results"])

    tool_results.append({
        "step": state["steps_taken"] + 1,
        "tool_name": action["tool_name"],
        "tool_args": action["tool_args"],
        "result": observation,
        "success": not observation.startswith(
            "Tool execution failed:"
        ),
    })

    # 3. Обновляем краткую рабочую память
    notes = list(state["notes"])

    note = (
        f"Step {state['steps_taken'] + 1}: "
        f"{action['tool_name']} completed. "
        f"Result: {observation[:300]}"
    )

    notes.append(note)

    # Ограничиваем память последними 5 заметками
    notes = notes[-5:]

    # 4. Критерии завершения задачи
    done_criteria = list(state["done_criteria"])

    if not done_criteria:
        done_criteria = [
            "All requested information has been retrieved",
            "Required calculations or searches are completed",
            "Final answer is supported by observations",
        ]

    print("\n[STATE UPDATER]")
    print(f"Completed step: {state['steps_taken'] + 1}")
    print(f"Tool results: {len(tool_results)}")
    print(f"Notes: {len(notes)}")

    return {
        "observations": observations,
        "tool_results": tool_results,
        "notes": notes,
        "done_criteria": done_criteria,
        "steps_taken": state["steps_taken"] + 1,
        "current_step": state["current_step"] + 1,
    }


def print_working_memory(state):
    print("\n========== WORKING MEMORY ==========")

    print("\n[NOTES]")
    for note in state["notes"]:
        print("-", note)

    print("\n[TOOL RESULTS]")
    for result in state["tool_results"]:
        print(
            f"Step {result['step']}: "
            f"{result['tool_name']} "
            f"(success={result['success']})"
        )

    print("\n[DONE CRITERIA]")
    for criterion in state["done_criteria"]:
        print("-", criterion)

    print("====================================")
