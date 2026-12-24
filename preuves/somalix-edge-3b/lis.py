from __future__ import annotations
from bisect import bisect_left


def lis_length(nums: list[int]) -> int:
    """Computes the length of the longest strictly increasing subsequence (LIS)
    in O(n log n) time using binary search (Patience Sorting approach).

    Args:
        nums: A list of integers.

    Returns:
        The length of the longest strictly increasing subsequence.
    """
    if not nums:
        return 0

    sub: list[int] = []
    for x in nums:
        idx = bisect_left(sub, x)
        if idx == len(sub):
            sub.append(x)
        else:
            sub[idx] = x
    return len(sub)


# ---- hidden tests ----

assert lis_length([10,9,2,5,3,7,101,18]) == 4
assert lis_length([0,1,0,3,2,3]) == 4
assert lis_length([7,7,7,7]) == 1
assert lis_length([]) == 0
import random, time
random.seed(1); big = [random.randint(0, 10**9) for _ in range(200000)]
t = time.time(); r = lis_length(big)
assert time.time() - t < 3, "too slow"
assert lis_length(list(range(200000))) == 200000
