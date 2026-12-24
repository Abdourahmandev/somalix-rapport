from __future__ import annotations

from typing import Any, Optional


class _Node:
    """Doubly linked list node for internal O(1) LRU implementation."""

    __slots__ = ("key", "val", "prev", "next")

    def __init__(self, key: Any = None, val: Any = None) -> None:
        self.key: Any = key
        self.val: Any = val
        self.prev: Optional[_Node] = None
        self.next: Optional[_Node] = None


class LRUCache:
    """A thread-unsafe Least Recently Used (LRU) Cache providing O(1) time complexity

    for both `get` and `put` operations.
    """

    def __init__(self, capacity: int) -> None:
        if capacity <= 0:
            raise ValueError("Capacity must be a positive integer greater than 0.")
        self.capacity: int = capacity
        self.cache: dict[Any, _Node] = {}

        # Sentinel head and tail nodes to eliminate edge cases in list manipulation
        self.head: _Node = _Node()
        self.tail: _Node = _Node()
        self.head.next = self.tail
        self.tail.prev = self.head

    def _remove(self, node: _Node) -> None:
        """Remove an arbitrary node from the doubly linked list."""
        prev_node = node.prev
        next_node = node.next
        if prev_node is not None:
            prev_node.next = next_node
        if next_node is not None:
            next_node.prev = prev_node

    def _add_to_front(self, node: _Node) -> None:
        """Insert a node right after the sentinel head (marking it as most recently used)."""
        original_first = self.head.next
        self.head.next = node
        node.prev = self.head
        node.next = original_first
        if original_first is not None:
            original_first.prev = node

    def get(self, key: Any) -> Any:
        """Retrieve the value associated with the key in O(1) time.

        Returns -1 if the key is not present. Marks the accessed key as recently used.
        """
        if key not in self.cache:
            return -1

        node = self.cache[key]
        self._remove(node)
        self._add_to_front(node)
        return node.val

    def put(self, key: Any, value: Any) -> None:
        """Insert or update a key-value pair in O(1) time.

        Evicts the least recently used item if capacity is exceeded.
        """
        if key in self.cache:
            node = self.cache[key]
            node.val = value
            self._remove(node)
            self._add_to_front(node)
        else:
            if len(self.cache) >= self.capacity:
                # Evict LRU item (the node just before the sentinel tail)
                lru_node = self.tail.prev
                if lru_node is not None and lru_node is not self.head:
                    self._remove(lru_node)
                    del self.cache[lru_node.key]

            new_node = _Node(key, value)
            self.cache[key] = new_node
            self._add_to_front(new_node)


# ---- hidden tests ----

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
