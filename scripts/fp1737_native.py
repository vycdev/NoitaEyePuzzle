"""Bind the native 83-card kernels without changing v4's proposal or menu code."""

import ctypes
from functools import lru_cache
from itertools import chain
import json
import os
from pathlib import Path

import numpy as np

from fp1737_checks import WORK


class Kernels:
    def __init__(self):
        binary = ctypes.CDLL(str(WORK / "kernels.dylib"))
        floats = np.ctypeslib.ndpointer(np.float64, flags="C_CONTIGUOUS")
        ints = np.ctypeslib.ndpointer(np.intc, flags="C_CONTIGUOUS")
        self.project = binary.fp1737_sinkhorn
        self.project.argtypes = [floats, ctypes.c_void_p, ctypes.c_int, floats]
        self.project.restype = None
        self.joint = binary.fp1737_joint
        self.joint.argtypes = [ints, ctypes.c_int, ints, ints, ints, ints, ints, ints,
                               floats, floats, floats, floats, ctypes.c_bool]
        self.joint.restype = ctypes.c_double
        self.up = binary.fp1737_upward
        self.up.argtypes = [ctypes.c_int, ints, ints, ints, floats, floats, floats, floats]
        self.up.restype = None
        self.counts = binary.fp1737_tree_counts
        self.counts.argtypes = [ctypes.c_int, ints, ints, ints, ints,
                                floats, floats, floats, floats, floats, floats]
        self.counts.restype = None
        self.rank = binary.fp1737_rank
        self.rank.argtypes = [ctypes.c_int, ctypes.c_int, ints, ctypes.c_int, floats,
                              ctypes.c_int, ints, ctypes.POINTER(ctypes.c_int)]
        self.rank.restype = ctypes.c_int
        self.pretty = binary.fp1737_pretty
        self.pretty.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_void_p]
        self.pretty.restype = ctypes.c_size_t

    def encode(self, row):
        data = json.dumps(row, separators=(",", ":"), sort_keys=True, allow_nan=False).encode("ascii")
        size = self.pretty(data, len(data), None)
        output = ctypes.create_string_buffer(size)
        assert self.pretty(data, len(data), output) == size
        return output.raw

    def write(self, path, row):
        path = Path(path)
        tmp = path.with_suffix(path.suffix + ".tmp")
        data = self.encode(row)
        with tmp.open("wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        tmp.replace(path)

    def sinkhorn(self, values, mask=None, iterations=12):
        values = np.ascontiguousarray(values, dtype=np.float64)
        out = np.empty_like(values)
        if mask is not None:
            mask = np.ascontiguousarray(mask, dtype=np.float64)
        self.project(values, mask.ctypes.data if mask is not None else None, iterations, out)
        return out


def fixed_data(packet, readers, unknown):
    fixed = np.full((27, 83), -1, dtype=np.intc)
    inverse = fixed.copy()
    for x, row in ({0: list(range(83))} | packet["fixed_actions"]).items():
        fixed[x] = (np.asarray(row) + 1) % 83
        inverse[x] = np.argsort(fixed[x])
    return (ints(map(len, packet["crib"])), len(packet["crib"]),
            ints(chain.from_iterable(packet["crib"])),
            ints(chain.from_iterable(packet["ciphertext"])), ints(readers),
            fixed, inverse, ints(int(x in unknown) for x in range(27)))


def ints(values):
    return np.fromiter(values, dtype=np.intc)


def tree_data(nodes):
    offsets, labels, children = [0], [], []
    for node in nodes:
        for x, child in node.children.items():
            labels.append(x)
            children.append(child)
        offsets.append(len(children))
    return len(nodes), ints(offsets), ints(labels), ints(children)


def install():
    import ft1578_runtime
    import ms1705_worker
    import ji1728_continue
    import ji1728_joint
    import wt1694_solver

    kernels = Kernels()
    archived = wt1694_solver.archived_functions
    rank_init = wt1694_solver.NativeRanking.__init__
    original_up = ji1728_joint.upward
    original_counts = ji1728_joint.move_counts
    tree_key = None
    edges = None

    def tree(nodes):
        nonlocal tree_key, edges
        if nodes is not tree_key:
            tree_key, edges = nodes, tree_data(nodes)
        return edges

    def upward(nodes, emissions, moves):
        if moves.shape != (27, 83, 83):
            return original_up(nodes, emissions, moves)
        below, through = np.empty_like(emissions), np.empty_like(emissions)
        kernels.up(*tree(nodes), emissions, np.ascontiguousarray(moves), below, through)
        return below, through

    @lru_cache(maxsize=1)
    def used(unknown):
        return ints(int(i in unknown) for i in range(27))

    def counts(nodes, below, through, moves, names, unknown):
        if moves.shape != (27, 83, 83):
            return original_counts(nodes, below, through, moves, names, unknown)
        tally = np.zeros((27, 83, 83))
        outside = np.empty_like(below)
        kernels.counts(*tree(nodes), used(frozenset(unknown)), below, through,
                       np.ascontiguousarray(moves), np.ascontiguousarray(names), outside, tally)
        return tally

    def replace(file, names, scope):
        archived(file, names, scope)
        if file == "rx1254_soft.py" and "sinkhorn" in names:
            base = scope["sinkhorn"]

            def project(values, mask=None, iterations=12):
                if values.shape != (83, 83):
                    return base(values, mask, iterations)
                return kernels.sinkhorn(values, mask, iterations)

            scope["sinkhorn"] = project
        if file == "nh1266_soft.py" and "joint_step" in names:
            original = scope["joint_step"]
            old_packet = old_unknown = args = None

            def joint_step(packet, moves, reset, unknown, check):
                nonlocal old_packet, old_unknown, args
                if moves.shape != (27, 83, 83):
                    return original(packet, moves, reset, unknown, check)
                if packet is not old_packet or unknown is not old_unknown:
                    args = fixed_data(packet, scope["model_banks"](83, 27), unknown)
                    old_packet, old_unknown = packet, unknown
                # Frozen fixed-iteration callers use a no-op callback. The time-capped
                # legacy archive restart keeps its original function and callbacks.
                if "joint_relax" in scope:
                    return original(packet, moves, reset, unknown, check)
                counts = np.zeros((27, 83, 83))
                names = np.zeros((83, 83))
                loss = kernels.joint(*args, np.ascontiguousarray(moves), np.ascontiguousarray(reset),
                                     counts, names, False)
                return counts, names, loss, len(args[2])

            scope["joint_step"] = joint_step

    def init_ranker(self):
        rank_init(self)
        original_rank = self.rank

        def rank(n, letter, readers, reader_count, probs, limit, mode, seed, truth, output, count):
            if n == 83 and mode == 0 and limit > 0:
                return kernels.rank(n, letter, readers, reader_count, probs, limit, output, count)
            return original_rank(n, letter, readers, reader_count, probs, limit, mode, seed, truth,
                                 output, count)

        self.rank = rank

    ft1578_runtime.write = ms1705_worker.write = ji1728_continue.write = kernels.write
    wt1694_solver.archived_functions = replace
    wt1694_solver.NativeRanking.__init__ = init_ranker
    ji1728_joint.upward = ji1728_continue.upward = upward
    ji1728_joint.move_counts = ji1728_continue.move_counts = counts
