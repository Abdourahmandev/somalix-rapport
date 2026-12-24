from __future__ import annotations
import bisect

def lis_length(nums: list[int]) -> int:
    """Computes the length of the longest strictly increasing subsequence in O(n log n)."""
    if not nums:
        return 0

    tails: list[int] = []
    for x in nums:
        idx = bisect.bisect_left(tails, x)
        if idx == len(tails):
            tails.append(x)
        else:
            tails[idx] = x
            
    return len(tails)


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
