# Demo Tasks

These scenarios demonstrate the capabilities and limitations of the LangGraph agent.

## 1. Successful file reading and search

**Task:**
```text
Read example.txt, find occurrences of LangGraph, and explain what LangGraph provides.
```

**Expected behavior:**
- Reads `example.txt`.
- Searches for `LangGraph`.
- Stores observations in working memory.
- Produces a grounded final answer.

## 2. Search with no matches

**Task:**
```text
Read example.txt, search for Kubernetes, and explain the result.
```

**Expected behavior:**
- Reads the file successfully.
- Search returns no matches.
- Agent reports the absence of matches without inventing results.

## 3. Missing file

**Task:**
```text
Read missing_file.txt and explain its contents.
```

**Expected behavior:**
- File reading raises an error.
- Actor catches the exception.
- Tool result is recorded with `success=False`.
- Agent does not crash.

## 4. Calculator

**Task:**
```text
Calculate (125 * 4 + 300) / 5 and explain the result.
```

**Expected behavior:**
- Planner selects the calculator tool.
- Calculator executes the expression.
- Agent explains the result.

## 5. Multi-step research

**Task:**
```text
Read example.txt, find mentions of planner, actor, and state updater, and explain how these components work together in an agent.
```

**Expected behavior:**
- Reads the file.
- Searches for the requested terms.
- Uses observations from multiple actions.
- Produces a structured explanation based on retrieved information.

---

## Running demos

Start the application:

```bash
python main.py
```

Enter any task from the scenarios above when prompted.

## Observability

Each execution can be inspected in LangSmith when tracing is enabled.

The traces help inspect:
- Planner decisions
- Tool calls and arguments
- Tool outputs and errors
- Graph execution
- Final execution result