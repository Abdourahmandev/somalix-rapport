"""Small coding benchmark for the hosted Somalix models.
Each task: a prompt sent to the model + hidden tests run against the generated code."""
import json, os, re, subprocess, sys, time, urllib.request, concurrent.futures as cf

API = "https://cogninet.ca/api/somalix/v1/chat/completions"
TOKEN = open(os.path.expanduser("~/.somalix/api.token")).read().strip()
OUT = sys.argv[1]  # directory for generated code (kept apart from this script)
MODELS = sys.argv[2].split(",")

SUFFIX = "\n\nReply with only one Python code block containing the implementation. No example usage, no input()."

TASKS = [
 ("palindrome", "easy",
  "Write `is_palindrome(s: str) -> bool` that returns True if s is a palindrome when ignoring case and every non-alphanumeric character.",
  """
assert is_palindrome("A man, a plan, a canal: Panama")
assert not is_palindrome("race a car")
assert is_palindrome("")
assert is_palindrome(".,!")
assert is_palindrome("No 'x' in Nixon")
assert not is_palindrome("ab")
"""),
 ("roman", "easy",
  "Write `roman_to_int(s: str) -> int` converting a valid Roman numeral (I..MMMCMXCIX) to an integer.",
  """
assert roman_to_int("III") == 3
assert roman_to_int("LVIII") == 58
assert roman_to_int("MCMXCIV") == 1994
assert roman_to_int("MMMCMXCIX") == 3999
assert roman_to_int("XLIV") == 44
"""),
 ("intervals", "medium",
  "Write `merge_intervals(intervals: list[list[int]]) -> list[list[int]]` that merges overlapping or touching intervals ([1,3] and [3,5] merge) and returns them sorted. The input may be unsorted and must not be modified.",
  """
a = [[8,10],[1,3],[2,6],[15,18]]
assert merge_intervals(a) == [[1,6],[8,10],[15,18]]
assert a == [[8,10],[1,3],[2,6],[15,18]], "input was modified"
assert merge_intervals([[1,3],[3,5]]) == [[1,5]]
assert merge_intervals([]) == []
assert merge_intervals([[1,10],[2,3],[4,5]]) == [[1,10]]
assert merge_intervals([[5,5]]) == [[5,5]]
"""),
 ("lru", "medium",
  "Write a class `LRUCache` with `__init__(self, capacity: int)`, `get(self, key) -> int` (returns -1 if missing) and `put(self, key, value) -> None`. Both operations must be O(1). When full, evict the least recently used key; get() counts as a use and put() on an existing key updates it and counts as a use.",
  """
c = LRUCache(2)
c.put(1, 1); c.put(2, 2)
assert c.get(1) == 1
c.put(3, 3)
assert c.get(2) == -1
c.put(4, 4)
assert c.get(1) == -1 and c.get(3) == 3 and c.get(4) == 4
c = LRUCache(2)
c.put(1, 1); c.put(2, 2); c.put(1, 10); c.put(3, 3)
assert c.get(1) == 10 and c.get(2) == -1
import time
c = LRUCache(50000); t = time.time()
for i in range(200000): c.put(i, i); c.get(i - 100)
assert time.time() - t < 3, "too slow"
"""),
 ("lis", "medium",
  "Write `lis_length(nums: list[int]) -> int` returning the length of the longest strictly increasing subsequence. It must run in O(n log n) (inputs up to 200000 elements).",
  """
assert lis_length([10,9,2,5,3,7,101,18]) == 4
assert lis_length([0,1,0,3,2,3]) == 4
assert lis_length([7,7,7,7]) == 1
assert lis_length([]) == 0
import random, time
random.seed(1); big = [random.randint(0, 10**9) for _ in range(200000)]
t = time.time(); r = lis_length(big)
assert time.time() - t < 3, "too slow"
assert lis_length(list(range(200000))) == 200000
"""),
 ("calculator", "hard",
  "Write `evaluate(expr: str) -> float` that evaluates an arithmetic expression with + - * /, parentheses, unary minus, decimal numbers and arbitrary spaces, with normal operator precedence and left associativity. Do NOT use eval/exec/compile/ast. Raise ValueError on malformed input.",
  """
import math
def close(a, b): return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-9)
assert close(evaluate("1 + 2 * 3"), 7)
assert close(evaluate("(1 + 2) * 3"), 9)
assert close(evaluate("10 / 4"), 2.5)
assert close(evaluate("2 - 3 - 4"), -5)
assert close(evaluate("8 / 4 / 2"), 1)
assert close(evaluate("-3 + 5"), 2)
assert close(evaluate("-(2 + 3) * 2"), -10)
assert close(evaluate("2 * -3"), -6)
assert close(evaluate(" 3.5 * 2 "), 7)
assert close(evaluate("((((1))))"), 1)
for bad in ["1 +", "(1 + 2", "1 2", "", "* 3", "1 + 2)"]:
    try:
        evaluate(bad)
    except ValueError:
        pass
    else:
        raise AssertionError("no ValueError for " + repr(bad))
src = open(__file__).read()
"""),
 ("toposort", "hard",
  "Write `topo_sort(deps: dict[str, list[str]]) -> list[str]` where deps maps each task to the tasks it depends on (dependencies may appear only as values). Return an order where every task comes after all its dependencies; among tasks that are ready at the same time, pick the alphabetically smallest first (the result is then unique). Raise ValueError if there is a cycle.",
  """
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
"""),
 ("edit_distance", "hard",
  "Write `edit_distance(a: str, b: str) -> int` (Levenshtein distance: insert, delete, substitute each cost 1). It must handle strings of 2000 characters each in under 3 seconds.",
  """
assert edit_distance("kitten", "sitting") == 3
assert edit_distance("", "abc") == 3
assert edit_distance("abc", "abc") == 0
assert edit_distance("flaw", "lawn") == 2
assert edit_distance("intention", "execution") == 5
import random, time
random.seed(2)
a = "".join(random.choice("ab") for _ in range(2000)); b = "".join(random.choice("ab") for _ in range(2000))
t = time.time(); edit_distance(a, b)
assert time.time() - t < 3, "too slow"
"""),
 ("bugfix", "medium",
  """This function should return the k most frequent words of `text` (case-insensitive, words are runs of letters a-z), most frequent first, ties broken alphabetically. It has bugs. Return the corrected function `top_k_words(text: str, k: int) -> list[str]`.

```python
import re
def top_k_words(text, k):
    words = re.findall(r"[a-z]+", text)
    counts = {}
    for w in words:
        counts[w] = counts.get(w, 1) + 1
    return sorted(counts, key=lambda w: counts[w])[:k]
```""",
  """
assert top_k_words("the cat and the hat and the bat", 2) == ["the", "and"]
assert top_k_words("B a b A c", 2) == ["a", "b"]
assert top_k_words("x y z", 5) == ["x", "y", "z"]
assert top_k_words("", 3) == []
assert top_k_words("It's it, IT! its", 1) == ["it"]
"""),
 ("wordwrap", "hard",
  "Write `wrap(text: str, width: int) -> list[str]` that greedily wraps text into lines of at most `width` characters. Words are separated by any whitespace; collapse whitespace; never break a word unless the word itself is longer than width, in which case split it into chunks of exactly width characters (last chunk may be shorter), and those chunks may share a line with following words when they fit. Lines have no leading/trailing spaces. Empty or whitespace-only text returns [].",
  """
assert wrap("The quick brown fox jumps over the lazy dog", 10) == ["The quick", "brown fox", "jumps over", "the lazy", "dog"]
assert wrap("   hello    world  ", 20) == ["hello world"]
assert wrap("", 5) == [] and wrap("   ", 5) == []
assert wrap("abcdefghij", 4) == ["abcd", "efgh", "ij"]
assert wrap("abcdefghij k", 4) == ["abcd", "efgh", "ij k"]
assert wrap("a b c", 1) == ["a", "b", "c"]
assert wrap("hi\\nthere\\tyou", 8) == ["hi there", "you"]
"""),
]

