# Agents

A hands-on project focused on building stateful AI agents with **LangChain** and **LangGraph**.

The project explores how to design agents that can break down goals into actionable plans, interact with external tools, maintain working memory, and iteratively improve their execution based on observations.

## Features

- **LLM-powered planning** — converts user goals into structured execution plans.
- **Tool calling** — executes tools through LangChain-compatible interfaces.
- **Graph-based orchestration** — coordinates agent behavior using LangGraph.
- **State management** — maintains shared state across graph nodes.
- **Working memory** — stores observations, tool results, notes, and completion criteria.
- **Iterative execution** — follows a plan, observes tool results, and decides what to do next.
- **Execution tracing** — displays state snapshots throughout graph execution.

## Architecture

The agent follows a graph-based execution cycle:

```text
User Goal
    |
    v
Input Node
    |
    v
Planner
    |
    v
Router
    |
    +------> Finalize ------> Final Answer
    |
    v
Actor / Tool Execution
    |
    v
State Updater
    |
    +------> Planner (next iteration)
```

### Main Components

| Component | Responsibility |
|---|---|
| `schemas.py` | Agent state and structured data schemas |
| `prompts.py` | LLM instructions and planning prompts |
| `tools.py` | Tool implementations and registry |
| `nodes.py` | Planner, actor, state updater, and finalization nodes |
| `graph.py` | LangGraph workflow and routing |
| `settings.py` | Model and environment configuration |
| `main.py` | Interactive application entry point |

## Tools

The agent currently supports:

- `calculator` — performs arithmetic operations.
- `read_local_file` — reads files from the local data directory.
- `text_search` — searches for text occurrences in provided content.

## Working Memory

The agent maintains several state fields:

- `plan` — current execution plan.
- `observations` — results returned by tools.
- `tool_results` — structured execution history.
- `notes` — compact working-memory summaries.
- `done_criteria` — conditions used to evaluate task completion.
- `steps_taken` — execution progress.

The Planner receives this information before choosing its next action.

## Tech Stack

- Python
- LangChain
- LangGraph
- Pydantic
- OpenAI-compatible LLM API

## Getting Started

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
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root and configure the API credentials and model settings expected by `settings.py`.

**Never commit API keys or other secrets.**

### 5. Run the agent

```bash
python main.py
```

Enter a task when prompted.

## Project Roadmap

This repository is developed incrementally as a practical multi-day engineering exercise.

- [x] Day 1 — Basic LangGraph agent
- [x] Day 2 — Tool integration with LangChain
- [x] Day 3 — Planning and graph orchestration
- [x] Day 4 — State management and working memory
- [ ] Day 5 — Further agent capabilities
- [ ] Day 6 — Further agent capabilities
- [ ] Day 7 — Final mini-product and observability

## Example

Example task:

```text
Read example.txt, find occurrences of LangGraph,
and explain what LangGraph provides.
```

The agent reads the file, searches its contents, stores observations in working memory, and generates a final answer based on the retrieved information.

## Author

**[alavaran](https://github.com/alavaran)**