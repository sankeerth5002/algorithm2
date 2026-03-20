from functools import lru_cache
from math import prod

# -----------------------------
# Task Allocation for Collaborative Robots
# Strategy used: Dynamic Programming with memoization (bitmask-like staged assignment)
# -----------------------------

robots = [
    {
        "name": "R1",
        "capacity": 2,
        "capabilities": {"Pick", "Weld", "Inspect"},
    },
    {
        "name": "R2",
        "capacity": 2,
        "capabilities": {"Pick", "Assemble", "Paint"},
    },
    {
        "name": "R3",
        "capacity": 1,
        "capabilities": {"Inspect", "Paint", "Assemble"},
    },
]

tasks = [
    {"name": "T1", "type": "Pick", "cost": {"R1": 6, "R2": 4, "R3": None}},
    {"name": "T2", "type": "Weld", "cost": {"R1": 5, "R2": None, "R3": None}},
    {"name": "T3", "type": "Inspect", "cost": {"R1": 4, "R2": None, "R3": 3}},
    {"name": "T4", "type": "Assemble", "cost": {"R1": None, "R2": 7, "R3": 5}},
    {"name": "T5", "type": "Paint", "cost": {"R1": None, "R2": 6, "R3": 4}},
]

OUTPUT_FILE = "robot_task_allocation_output.txt"
INF = 10**9
robot_names = [r["name"] for r in robots]
capacities = tuple(r["capacity"] for r in robots)
considered_steps = []


def format_table(headers, rows):
    widths = [len(str(h)) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(str(cell)))

    def fmt(row):
        return " | ".join(str(cell).ljust(widths[i]) for i, cell in enumerate(row))

    line = "-+-".join("-" * w for w in widths)
    out = [fmt(headers), line]
    for row in rows:
        out.append(fmt(row))
    return "\n".join(out)


@lru_cache(maxsize=None)
def dp(task_index, remaining_caps):
    if task_index == len(tasks):
        return 0, []

    task = tasks[task_index]
    best_cost = INF
    best_alloc = None

    for i, robot in enumerate(robots):
        robot_name = robot["name"]
        cost = task["cost"].get(robot_name)
        feasible = (
            remaining_caps[i] > 0
            and task["type"] in robot["capabilities"]
            and cost is not None
        )

        considered_steps.append(
            {
                "task": task["name"],
                "task_type": task["type"],
                "robot": robot_name,
                "remaining_before": remaining_caps,
                "feasible": feasible,
                "cost": cost if cost is not None else "INF",
            }
        )

        if not feasible:
            continue

        new_caps = list(remaining_caps)
        new_caps[i] -= 1
        future_cost, future_alloc = dp(task_index + 1, tuple(new_caps))

        if future_cost != INF:
            total = cost + future_cost
            if total < best_cost:
                best_cost = total
                best_alloc = [(task["name"], robot_name, cost)] + future_alloc

    if best_alloc is None:
        return INF, []
    return best_cost, best_alloc


def solve():
    min_cost, allocation = dp(0, capacities)
    return min_cost, allocation


def build_output(min_cost, allocation):
    sections = []
    sections.append("TASK ALLOCATION FOR COLLABORATIVE ROBOTS")
    sections.append("Algorithm Design Strategy Used: Dynamic Programming with Memoization")
    sections.append("")

    robot_rows = []
    for r in robots:
        robot_rows.append([r["name"], r["capacity"], ", ".join(sorted(r["capabilities"]))])
    sections.append("1. List of Robots with Capabilities / Capacities")
    sections.append(format_table(["Robot", "Capacity", "Capabilities"], robot_rows))
    sections.append("")

    task_rows = []
    for t in tasks:
        task_rows.append([t["name"], t["type"]])
    sections.append("2. List of Tasks")
    sections.append(format_table(["Task", "Required Skill"], task_rows))
    sections.append("")

    matrix_rows = []
    for t in tasks:
        row = [t["name"]]
        for rn in robot_names:
            v = t["cost"].get(rn)
            row.append(v if v is not None else "INF")
        matrix_rows.append(row)
    sections.append("3. Cost / Time Matrix")
    sections.append(format_table(["Task"] + robot_names, matrix_rows))
    sections.append("")

    sections.append("4. Possible Allocations Considered")
    considered_rows = []
    for idx, step in enumerate(considered_steps, start=1):
        considered_rows.append([
            idx,
            step["task"],
            step["task_type"],
            step["robot"],
            step["cost"],
            step["remaining_before"],
            "Yes" if step["feasible"] else "No",
        ])
    sections.append(
        format_table(
            ["Step", "Task", "Type", "Robot", "Cost", "Remaining Capacity Before", "Feasible"],
            considered_rows,
        )
    )
    sections.append("")

    if min_cost >= INF:
        sections.append("5. Final Optimal Task Allocation")
        sections.append("No feasible allocation exists for the given robots, tasks, and capacities.")
        sections.append("")
    else:
        final_rows = []
        for task_name, robot_name, cost in allocation:
            final_rows.append([task_name, robot_name, cost])
        sections.append("5. Final Optimal Task Allocation")
        sections.append(format_table(["Task", "Assigned Robot", "Cost / Time"], final_rows))
        sections.append("")
        sections.append(f"6. Total Minimum Execution Time / Cost = {min_cost}")
        sections.append("")

    n = len(tasks)
    state_count = (n + 1) * prod(c + 1 for c in capacities)
    complexity = (
        f"7. Time Complexity\n"
        f"For R robots and capacities c1, c2, ..., cR with T tasks:\n"
        f"Time Complexity = O(T * R * Π(ci + 1))\n"
        f"Space Complexity = O(T * Π(ci + 1))\n"
        f"For this data set: T = {n}, R = {len(robots)}, capacities = {capacities},\n"
        f"Approximate DP state count = (T + 1) * Π(ci + 1) = {state_count}."
    )
    sections.append(complexity)

    return "\n".join(sections)


def main():
    min_cost, allocation = solve()
    output = build_output(min_cost, allocation)
    print(output)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(output)
    print(f"\nOutput saved to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
