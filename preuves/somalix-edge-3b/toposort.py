from __future__ import annotations

import heapq


def topo_sort(deps: dict[str, list[str]]) -> list[str]:
    """Computes a deterministic topological sort of tasks given their dependencies.

    Args:
        deps: A dictionary mapping each task to the list of tasks it depends on.

    Returns:
        A list of task names ordered such that every task appears after all its
        dependencies. When multiple tasks are ready concurrently, the alphabetically
        smallest task is selected first.

    Raises:
        ValueError: If a cyclic dependency is detected among the tasks.
    """
    # 1. Build the universe of all nodes (keys and values)
    all_nodes: set[str] = set()
    for task, prerequisites in deps.items():
        all_nodes.add(task)
        for prereq in prerequisites:
            all_nodes.add(prereq)

    # 2. Build adjacency list (graph) and in-degree count
    # graph: prereq -> list of tasks that depend on it (outgoing edges)
    graph: dict[str, list[str]] = {node: [] for node in all_nodes}
    in_degree: dict[str, int] = {node: 0 for node in all_nodes}

    # Track processed edges to avoid duplicate in-degree increments if duplicates exist in lists
    seen_edges: set[tuple[str, str]] = set()

    for task, prerequisites in deps.items():
        for prereq in prerequisites:
            edge = (prereq, task)
            if edge not in seen_edges:
                seen_edges.add(edge)
                graph[prereq].append(task)
                in_degree[task] += 1

    # 3. Initialize min-heap with all nodes having in-degree of 0 for deterministic alphabetical tie-breaking
    ready_heap: list[str] = [node for node, deg in in_degree.items() if deg == 0]
    heapq.heapify(ready_heap)

    sorted_order: list[str] = []

    # 4. Kahn's Algorithm with a priority queue (min-heap)
    while ready_heap:
        current = heapq.heappop(ready_heap)
        sorted_order.append(current)

        for dependent in graph[current]:
            in_degree[dependent] -= 1
            if in_degree[dependent] == 0:
                heapq.heappush(ready_heap, dependent)

    # 5. Cycle detection: if not all nodes were processed, a cycle exists
    if len(sorted_order) != len(all_nodes):
        raise ValueError("Cyclic dependency detected in tasks graph.")

    return sorted_order


# ---- hidden tests ----

assert topo_sort({"b": ["a"], "c": ["b"]}) == ["a", "b", "c"]
assert topo_sort({"d": ["b", "c"], "b": ["a"], "c": ["a"]}) == ["a", "b", "c", "d"]
assert topo_sort({"z": [], "y": [], "x": []}) == ["x", "y", "z"]
assert topo_sort({}) == []
assert topo_sort({"app": ["lib", "utils"], "lib": ["utils"], "tests": ["app"]}) == ["utils", "lib", "app", "tests"]
for cyc in [{"a": ["b"], "b": ["a"]}, {"a": ["a"]}, {"a": ["b"], "b": ["c"], "c": ["a"]}]:
    try:
        topo_sort(cyc)
    except ValueError:
        pass
    else:
        raise AssertionError("cycle not detected")
