from __future__ import annotations

import heapq


def topo_sort(deps: dict[str, list[str]]) -> list[str]:
    """Performs a deterministic topological sort on a task dependency graph.

    Args:
        deps: A dictionary mapping each task to its list of direct dependencies.
              Dependencies may also appear as values without explicit keys.

    Returns:
        A list of task names ordered such that every task appears after all
        its dependencies. Tasks ready at the same time are ordered alphabetically.

    Raises:
        ValueError: If a cyclic dependency is detected in the graph.
    """
    # 1. Discover all unique nodes (both keys and values)
    all_nodes: set[str] = set(deps.keys())
    for task, prereqs in deps.items():
        all_nodes.add(task)
        for p in prereqs:
            all_nodes.add(p)

    # 2. Build adjacency lists and in-degree counts
    # graph: prereq -> list of tasks that depend on it (outgoing edges)
    graph: dict[str, list[str]] = {node: [] for node in all_nodes}
    in_degree: dict[str, int] = {node: 0 for node in all_nodes}

    # Track active incoming edges to prevent double-counting duplicate dependencies in the same list
    seen_edges: set[tuple[str, str]] = set()

    for task, prereqs in deps.items():
        for p in prereqs:
            edge = (p, task)
            if edge not in seen_edges:
                seen_edges.add(edge)
                graph[p].append(task)
                in_degree[task] += 1

    # 3. Initialize min-heap with all nodes having an in-degree of 0
    # Alphabetical tie-breaking is guaranteed by heap ordering
    heap: list[str] = [node for node, deg in in_degree.items() if deg == 0]
    heapq.heapify(heap)

    result: list[str] = []

    # 4. Process nodes using Kahn's algorithm with a min-heap
    while heap:
        current = heapq.heappop(heap)
        result.append(current)

        for neighbor in graph[current]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                heapq.heappush(heap, neighbor)

    # 5. Check for cycles
    if len(result) != len(all_nodes):
        raise ValueError("Cyclic dependency detected in task graph.")

    return result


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
