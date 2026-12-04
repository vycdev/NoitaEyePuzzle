"""One-body side-stack queries and batched separate-reset bank consensus."""

import ctypes
from collections import Counter
from functools import lru_cache

from solver import BULK, fixtures
from fast import normalized_wire
from exact import NODE_CAP


@lru_cache(maxsize=1)
def native():
    query = ctypes.CDLL(str(BULK / "separate.so")).continue_sides
    query.argtypes = [ctypes.c_char_p] * 7 + [ctypes.POINTER(ctypes.c_int)] + [ctypes.c_int] * 6
    query.restype = ctypes.c_int
    return query


class SideQueries:
    def __init__(self, size, readers):
        self.size, self.readers = size, readers
        self.stats = Counter()
        self.baseline = lru_cache(maxsize=262144)(self.query)
        self.disagreement = lru_cache(maxsize=262144)(self.query)

    def route(self, crib, first, held, setting, reference, route):
        deck = ctypes.create_string_buffer(self.size)
        decoded = ctypes.create_string_buffer(len(held))
        work = ctypes.c_int()
        status = native()(crib, first, held, setting, reference, deck, decoded, ctypes.byref(work),
                          self.size, self.readers, len(first), len(held), NODE_CAP, route)
        self.stats[f"route{route}_queries"] += 1
        self.stats[f"route{route}_nodes"] += work.value
        if status == 1:
            assert sorted(deck.raw) == list(range(self.size))
            assert fixtures.reencrypt(crib + decoded.raw, list(deck.raw), tuple(setting)) == list(first + held)
            assert reference is None or any(p != 255 and p != q for p, q in zip(reference, decoded.raw))
            self.stats["physical_witnesses_replayed"] += 1
            return status, decoded.raw
        if status == -1:
            self.stats[f"route{route}_caps"] += 1
        return status, None

    def query(self, crib, first, held, setting, reference=None):
        args = crib, first, held, setting, reference
        first_status, tail = self.route(*args, 0)
        if first_status == 1:
            return "feasible", tail
        second, tail = self.route(*args, 1)
        if second == 1:
            assert first_status == -1
            return "feasible", tail
        if first_status == second == 0:
            self.stats["double_exhaustions"] += 1
            return "infeasible", None
        self.stats["unresolved_queries"] += 1
        return "unknown", None


def side_forecast(bank, wire, following, menu, fits, queries):
    panels, width = len(wire), len(following[0])
    canonical = [normalized_wire(first, held) for first, held in zip(wire, following)]
    order = sorted(range(panels), key=lambda i: (-sum(g in canonical[i][0] for g in canonical[i][1]), i))
    cells = [set(range(width)) for _ in wire]
    ambiguous, unknown = [set() for _ in wire], [set() for _ in wire]
    reference, results = None, []
    before = queries.stats.copy()
    for member, indices in enumerate(fits):
        for index in indices:
            args = [(bytes(crib), *parts, bytes(menu[index])) for crib, parts in zip(bank[member], canonical)]
            tails, uncertain = [None] * panels, False
            state = "feasible"
            for panel in order:
                status, tail = queries.baseline(*args[panel])
                if status == "infeasible":
                    state = "infeasible"
                    break
                uncertain |= status == "unknown"
                tails[panel] = tail
            if state != "infeasible" and uncertain:
                state = "unknown"
                for unresolved in unknown:
                    unresolved.update(range(width))
            results.append({"member": member, "schedule_index": index, "state": state})
            if state != "feasible":
                continue
            if reference is None:
                reference = tails
            for panel, (all_cells, ref, tail) in enumerate(zip(cells, reference, tails)):
                changed, unresolved = ambiguous[panel], unknown[panel]
                changed.update(j for j in all_cells - changed if tail[j] != ref[j])
                targets = all_cells - changed - unresolved
                while targets:
                    wanted = bytes(p if j in targets else 255 for j, p in enumerate(ref))
                    status, alternative = queries.disagreement(*args[panel], wanted)
                    if status == "unknown":
                        unresolved.update(targets)
                        break
                    if status == "infeasible":
                        break
                    updated = {j for j, p in enumerate(alternative) if p != ref[j]}
                    assert targets & updated
                    changed.update(updated)
                    targets.difference_update(updated)
    rows = [[None] * width for _ in wire]
    if reference is not None:
        for panel, all_cells in enumerate(cells):
            for cell in all_cells - ambiguous[panel] - unknown[panel]:
                rows[panel][cell] = reference[panel][cell]
    return {"memberships": results, "forecast": rows, "unexamined": 0,
            "ambiguous_cells": sum(map(len, ambiguous)),
            "unknown_cells": sum(len(a - b) for a, b in zip(unknown, ambiguous)), "work": queries.stats - before}
