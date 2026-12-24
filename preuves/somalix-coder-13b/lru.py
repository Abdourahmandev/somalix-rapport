from __future__ import annotations

from typing import Any


class Node:
    """Double-linked list node for O(1) removals and insertions."""

    __slots__ = ("key", "val", "prev", "next")

    def __init__(self, key: Any = None, val: Any = None) -> None:
        self.key = key
        self.val = val
        self.prev: Node | None = None
        self.next: Node | None = None


class LRUCache:
    """A Least Recently Used (LRU) Cache implementing O(1) get and put operations."""

    def __init__(self, capacity: int) -> None:
        if capacity <= 0:
            raise ValueError("Capacity must be a positive integer.")
        self.capacity = capacity
        self.cache: dict[Any, Node] = {}

        # Sentinel nodes for head (most recently used) and tail (least recently used)
        self.head = Node()
        self.tail = Node()
        self.head.next = self.tail
        self.tail.prev = self.head

    def _remove(self, node: Node) -> None:
        """Remove a node from the double-linked list."""
        prev_node = node.prev
        next_node = node.next
        if prev_node is not None:
            prev_node.next = next_node
        if next_node is not None:
            next_node.prev = prev_node

    def _add_to_front(self, node: Node) -> None:
        """Insert a node right after the head (most recently used position)."""
        original_first = self.head.next
        self.head.next = node
        node.prev = self.head
        node.next = original_first
        if original_first is not None:
            original_first.prev = node

    def get(self, key: Any) -> Any:
        """Retrieve value by key in O(1) time. Returns -1 if key is missing."""
        if key not in self.cache:
            return -1

        node = self.cache[key]
        self._remove(node)
        self._add_to_front(node)
        return node.val

    def put(self, key: Any, value: Any) -> None:
        """Insert or update key-value pair in O(1) time. Evicts LRU item if capacity is exceeded."""
        if key in self.cache:
            node = self.cache[key]
            node.val = value
            self._remove(node)
            self._add_to_front(node)
            return

        if len(self.cache) >= self.capacity:
            # Evict least recently used item (the one right before tail)
            lru = self.tail.prev
            if lru is not None and lru is not self.head:
                self._remove(lru)
                del self.cache[lru.key]

        new_node = Node(key, value)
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
