"""Build a BK-tree over a dictionary and compare its search cost with a brute-force scan."""
import random
import time

from bktree import BKTree, levenshtein

rng = random.Random(5)
alphabet = "abcdefghijklmnopqrstuvwxyz"

# a synthetic dictionary: 5000 words, which is small enough to brute force for comparison
words = {"".join(rng.choice(alphabet) for _ in range(rng.randint(3, 9))) for _ in range(5000)}
words.update({"retrieval", "embedding", "tokenizer", "gradient", "python", "vector", "cluster", "latency"})

start = time.perf_counter()
tree = BKTree(sorted(words))
build_ms = (time.perf_counter() - start) * 1000
print(f"dictionary: {len(words)} words, tree built in {build_ms:.1f} ms")

queries = ["retrival", "embeding", "tokeniser", "gradiant", "pythom", "vectr", "clustr", "latancy"]

print()
print(f"{'query':12} {'suggestions':48} {'ms':>7}")
tree_total = 0.0
for query in queries:
    start = time.perf_counter()
    results = tree.search(query, max_distance=2)[:3]
    elapsed = (time.perf_counter() - start) * 1000
    tree_total += elapsed
    shown = ", ".join(f"{word}({distance})" for word, distance in results) or "none"
    print(f"{query:12} {shown:48} {elapsed:7.3f}")

start = time.perf_counter()
for query in queries:
    brute = sorted((word, levenshtein(query, word)) for word in words
                   if levenshtein(query, word) <= 2)[:3]
brute_total = (time.perf_counter() - start) * 1000
print()
print(f"tree search over {len(queries)} queries:   {tree_total:7.2f} ms")
print(f"brute-force scan, same queries:  {brute_total:7.2f} ms")
print(f"speedup: {brute_total / tree_total:.1f}x on this dictionary")
print()
for radius in (1, 2):
    start = time.perf_counter()
    for query in queries:
        tree.search(query, radius)
    tree_ms = (time.perf_counter() - start) * 1000
    start = time.perf_counter()
    for query in queries:
        [word for word in words if levenshtein(query, word) <= radius]
    brute_ms = (time.perf_counter() - start) * 1000
    print(f"radius {radius}: tree {tree_ms:7.2f} ms, brute {brute_ms:7.2f} ms, "
          f"speedup {brute_ms / tree_ms:4.1f}x")

print()
print("agreement with brute force on the first query:")
print(f"  tree:  {tree.search(queries[0], 2)[:3]}")
print(f"  brute: {sorted((word, levenshtein(queries[0], word)) for word in words if levenshtein(queries[0], word) <= 2)[:3]}")
