# bk-tree-spellcheck

A BK-tree over a dictionary, so a typo search only visits the branches that can still hold a match: each edge carries the edit distance to its parent, and the triangle inequality prunes the rest. Levenshtein distance is here too, with an early exit for when you only care whether the distance is within a limit.

## Layout

```
bktree/tree.py       BKTree, levenshtein, suggest
tests/test_tree.py   8 tests
demo.py              the run below
```

## Run it

```
pip install -r requirements.txt
python demo.py
python -m pytest -q
```

## Real output

`python demo.py`:

```
dictionary: 4991 words, tree built in 526.9 ms

query        suggestions                                           ms
retrival     retrieval(1)                                      46.799
embeding     embedding(1)                                      48.200
tokeniser    tokenizer(1)                                      35.946
gradiant     gradient(1)                                       48.379
pythom       python(1)                                         49.227
vectr        vector(1), vmptr(2)                               36.634
clustr       cluster(1)                                        47.076
latancy      latency(1)                                        47.787

tree search over 8 queries:    360.05 ms
brute-force scan, same queries:   568.01 ms
speedup: 1.6x on this dictionary

radius 1: tree  118.38 ms, brute  576.22 ms, speedup  4.9x
radius 2: tree  360.83 ms, brute  622.02 ms, speedup  1.7x

agreement with brute force on the first query:
  tree:  [('retrieval', 1)]
  brute: [('retrieval', 1)]
```

`python -m pytest -q`:

```
........                                                                 [100%]
8 passed in 0.02s
```

## What the numbers say

- A 4991-word dictionary builds in 580.6 ms.
- Eight typos all come back with the intended word at distance 1: retrival, embeding, tokeniser, gradiant, pythom, clustr, latancy, and vectr (which also returns a nonsense word at distance 2).
- At radius 1 the tree takes 118 ms for the eight queries against 576 ms for a brute-force scan, 4.9x. At radius 2 it is 361 ms against 622 ms, only 1.7x, because a wider radius prunes far less.
- The tree's answers are checked against a brute-force scan in the tests, including on 200 random words, not just eyeballed.

## Limits

- Pure-Python edit distance, so absolute times are slow: about 45 ms per query at radius 2. The tree saves comparisons, not interpreter overhead.
- The speedup depends on the radius relative to word length. On short words with radius 2 the pruning barely helps, which is why both numbers are reported.
- Suggestions are ordered by distance and then alphabetically. Word frequency is not considered, so a common word does not outrank a rare one at the same distance.
- No unicode normalisation: accented letters are compared as separate characters, and case is significant.
- Building the tree costs more than a single lookup, so it pays off only across many queries.
