# Agents

A tool-using AI agent built with **Python, LangChain, LangGraph, and LangSmith**.

The project demonstrates how to build a stateful agent that can break down a user goal into steps, select and execute tools, maintain working memory, handle execution errors, and decide when to stop.

## Features

- **LLM-based planning** — converts a user goal into an actionable plan.
- **Tool execution** — selects and invokes tools based on the current task.
- **Graph-based orchestration** — coordinates planning, execution, and state updates through LangGraph.
- **Working memory** — stores observations, tool results, notes, and completion criteria.
- **Execution guardrails** — limits the number of steps and detects repeated actions.
- **Error handling** — catches tool execution errors without crashing the graph.
- **Observability** — integrates with LangSmith for execution tracing.
- **Automated tests** — validates tool behavior and error handling with pytest.

## Architecture

The agent follows a cyclic execution workflow:

```mermaid
flowchart TD
    A([User Goal]) --> B[Input Node]
    B --> C[Planning Node]
    C --> D{Continue or Finish?}
    D -->|Execute action| E[Actor Node]
    E --> F[State Updater]
    F --> C
    D -->|Finish| G[Finalize Node]
    G --> H([Final Answer])
```

### Main components

| Component | Responsibility |
|---|---|
| Input Node | Initializes the agent state and execution limits |
| Planning Node | Analyzes the goal and selects the next action |
| Actor Node | Validates and executes the selected tool |
| State Updater | Stores observations, results, notes, and execution history |
| Finalize Node | Generates the final response and records the finish reason |

The planner can execute multiple actions in sequence. After each action, the state is updated and passed back to the planner.

## Available Tools

The agent currently supports three tools:

| Tool | Description |
|---|---|
| `calculator` | Evaluates mathematical expressions |
| `read_local_file` | Reads files from the project's `data/` directory |
| `text_search` | Searches for text occurrences in provided content |

Tool inputs are validated using Pydantic schemas and exposed through LangChain-compatible tools.

File access is restricted to the project's data directory.

## Agent State

The graph passes a shared state between nodes.

The state includes:

| Field | Purpose |
|---|---|
| `goal` | Original user request |
| `messages` | Conversation and model messages |
| `plan` | Current execution plan |
| `current_step` | Current position in the plan |
| `observations` | Results returned by executed tools |
| `tool_results` | Structured tool execution history |
| `notes` | Compact working memory |
| `done_criteria` | Conditions for task completion |
| `next_action` | Action selected by the planner |
| `steps_taken` | Number of executed steps |
| `max_steps` | Maximum allowed execution steps |
| `finish_reason` | Reason for stopping |
| `tool_errors` | Recorded tool execution errors |
| `action_history` | Recent action history |

Working memory allows the planner to use previous observations instead of treating every planning cycle as a new task.

## Guardrails and Error Handling

The agent includes several execution safeguards:

- Maximum execution step limit.
- Detection of consecutive repeated actions.
- Validation of tool names and arguments.
- Exception handling around tool execution.
- Recording of failed tool calls.
- Explicit execution finish reasons.

Possible finish reasons include:

- `repeated_action_limit`
- `max_steps_reached`
- Normal completion initiated by the planner.

Tool errors are stored in the state and made available to subsequent planning iterations.

## Technology Stack

- Python
- LangChain
- LangGraph
- LangSmith
- Pydantic
- python-dotenv
- pytest
- OpenAI-compatible LLM API

The LLM provider and model are configured through environment variables.

## Project Structure

```text
secret_agents/
│
├── data/
│   └── example.txt
│
├── tests/
│   ├── test_tools.py
│   └── test_guardrails.py
│
├── graph.py
├── main.py
├── nodes.py
├── prompts.py
├── schemas.py
├── settings.py
├── tools.py
│
├── .env
├── .gitignore
├── pytest.ini
├── requirements.txt
├── DEMO_TASKS.md
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/alavaran/secret_agents.git
cd secret_agents
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

Configure the LLM provider credentials and model settings using the variable names expected by `settings.py`.

Enable LangSmith tracing:

```env
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_api_key
LANGSMITH_PROJECT=secret-agents
```

Never commit `.env` or API keys to version control.

## Running the Agent

Start the CLI:

```bash
python main.py
```

Enter a task when prompted:

```text
Enter your task:
Read example.txt, find occurrences of LangGraph, and explain what LangGraph provides.
```

The application runs the graph and displays execution snapshots, tool observations, and the final answer.

## Running Tests

Run the test suite:

```bash
python -m pytest -v
```

The tests cover tool functionality, input validation, file access restrictions, error scenarios, and execution guardrails.

## Demo Scenarios

The `DEMO_TASKS.md` file contains five example tasks demonstrating different agent capabilities:

1. Successful file reading and text search.
2. Search with no matching results.
3. Handling a missing file.
4. Mathematical calculation.
5. Multi-step research using multiple tools.

Run the application with `python main.py` and submit any of these tasks.

## LangSmith Observability

LangSmith tracing is used to inspect agent execution.

With tracing enabled, you can investigate:

- Graph execution and node transitions.
- Planner decisions.
- Selected tools and their arguments.
- Tool outputs and execution errors.
- State updates between iterations.
- Final execution results.

This makes it possible to reconstruct the agent's behavior and identify failure points.

### Successful Execution

![Successful agent execution](screenshots/successful-execution.png)

### Error Handling

![Agent error handling](screenshots/error-handling.png)

## Limitations

This project is a practical demonstration of agent orchestration, not a production-ready autonomous system.

Current limitations include:

- The agent has a limited set of local tools.
- File access is restricted to the project's data directory.
- Working memory is bounded and based on stored observations and notes.
- Repeated-action detection focuses on consecutive identical actions.
- Planning quality depends on the selected LLM.
- There is no persistent memory between separate application runs.
- The agent does not execute arbitrary shell commands or access external services through tools.

## Project Goals

The main goal is to demonstrate the core engineering principles behind tool-using AI agents:

- Separating planning from execution.
- Managing shared state across graph nodes.
- Building controlled tool interfaces.
- Handling errors and execution limits.
- Making agent behavior observable and debuggable.

