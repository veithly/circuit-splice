# Circuit splice

Find every way to complete an independent collection of binary vectors to
a minimal dependency by adding two labelled vectors. A row is a nonnegative
Python integer; bit positions are coordinates over GF(2). The input pool may
be streamed. Duplicate rows retain their own indices.

For example, which pairs of candidate parity checks make the three existing
checks redundant as a group, but leave every proper subsystem independent?

```pycon
>>> from circuit_splice import extensions, is_circuit
>>> seed = [1, 2, 4]
>>> candidates = [8, 3, 15, 5, 8]
>>> list(extensions(seed, candidates))
[(0, 2), (2, 4)]
>>> is_circuit(seed + [8, 15])
True
>>> is_circuit(seed + [3, 4])
False

```

Copy `circuit_splice.py` into a Python 3.10+ project. No dependencies.
Iteration yields index pairs with smaller index first, ordered by the
second index then the first. Validation of the stream is lazy; the seed
must be independent. An empty iterator rules out **only** the fixed
seed and the given pool, not every possible seed.

## Why two rows are enough to check locally

For a seed of rank *r* with XOR *s*, appending *x* and *y* makes the
total XOR zero exactly when *y = x XOR s*. This condition alone is not
enough: if *x* belongs to the seed span then a proper dependent subsystem
already exists. Otherwise the new rank is *r + 1*. The only nonzero
relation is the full set, so the result is a circuit. The algorithm keeps
a binary echelon basis and indexes earlier out-of-span masks by value.

For *m* pool items and *z* output pairs, the work is
O((r + m)(r + 1) + z) expected mask operations with hashing, and stored
rows and indices take O(r + m) space. Integer operations scale with bit
width; many duplicate labels can make the output quadratic.

Run the independent subset-enumeration tests and examples:

```sh
python -m unittest -q
python -m doctest README.md circuit_splice.py
```
