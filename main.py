
from graph import agent_graph


def main():
    goal = input("Enter your task: ").strip()

    if not goal:
        print("Task cannot be empty.")
        return

    print("\n--- Agent execution started ---\n")

    final_state = None

    for state in agent_graph.stream(
        {"goal": goal},
        stream_mode="values",
    ):
        final_state = state

        print("\n========== STATE SNAPSHOT ==========")
        print("Steps taken:", state.get("steps_taken"))
        print("Current step:", state.get("current_step"))

        print("\nPlan:")
        for step in state.get("plan", []):
            print("-", step)

        print("\nWorking memory:")
        for note in state.get("notes", []):
            print("-", note)

        print("\nTool results:", len(state.get("tool_results", [])))
        print("Observations:", len(state.get("observations", [])))
        print("====================================")

    print("\nFINAL ANSWER:")
    print(final_state["final_answer"])

    print("\n--- Tool observations ---")
    for observation in final_state.get("observations", []):
        print(observation)

    print("\n--- Execution completed ---")


if __name__ == "__main__":
    main()
