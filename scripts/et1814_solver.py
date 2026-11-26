"""One worker, exact deck decisions and position-only proof export."""
from ctypes import CDLL, POINTER, c_double, c_int, c_ubyte, c_uint64, c_void_p
from functools import cache
from itertools import chain
from time import process_time

from et1814_data import BINARY, HARD, K, N, SHORT, started, pulls

CODES = ("INFEASIBLE", "FEASIBLE", "CAPPED")
METHODS = {1: "endpoint reachability", 2: "consecutive return path",
           3: "common-reset pure-advance adjacency", 4: "exact exhaustive search",
           5: "exact short-window search"}


@cache
def library():
    lib = CDLL(str(BINARY))
    lib.et_rule.argtypes = c_int, c_int, POINTER(c_ubyte)
    lib.et_rule.restype = c_void_p
    lib.et_free.argtypes = (c_void_p,)
    lib.et_free.restype = None
    lib.et_decide.argtypes = (
        c_void_p, c_int, c_int, POINTER(c_int), POINTER(c_int), c_int, c_double, c_double,
        c_int, POINTER(c_int), POINTER(c_uint64), POINTER(c_int), POINTER(c_int),
        POINTER(c_int), POINTER(c_int))
    lib.et_decide.restype = c_int
    return lib


class Rule:
    def __init__(self, rule, n, adjacent):
        self.lib = library()
        self.ptr = self.lib.et_rule(n, adjacent, (c_ubyte * (n * n))(*chain.from_iterable(pulls(rule, n))))
        if not self.ptr:
            raise ValueError(f"Invalid move table for {rule} at {n} cards")

    def close(self):
        if self.ptr:
            self.lib.et_free(self.ptr)
            self.ptr = None


@cache
def native(rule, n, adjacent):
    return Rule(rule, n, adjacent)


def check(cipher, rule, tier, budget, *, limit=HARD, n=N, k=K, adjacent=False,
          witness=False, known=None, filters=True):
    if known is not None and not witness:
        raise ValueError("Supplied keys are only for practice replay")
    if tier not in ("A", "B"):
        raise ValueError(tier)
    lengths = list(map(len, cipher))
    scopes = 1 if tier == "B" else len(cipher)
    proof, work = (c_int * 6)(), (c_uint64 * 3)()
    sequence = (c_int * sum(lengths))() if witness else None
    resets = (c_int * (n * scopes))() if witness else None
    readers, starts = None, None
    if known is not None:
        bank, start_tables = known
        assert len(bank) == k and len(start_tables) == scopes
        readers = (c_int * k)(*bank)
        starts = (c_int * (n * scopes))(*chain.from_iterable(start_tables))
    handle = native(rule, n, adjacent)
    start = process_time()
    code = handle.lib.et_decide(
        handle.ptr, k, len(cipher), (c_int * len(cipher))(*lengths),
        (c_int * sum(lengths))(*chain.from_iterable(cipher)), tier == "B", budget,
        started() + limit, filters, proof, work, sequence, resets, readers, starts)
    cpu = process_time() - start
    if not 0 <= code < len(CODES):
        raise ValueError(f"Invalid native decision {code} for {rule}/{tier}")
    result = dict(verdict=CODES[code], cpu_seconds=round(cpu, 6),
                  search_nodes=work[0], farthest_nodes=work[1], merged_nodes=work[2])
    if code == 0:
        result["proof"] = METHODS[proof[0]]
        if proof[0] in (1, 3):
            result["positions"] = [[proof[1], proof[2]], [proof[3], proof[4]]]
        elif proof[0] == 2:
            result["positions"] = [[proof[1], j] for j in range(proof[2], proof[4] + 1)]
        elif proof[0] == 5:
            a, t, b, u, v = proof[1:]
            result["positions"] = [[a, j] for j in range(t, u + 1)]
            if a != b:
                result["positions"].extend([b, j] for j in range(t, v + 1))
    if witness and code == 1:
        offset = 0
        paths = []
        for length in lengths:
            paths.append(sequence[offset:offset + length])
            offset += length
        start_tables = [resets[j * n:(j + 1) * n] for j in range(scopes)]
        result["witness"] = paths, start_tables * (len(cipher) if tier == "B" else 1)
    return result


def record_positions(positions):
    return [[SHORT[b], t + 1] for b, t in sorted(map(tuple, positions))]
