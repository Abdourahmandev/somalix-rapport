from __future__ import annotations


def merge_intervals(intervals: list[list[int]]) -> list[list[int]]:
    """Merges overlapping or touching intervals and returns them sorted.

    Does not modify the input list or its nested intervals.
    """
    if not intervals:
        return []

    # Create a deep copy and sort by start time, then by end time
    sorted_intervals = sorted(
        [list(interval) for interval in intervals], key=lambda x: (x[0], x[1])
    )

    merged: list[list[int]] = []

    for current in sorted_intervals:
        if not merged:
            merged.append(current)
            continue

        last = merged[-1]

        # Check if current interval overlaps or touches the last merged interval
        # Touching condition: current[0] <= last[1]
        if current[0] <= last[1]:
            # Merge by updating the end time of the last interval if current extends further
            last[1] = max(last[1], current[1])
        else:
            merged.append(current)

    return merged


# ---- hidden tests ----

a = [[8,10],[1,3],[2,6],[15,18]]
assert merge_intervals(a) == [[1,6],[8,10],[15,18]]
assert a == [[8,10],[1,3],[2,6],[15,18]], "input was modified"
assert merge_intervals([[1,3],[3,5]]) == [[1,5]]
assert merge_intervals([]) == []
assert merge_intervals([[1,10],[2,3],[4,5]]) == [[1,10]]
assert merge_intervals([[5,5]]) == [[5,5]]
