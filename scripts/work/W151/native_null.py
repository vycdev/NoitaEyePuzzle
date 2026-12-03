"""Native batch implementation of the fixed conditional rejection law."""

from collections import Counter
import ctypes
from functools import lru_cache
from itertools import permutations, product
from math import log, sqrt
from pathlib import Path
import random


NATIVE_CAP = 65536
LIBRARY = Path(__file__).resolve().parents[3] / "generated/work_W151/conditioned_shuffle.dylib"


@lru_cache(maxsize=1)
def kernel():
    library = ctypes.CDLL(str(LIBRARY))
    signed = ctypes.POINTER(ctypes.c_int16)
    unsigned = ctypes.POINTER(ctypes.c_uint8)
    function = library.reassign
    function.argtypes = [unsigned, signed, signed, signed, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                         ctypes.c_int, ctypes.c_int, ctypes.c_uint64, unsigned,
                         ctypes.POINTER(ctypes.c_uint64)]
    function.restype = ctypes.c_int
    return function


def batch(original, body, groups_by_block, draws, rng):
    n = len(original)
    assert len(body) == n
    group_ids = [-1] * n
    block_ids = []
    for block, groups in enumerate(groups_by_block):
        for members in groups:
            assert members
            for index in members:
                assert group_ids[index] == -1
                group_ids[index] = len(block_ids)
            block_ids.append(block)
    u8 = ctypes.c_uint8
    s16 = ctypes.c_int16
    input_labels = (u8 * n)(*original)
    body_ids = (s16 * n)(*body)
    memberships = (s16 * n)(*group_ids)
    blocks = (s16 * len(block_ids))(*block_ids)
    output = (u8 * (n * draws))()
    attempts = ctypes.c_uint64()
    status = kernel()(input_labels, body_ids, memberships, blocks, n, len(block_ids),
                      len(groups_by_block), draws, NATIVE_CAP, rng.getrandbits(64), output,
                      ctypes.byref(attempts))
    if status < 0:
        raise ValueError("Null block choices split neighboring mutable cells")
    if status > 0:
        raise TimeoutError(f"Native conditional shuffle capped in draw {(status - 1) // len(groups_by_block)}")
    raw = bytes(output)
    return (raw[i:i + n] for i in range(0, len(raw), n)), attempts.value


def replay_native(draws=4096):
    examples = (
        ((2, 0, 1, 0, 2, 1), ((1, 2, 3, 4),)),
        ((1, 0, 1, 2, 0, 1), ((1, 3, 5), (0, 2, 4))),
        ((0, 1, 2, 0, 2, 1, 0), ((1, 3, 5), (2, 4, 6))),
        ((0, 2, 1, 0, 1, 2, 1, 0), ((0, 2, 4, 6), (1, 3, 5, 7))),
        ((3, 0, 3, 1, 0, 1, 2, 3, 2), ((1, 3, 5, 7), (0, 2, 4, 6, 8))),
    )
    receipts = []
    for i, (original, groups) in enumerate(examples):
        all_orders = [set(permutations(original[t] for t in group)) for group in groups]
        exact = set()
        for candidate in product(*all_orders):
            row = list(original)
            for coords, values in zip(groups, candidate):
                for t, glyph in zip(coords, values):
                    row[t] = glyph
            if all(a != b for a, b in zip(row, row[1:])):
                exact.add(bytes(row))
        sample, attempts = batch(original, [0] * len(original), [groups], draws,
                                 random.Random(f"W151|native-v1|tiny|{i}"))
        observed = Counter(sample)
        assert observed.keys() == exact
        max_distance = max(abs(n / draws - 1 / len(exact)) for n in observed.values())
        receipts.append({"index": i, "samples": draws, "attempts": attempts,
                         "exact_support": len(exact), "max_probability_error": max_distance})
    number = sum(r["exact_support"] for r in receipts)
    bound = sqrt(log(200 * number) / (2 * draws))
    assert all(r["max_probability_error"] <= bound for r in receipts)
    return {"simultaneous_hoeffding_bound": bound, "fixtures": receipts}


if __name__ == "__main__":
    print(replay_native())
