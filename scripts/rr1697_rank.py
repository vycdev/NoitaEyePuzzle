"""Preserve the archived ranking while filtering proven forbidden arc patterns."""
import ctypes

import numpy as np

from ft1578_runtime import ROOT

WORK = ROOT / "generated/rowrefute57_1697"
BINARY = WORK / "refilter.dylib"
SOURCE = WORK / "rr1697_filtered_rank.cpp"


def native_source():
    inherited = (ROOT / "scripts/wt1694_rank.cpp").read_text()
    header = (ROOT / "scripts/rr1697_filter.inc").read_text()
    edits = (
        ("struct Choice {", header + "\nstruct Choice {"),
        ("int wt1694_rank(", "int rr1697_rank("),
        ("int* output, int* count) {",
         "int* output, int* count, const int* bounds, const int* arcs, int patterns) {\n"
         "    RowRefutations refutations(n, bounds, arcs, patterns);\n"
         "    refutations.finish();"),
        ("if (is_reader[preimage]) return;",
         "if (is_reader[preimage] || refutations.excludes(size, sites, images)) return;"),
        ("if (target.order < 0) return -1;", "if (target.order < 0) return 0;"),
    )
    for old, new in edits:
        if inherited.count(old) != 1:
            raise ValueError(f"Archived ranker changed at {old}")
        inherited = inherited.replace(old, new)
    return inherited


class FilteredRanking:
    def __init__(self):
        self.function = ctypes.CDLL(str(BINARY)).rr1697_rank
        ints = np.ctypeslib.ndpointer(np.intc, flags="C_CONTIGUOUS")
        doubles = np.ctypeslib.ndpointer(np.float64, flags="C_CONTIGUOUS")
        self.function.argtypes = [ctypes.c_int, ctypes.c_int, ints, ctypes.c_int, doubles,
                                  ctypes.c_int, ctypes.c_int, ctypes.c_uint64, ints, ints,
                                  ctypes.POINTER(ctypes.c_int), ints, ints, ctypes.c_int]
        self.function.restype = ctypes.c_int

    def row(self, case, letter, probs, patterns, limit, target=None):
        n = case.n
        bounds, arcs = [0], []
        for pattern in patterns:
            arcs.extend(site * n + image for site, image in pattern)
            bounds.append(len(arcs))
        out = np.empty((limit, n), dtype=np.intc)
        count = ctypes.c_int()
        as_int = lambda data: np.asarray(data, dtype=np.intc)
        length = self.function(n, letter, as_int(case.readers), case.a,
                               np.ascontiguousarray(probs), limit, 2 if target is not None else 0,
                               1694001 + letter, as_int(target if target is not None else []),
                               out, ctypes.byref(count), as_int(bounds), as_int(arcs), len(patterns))
        assert 0 <= length <= count.value
        return (length if target is not None else out[:length].tolist()), count.value
