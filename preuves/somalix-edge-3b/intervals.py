from __future__ import annotations

from typing import List


def merge_intervals(intervals: list[list[int]]) -> list[list[int]]:
    """Merges overlapping or touching intervals and returns them sorted.

    The input list and its inner lists are not modified.

    Args:
        intervals: A list of intervals, where each interval is [start, end].

    Returns:
        A new list of merged and sorted intervals.
    """
    if not intervals:
        return []

    # Sort intervals based on the starting value without mutating the original input structure
    sorted_intervals = sorted([list(interval) for interval in intervals], key=lambda x: x[0])

    merged: List[List[int]] = [list(sorted_intervals[0])]

    for current in sorted_intervals[1:]:
        last_merged = merged[-1]

        # Check if current interval overlaps or touches the last merged interval
        if current[0] <= last_merged[1]:
            # Merge by updating the end of the last merged interval if current extends further
            last_merged[1] = max(last_merged[1], current[1])
        else:
            merged.append(list(current))

    return merged


# ---- hidden tests ----

a = [[8,10],[1,3],[2,6],[15,18]]
assert merge_intervals(a) == [[1,6],[8,10],[15,18]]
assert a == [[8,10],[1,3],[2,6],[15,18]], "input was modified"
assert merge_intervals([[1,3],[3,5]]) == [[1,5]]
assert merge_intervals([]) == []
assert merge_intervals([[1,10],[2,3],[4,5]]) == [[1,10]]
assert merge_intervals([[5,5]]) == [[5,5]]
