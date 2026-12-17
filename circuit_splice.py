"""Complete binary-vector circuits by adjoining a pair of labelled rows.

>>> list(extensions([1, 2], [4, 7, 4, 3, 0]))
[(0, 1), (1, 2)]
>>> is_circuit([1, 2, 4, 7])
True
>>> is_circuit([1, 1, 2, 2])
False
"""

from collections.abc import Iterable, Iterator

__all__ = ["extensions", "is_circuit"]


def _row(value: int) -> int:
    if type(value) is not int:
        raise TypeError("rows must be nonnegative integers, not booleans")
    if value < 0:
        raise ValueError("negative bit mask")
    return value


def _reduce(x: int, pivots: dict[int, int]) -> int:
    """Return zero iff x belongs to the span; residuals are not canonical."""
    while x:
        pivot = pivots.get(x.bit_length())
        if pivot is None:
            break
        x ^= pivot
    return x


def is_circuit(rows: Iterable[int]) -> bool:
    """Whether the nonempty, labelled rows form a minimal dependency.

    A single zero or a pair of equal nonzero rows is a valid circuit.
    Larger circuits have distinct nonzero rows. Validates every input.

    >>> is_circuit([])
    False
    >>> is_circuit([0])
    True
    >>> is_circuit([8, 8])
    True
    """
    pivots: dict[int, int] = {}
    total = 0
    n = 0
    for item in rows:
        x = _row(item)
        n += 1
        total ^= x
        r = _reduce(x, pivots)
        if r:
            pivots[r.bit_length()] = r
    return total == 0 and n == len(pivots) + 1


def extensions(seed: Iterable[int], pool: Iterable[int]) -> Iterator[tuple[int, int]]:
    """Yield all (i,j), i<j, in increasing (j,i) order, with no backtracking.

    A pair is returned iff appending those two rows to the fixed seed gives
    a circuit. Equal pool masks at different indices remain distinct choices.
    A dependent seed raises ValueError. Validation is lazy as rows arrive.

    >>> list(extensions([], [5, 0, 5, 0, 5]))
    [(0, 2), (0, 4), (2, 4)]
    >>> list(extensions([1, 2], [0, 3, 1, 2]))
    []
    """
    pivots: dict[int, int] = {}
    total = 0
    for item in seed:
        x = _row(item)
        r = _reduce(x, pivots)
        if not r:
            raise ValueError("seed must be independent")
        pivots[r.bit_length()] = r
        total ^= x
    pending: dict[int, list[int]] = {}
    for j, item in enumerate(pool):
        x = _row(item)
        if not _reduce(x, pivots):
            continue
        for i in pending.get(x ^ total, ()):
            yield i, j
        pending.setdefault(x, []).append(j)
