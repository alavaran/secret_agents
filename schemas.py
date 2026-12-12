
from pydantic import BaseModel, Field

from typing import TypedDict, Annotated
from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages

class CalculatorInput(BaseModel):
    expression: str = Field(
        description="Mathematical expression, e.g. (25 + 15) * 2"
    )


class ReadFileInput(BaseModel):
    filename: str = Field(
        description="Name of a text file inside the data directory"
    )


class TextSearchInput(BaseModel):
    query: str = Field(
        description="Text to search for"
    )
    text: str = Field(
        description="Text in which to search"
    )


class PlannerDecision(BaseModel):
    plan: list[str] = Field(
        description="Short numbered execution plan"
    )

    next_action: str = Field(
        description="Short description of the next action"
    )

    tool_name: str = Field(
        description=(
            "Name of the tool to call: calculator, "
            "read_local_file, text_search, or none"
        )
    )

    tool_args: dict = Field(
        default_factory=dict,
        description="Arguments for the selected tool"
    )

    done: bool = Field(
        description="True if the task is completed"
    )



class AgentState(TypedDict):
    # Исходная задача
    goal: str

    # История сообщений
    messages: Annotated[list[AnyMessage], add_messages]

    # План выполнения
    plan: list[str]
    current_step: int

    # Рабочая память
    observations: list[str]
    tool_results: list[dict]
    notes: list[str]
    done_criteria: list[str]

    # Последнее действие
    next_action: dict
    last_observation: str

    # Ограничения выполнения
    steps_taken: int
    max_steps: int

    # Итог
    final_answer: str

        # Guardrails и stopping logic
    finish_reason: str
    tool_success: bool
    tool_errors: list[str]

    # История действий для обнаружения циклов
    action_history: list[dict]
    repeated_action_count: int
    max_repeated_actions: int