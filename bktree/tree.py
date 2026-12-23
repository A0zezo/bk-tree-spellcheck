"""A BK-tree for approximate string search, and the edit distance it is built on.

A BK-tree stores words so that a query only visits the branches that can still contain a match: each
edge is labelled with the edit distance between parent and child, and the triangle inequality says a
word at distance d from the parent can only be within k of a query that is within d-k..d+k. That turns
a scan over the whole dictionary into a walk over a few branches.
"""
from __future__ import annotations


def levenshtein(first: str, second: str, max_distance: int | None = None) -> int:
    """Edit distance with insertions, deletions and substitutions. Returns max_distance+1 to bail early."""
    if not isinstance(first, str) or not isinstance(second, str):
        raise TypeError("both arguments must be strings")
    if max_distance is not None and max_distance < 0:
        raise ValueError("max_distance must not be negative")
    if first == second:
        return 0
    if len(first) < len(second):
        first, second = second, first
    if max_distance is not None and len(first) - len(second) > max_distance:
        return max_distance + 1
    previous = list(range(len(second) + 1))
    for i, left in enumerate(first, start=1):
        current = [i]
        best = current[0]
        for j, right in enumerate(second, start=1):
            cost = 0 if left == right else 1
            value = min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + cost)
            current.append(value)
            if value < best:
                best = value
        if max_distance is not None and best > max_distance:
            return max_distance + 1
        previous = current
    return previous[-1]


class _Node:
    __slots__ = ("word", "children")

    def __init__(self, word: str):
        self.word = word
        self.children: dict[int, "_Node"] = {}


class BKTree:
    def __init__(self, words=()):
        self.root: _Node | None = None
        self.size = 0
        for word in words:
            self.add(word)

    def add(self, word: str) -> None:
        if not isinstance(word, str) or not word:
            raise ValueError("words must be non-empty strings")
        if self.root is None:
            self.root = _Node(word)
            self.size = 1
            return
        node = self.root
        while True:
            distance = levenshtein(word, node.word)
            if distance == 0:
                return                        # already present
            child = node.children.get(distance)
            if child is None:
                node.children[distance] = _Node(word)
                self.size += 1
                return
            node = child

    def search(self, word: str, max_distance: int = 2):
        """Every stored word within `max_distance` edits, as (word, distance), nearest first."""
        if max_distance < 0:
            raise ValueError("max_distance must not be negative")
        if self.root is None:
            return []
        found = []
        stack = [self.root]
        while stack:
            node = stack.pop()
            # pruning needs the exact distance: a truncated one (max_distance + 1) is only a lower
            # bound, and using it would skip branches that do contain matches
            distance = levenshtein(word, node.word)
            if distance <= max_distance:
                found.append((node.word, distance))
            for edge, child in node.children.items():
                if abs(edge - distance) <= max_distance:
                    stack.append(child)
        found.sort(key=lambda item: (item[1], item[0]))
        return found


def suggest(tree: BKTree, word: str, max_distance: int = 2, limit: int = 5):
    return tree.search(word, max_distance)[:limit]
