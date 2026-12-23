import random

import pytest

from bktree import BKTree, levenshtein, suggest

WORDS = ["apple", "apply", "ample", "maple", "apples", "grape", "graph", "giraffe", "banana", "bandana"]


def test_levenshtein_known_values():
    assert levenshtein("kitten", "sitting") == 3
    assert levenshtein("", "abc") == 3
    assert levenshtein("abc", "abc") == 0
    assert levenshtein("flaw", "lawn") == 2


def test_levenshtein_early_exit():
    assert levenshtein("kitten", "sitting", max_distance=2) == 3      # 2 + 1, gave up
    assert levenshtein("kitten", "sitting", max_distance=3) == 3


def test_tree_finds_near_matches():
    tree = BKTree(WORDS)
    results = dict(tree.search("aple", 1))
    assert results == {"apple": 1, "ample": 1, "maple": 1}   # maple is one insertion away


def test_exact_word_is_distance_zero():
    tree = BKTree(WORDS)
    assert tree.search("banana", 0) == [("banana", 0)]


def test_search_matches_brute_force():
    rng = random.Random(3)
    alphabet = "abcde"
    words = {"".join(rng.choice(alphabet) for _ in range(rng.randint(2, 6))) for _ in range(200)}
    tree = BKTree(sorted(words))
    for query in ["abc", "cdee", "aabb"]:
        expected = sorted((word, levenshtein(query, word)) for word in words
                          if levenshtein(query, word) <= 2)
        assert sorted(tree.search(query, 2)) == expected


def test_duplicates_are_ignored():
    tree = BKTree(["apple", "apple", "apple"])
    assert tree.size == 1


def test_suggest_limits_and_orders():
    tree = BKTree(WORDS)
    results = suggest(tree, "appl", max_distance=2, limit=3)
    assert len(results) <= 3
    assert results[0][1] == 1
    assert [distance for _, distance in results] == sorted(distance for _, distance in results)


def test_empty_tree_and_validation():
    assert BKTree().search("anything") == []
    with pytest.raises(ValueError):
        BKTree().add("")
    with pytest.raises(TypeError):
        levenshtein(1, "a")
    with pytest.raises(ValueError):
        BKTree(WORDS).search("apple", -1)
