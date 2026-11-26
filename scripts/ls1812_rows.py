"""One-free-row oracle with inferred reset names and forced suffix letters."""

import ctypes
from itertools import accumulate, chain
import subprocess
from time import process_time

import numpy as np

from ft1578_runtime import ROOT
from rg1797_rows import CAP, constraints


def build(path):
    subprocess.run(["clang++", "-O3", "-std=c++17", "-Wall", "-Wextra", "-dynamiclib",
                    str(ROOT / "scripts/ls1812_rows.cpp"), "-o", str(path)],
                   check=True, timeout=120)


class RowList:
    def __init__(self, library):
        self.call = ctypes.CDLL(str(library)).ls1812_rows
        ints = np.ctypeslib.ndpointer(np.intc, flags="C_CONTIGUOUS")
        octets = np.ctypeslib.ndpointer(np.uint8, flags="C_CONTIGUOUS")
        self.call.argtypes = [*([ctypes.c_int] * 6), *([ints] * 6), octets, ints, ints,
                              ctypes.c_int, ctypes.c_bool, ctypes.c_double, ints,
                              ctypes.POINTER(ctypes.c_int)]
        self.call.restype = ctypes.c_int

    def list(self, packet, rows, target, *, hidden=True, seconds=45, limit=CAP):
        started = process_time()
        n, a = packet["n"], packet["a"]
        problem = constraints(packet, {x: row for x, row in enumerate(rows) if x != target}, target)
        beginnings = list(accumulate(map(len, packet["crib"]), initial=0))
        cuts = []
        for begin, body in zip(beginnings, packet["crib"]):
            cutoff = next((i for i, x in enumerate(body) if x is None), len(body))
            assert all(x is None for x in body[cutoff:])
            cuts.append(begin + cutoff)
        inputs = (beginnings, cuts, packet["sites"],
                  list(chain.from_iterable([-1 if x is None else x for x in body]
                                           for body in packet["crib"])),
                  list(chain.from_iterable(packet["ciphertext"])), rows)
        inputs = [np.asarray(array, dtype=np.intc) for array in inputs]
        output = np.empty((limit, n), dtype=np.intc)
        tried = ctypes.c_int()
        count = 0
        if not problem.detail["anchor_conflicts"]:
            count = self.call(n, a, target, len(cuts), problem.width, limit, *inputs, problem.allowed,
                              problem.states, problem.terms, len(problem.terms), hidden, seconds,
                              output, ctypes.byref(tried))
        if count < -2 or count == -1:
            raise ValueError(count)
        values = output[:count].tolist() if 0 <= count <= limit else None
        return values, dict(status="TIME_CAP" if count == -2 else "TRUNCATED" if values is None else "COMPLETE",
                            count=len(values) if values is not None else None, tested=tried.value,
                            anchor_conflicts=problem.detail["anchor_conflicts"],
                            cpu_seconds=round(process_time() - started, 6))
