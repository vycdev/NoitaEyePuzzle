"""Admissible bounds on the selector's minimum reopened-body five-gram mean."""

import ctypes as ct
from itertools import islice
from pathlib import Path

import numpy as np

from fm1577_common import awake
from ps1690_stream import BATCH, check_time
from sr1652_rule import suffix_scores

FLOOR = -5.45718828602887
ROUNDING = 1e-8
D = ct.POINTER(ct.c_double)
LIB = Path(__file__).resolve().parents[1]/"generated/floorbound660_1701/tmp"


def opened_bodies(fixed, stock_fixed):
    return [b for b, (pair, stock) in enumerate(zip(fixed, stock_fixed, strict=True))
            if None in pair or None in stock]


def layout(packet, fixed, opened, table):
    """Maximize each unresolved gram independently over its unknown letters."""
    dense = table.reshape((27,)*5)
    known_max = {}
    ends, ceilings, reports = [], [], []
    for b, (crib, line) in enumerate(zip(packet["crib"], fixed, strict=True)):
        assert all(x is None or x == y for x, y in zip(crib, line, strict=True))
        end_flags = [b in opened and p >= 4 and x is None for p, x in enumerate(crib)]
        upper = []
        for p, scored in enumerate(end_flags):
            if not scored:
                upper.append(0.0)
                continue
            gram = tuple(line[p-4:p+1])
            if gram not in known_max:
                known_max[gram] = float(dense[tuple(slice(None) if x is None else x
                                                   for x in gram)].max())
            upper.append(known_max[gram])
        if b in opened:
            count = sum(end_flags)
            assert count
            reports.append(dict(body=b+1, letters=count, upper_bits=sum(upper)/count + ROUNDING))
        ends.extend(end_flags)
        ceilings.extend(upper)
    return bytes(ends), np.array(ceilings, dtype=np.float64), reports


def static_upper(reports):
    return min((row["upper_bits"] for row in reports), default=float("inf"))


def stock_maximum(packet, pool, opened, table, stop):
    """Rescore the complete one-row union on exactly the same opened bodies."""
    if not pool:
        return None
    options = {}
    for b in opened:
        prefix, length, tails = pool.prefixes[b], pool.lengths[b], list(pool.bodies[b])
        matrix = np.frombuffer(b"".join(prefix + tail for tail in tails),
                               dtype=np.uint8).reshape(-1, length)
        options[b] = suffix_scores(table, matrix, packet["crib"][b])
    entries = iter(pool.entries)
    maximum = -np.inf
    while batch := list(islice(entries, BATCH)):
        check_time(stop)
        ids = np.frombuffer(b"".join(batch), dtype="<u4").reshape(len(batch), len(pool.bodies))
        values = np.min([scores[ids[:, b]] for b, scores in options.items()], axis=0)
        maximum = max(maximum, float(values.max()))
    return maximum


def scan(trace, order, units, seeds, explicit, table, maxima, ends, ceilings, floor, deadline):
    call = ct.CDLL(str(LIB/"floor.dylib")).fb1701_floor
    call.argtypes = ([ct.c_int]*3 + [ct.POINTER(ct.c_int)]*2 + [ct.c_char_p]*8 +
                     [ct.c_int, ct.c_char_p, ct.c_int, D, ct.POINTER(D),
                      ct.c_char_p, D, ct.c_double, D, ct.c_double, ct.POINTER(ct.c_uint64)])
    call.restype = ct.c_int
    lex = (ct.c_int * len(order))(*order)
    maxima_c = (D * 5)(*(values.ctypes.data_as(D) for values in maxima))
    max_discarded = ct.c_double(-np.inf)
    counters = (ct.c_uint64 * 7)()
    started = awake()
    status = call(trace.n, trace.a, len(order), trace.offset_c, lex, trace.reset, trace.reader,
                  trace.stock_c, trace.pair_c, trace.cipher_c, trace.fixed_c, units, seeds[0], seeds[1],
                  explicit, -1 if explicit is None else len(explicit)//(2*trace.n),
                  table.ctypes.data_as(D), maxima_c, ends, ceilings.ctypes.data_as(D), floor,
                  ct.byref(max_discarded), deadline, counters)
    assert status in (0, 2, 3), (status, list(counters))
    return dict(status={0:"EXHAUSTED", 2:"TIME_CAP", 3:"POSSIBLE"}[status], seconds=awake()-started,
                maximum_discarded_upper_bits=None if np.isneginf(max_discarded.value) else max_discarded.value,
                nodes=counters[0], arc_branches=counters[1], rejected_emissions=counters[2],
                survivor_leaves=counters[3], score_prunes=counters[4], explicit_keys=counters[6])