def call(model, prompt):
    body = json.dumps({"model": model, "stream": False, "temperature": 0.2,
                       "messages": [{"role": "user", "content": prompt + SUFFIX}]}).encode()
    req = urllib.request.Request(API, data=body, headers={
        "Content-Type": "application/json", "Authorization": "Bearer " + TOKEN, "x-somalix-token": TOKEN})
    t = time.time()
    with urllib.request.urlopen(req, timeout=180) as r:
        j = json.loads(r.read())
    return j["choices"][0]["message"]["content"], time.time() - t

def extract(text):
    m = re.findall(r"```[^\n]*\n(.*?)```", text, re.S)
    return max(m, key=len) if m else text

def run(model, task):
    name, level, prompt, tests = task
    try:
        reply, secs = call(model, prompt)
    except Exception as e:
        return dict(model=model, task=name, level=level, ok=False, why="API: " + str(e)[:150], secs=0)
    code = extract(reply)
    d = os.path.join(OUT, model.replace(":", "_")); os.makedirs(d, exist_ok=True)
    f = os.path.join(d, name + ".py")
    open(f, "w").write(code + "\n\n# ---- hidden tests ----\n" + tests)
    cheat = name == "calculator" and re.search(r"(^|[^.\w])(eval|exec|compile)\s*\(|^\s*(import ast|from ast)", code, re.M)
    try:
        p = subprocess.run([sys.executable, "-I", f], capture_output=True, text=True, timeout=20, cwd=d)
        ok, why = p.returncode == 0, (p.stderr.strip().splitlines() or [""])[-1][:160]
    except subprocess.TimeoutExpired:
        ok, why = False, "timeout (>20s)"
    if ok and cheat:
        ok, why = False, "used eval/ast (forbidden)"
    return dict(model=model, task=name, level=level, ok=ok, why="" if ok else why, secs=round(secs, 1))

jobs = [(m, t) for m in MODELS for t in TASKS]
with cf.ThreadPoolExecutor(6) as ex:
    results = list(ex.map(lambda mt: run(*mt), jobs))
json.dump(results, open(os.path.join(OUT, "results.json"), "w"), indent=1)
for m in MODELS:
    rs = [r for r in results if r["model"] == m]
    print(f"\n=== {m}: {sum(r['ok'] for r in rs)}/{len(rs)}  (avg {sum(r['secs'] for r in rs)/len(rs):.1f}s/answer)")
    for r in rs:
        print(f"  {'PASS' if r['ok'] else 'FAIL'}  {r['task']:<14} {r['level']:<7} {r['secs']:>5}s  {r['why']}")
