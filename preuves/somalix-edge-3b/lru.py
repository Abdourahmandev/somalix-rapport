from __future__ import annotations

class _Node:
    """Doubly linked list node for the LRU cache."""
    __slots__ = ('key', 'value', 'prev', 'next')

    def __init__(self, key: int = 0, value: int = 0) -> None:
        self.key: int = key
        self.value: int = value
        self.prev: _Node | None = None
        self.next: _Node | None = None


class LRUCache:
    """Thread-unsafe $O(1)$ Least Recently Used (LRU) Cache implementation."""

    def __init__(self, capacity: int) -> None:
        if capacity <= 0:
            raise ValueError("Capacity must be a positive integer.")
        
        self.capacity: int = capacity
        self.cache: dict[int, _Node] = {}
        
        # Sentinel head and tail nodes to avoid boundary checks during list manipulation
        self.head: _Node = _Node()
        self.tail: _Node = _Node()
        self.head.next = self.tail
        self.tail.prev = self.head

    def _remove(self, node: _Node) -> None:
        """Remove an existing node from the doubly linked list."""
        prev_node = node.prev
        next_node = node.next
        if prev_node is not None:
            prev_node.next = next_node
        if next_node is not None:
            next_node.prev = prev_node

    def _add_to_front(self, node: _Node) -> None:
        """Add a node right after the sentinel head (most recently used position)."""
        node.prev = self.head
        node.next = self.head.next
        if self.head.next is not None:
            self.head.next.prev = node
        self.head.next = node

    def get(self, key: int) -> int:
        """Retrieve value by key in O(1) time. Marks key as recently used."""
        if key not in self.cache:
            return -1
        
        node = self.cache[key]
        self._remove(node)
        self._add_to_front(node)
        return node.value

    def put(self, key: int, value: int) -> None:
        """Insert or update key-value pair in O(1) time. Evicts LRU item if at capacity."""
        if key in self.cache:
            node = self.cache[key]
            node.value = value
            self._remove(node)
            self._add_to_front(node)
            return

        if len(self.cache) >= self.capacity:
            # Evict least recently used node (sitting right before sentinel tail)
            lru_node = self.tail.prev
            if lru_node is not None and lru_node is not self.head:
                self._remove(lru_node)
                del self.cache[lru_node.key]

        new_node = _Node(key, value)
        self._add_to_front(new_node)
        self.cache[key] = new_node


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
