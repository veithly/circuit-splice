"""Reference by explicit enumeration, not by elimination."""
from functools import reduce
from itertools import combinations, product
from operator import xor
import random
import unittest

from circuit_splice import extensions, is_circuit


def independent(rows):
    return all(reduce(xor, s, 0) for k in range(1, len(rows)+1)
               for s in combinations(rows, k))


def minimal(rows):
    return bool(rows) and reduce(xor, rows, 0) == 0 and independent(rows[:-1])


def oracle(seed, pool):
    return [(i, j) for j in range(len(pool)) for i in range(j)
            if minimal((*seed, pool[i], pool[j]))]


class SpliceTest(unittest.TestCase):
    def test_small_multisets(self):
        for k in range(6):
            for rows in product(range(4), repeat=k):
                self.assertEqual(is_circuit(iter(rows)), minimal(rows), rows)

    def test_all_short_seeds(self):
        pool = list(range(8)) * 2
        for k in range(4):
            for seed in product(range(8), repeat=k):
                if independent(seed):
                    self.assertEqual(list(extensions(iter(seed), iter(pool))),
                                     oracle(seed, pool), seed)
                else:
                    with self.assertRaises(ValueError):
                        list(extensions(seed, pool))

    def test_random_labelled_duplicates(self):
        rng = random.Random(508)
        for _ in range(220):
            seed = []
            for _ in range(rng.randrange(6)):
                x = rng.randrange(32)
                if independent([*seed, x]):
                    seed.append(x)
            pool = rng.choices(range(32), k=12)
            self.assertEqual(list(extensions(seed, pool)), oracle(seed, pool))

    def test_wide_sparse_bits(self):
        a, b, c = (1 << i for i in (0, 103, 12000))
        self.assertEqual(list(extensions([a, b], [a, b, c, c ^ a ^ b])),
                         [(2, 3)])
        self.assertTrue(is_circuit([a, b, c, a ^ b ^ c]))

    def test_streaming(self):
        def stream():
            yield 3
            yield 2
            raise AssertionError("read too far")
        self.assertEqual(next(extensions([1], stream())), (0, 1))

    def test_invalid_values(self):
        for value, exc in ((-1, ValueError), (True, TypeError), (0.0, TypeError),
                           (None, TypeError), ("7", TypeError)):
            with self.assertRaises(exc):
                list(extensions([value], [1]))
            with self.assertRaises(exc):
                list(extensions([], [1, value]))
            with self.assertRaises(exc):
                is_circuit([0, 0, value])


if __name__ == "__main__":
    unittest.main()
