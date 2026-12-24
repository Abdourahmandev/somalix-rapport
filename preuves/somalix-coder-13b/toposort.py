from __future__ import annotations

import heapq
from collections import defaultdict


def topo_sort(deps: dict[str, list[str]]) -> list[str]:
    """Performs a deterministic topological sort on a dependency graph.

    Args:
        deps: A dictionary mapping each task to the list of tasks it depends on.
              (i.e., task -> prerequisites).

    Returns:
        A list of tasks in topological order. If multiple tasks are ready at
        the same time, the alphabetically smallest task is chosen first.

    Raises:
        ValueError: If a cycle is detected in the dependency graph.
    """
    # 1. Build the complete set of all nodes (keys and values)
    all_nodes: set[str] = set()
    for task, prerequisites in deps.items():
        all_nodes.add(task)
        for p in prerequisites:
            all_nodes.add(p)

    # 2. Build adjacency list (forward edges: prerequisite -> dependent tasks)
    #    and compute in-degrees (number of prerequisites remaining).
    graph: dict[str, list[str]] = defaultdict(list)
    
    for task, prerequisites in deps.items():
        seen_prereqs: set[str] = set()
        for p in prerequisites:
            # Prevent duplicate edges if the same prerequisite is listed twice
            if p not in seen_prereqs:
                seen_prereqs.add(p)
                graph[p].append(task)

    # Re-calculate in-degrees robustly from `deps`
    in_degree = {node: 0 for node in all_nodes}
    for task, prerequisites in deps.items():
        unique_prereqs = set(prerequisites)
        in_degree[task] = len(unique_prereqs)

    # 3. Initialize min-heap with all nodes having an in-degree of 0
    ready_heap: list[str] = [node for node, deg in in_degree.items() if deg == 0]
    heapq.heapify(ready_heap)

    sorted_order: list[str] = []

    # 4. Kahn's Algorithm with a priority queue (min-heap) for determinism
    while ready_heap:
        current = heapq.heappop(ready_heap)
        sorted_order.append(current)

        for neighbor in graph[current]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                heapq.heappush(ready_heap, neighbor)

    # 5. Cycle detection: if we haven't visited all nodes, a cycle exists
    if len(sorted_order) != len(all_nodes):
        raise ValueError(
            "Cycle detected in dependency graph. Topological sort is impossible."
        )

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
