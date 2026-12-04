"""Certify separate-reset consensus without proving irrelevant settings."""

import ctypes
from collections import Counter
from functools import lru_cache

from fixtures import BULK, reencrypt
from engine import flatten
from exact import NODE_CAP


@lru_cache(maxsize=1)
def library():
    native = ctypes.CDLL(str(BULK / "fast.so"))
    native.audit_bindings.argtypes = [ctypes.c_char_p] * 3 + [ctypes.POINTER(ctypes.c_int)] + [ctypes.c_int] * 6
    native.audit_bindings.restype = ctypes.c_int
    native.continue_one.argtypes = ([ctypes.c_char_p] * 6 + [ctypes.POINTER(ctypes.c_int)] + [ctypes.c_int] * 8)
    native.continue_one.restype = ctypes.c_int
    return native


def physical_bindings(bank, wire, menu, fits, size, readers):
    args = b"".join(flatten(opening) for opening in bank), flatten(wire), flatten(menu)
    counts = {}
    for separate, mode in enumerate(("shared", "separate")):
        pairs = [value for member, settings in enumerate(fits[mode])
                 for setting in settings for value in (member, setting)]
        n = len(pairs) // 2
        buffer = (ctypes.c_int * len(pairs))(*pairs)
        checked = library().audit_bindings(*args, buffer, n, size, readers, len(wire), len(wire[0]), separate)
        assert checked == n
        counts[f"{mode}_memberships"] = n
    counts["separate_decks_replayed"] = counts["separate_memberships"] * len(wire)
    return counts


def normalized_wire(first, held):
    canonical = {}
    marks = [canonical.setdefault(glyph, len(canonical)) for glyph in first + held]
    return bytes(marks[:len(first)]), bytes(marks[len(first):])


class FastQueries:
    def __init__(self, size, readers):
        self.size = size
        self.readers = readers
        self.stats = Counter()
        self.baseline = lru_cache(maxsize=32768)(self.query)

    def route(self, crib, first, held, setting, banned, route):
        deck, decoded = ctypes.create_string_buffer(self.size), ctypes.create_string_buffer(len(held))
        nodes = ctypes.c_int()
        status = library().continue_one(crib, first, held, setting, deck, decoded, ctypes.byref(nodes),
                                        self.size, self.readers, len(first), len(held), *banned, NODE_CAP, route)
        self.stats[f"route{route}_queries"] += 1
        self.stats[f"route{route}_nodes"] += nodes.value
        if status == 1:
            assert sorted(deck.raw) == list(range(self.size))
            assert reencrypt(crib + decoded.raw, list(deck.raw), tuple(setting)) == list(first + held)
            assert banned[0] < 0 or decoded.raw[banned[0]] != banned[1]
            self.stats["physical_witnesses_replayed"] += 1
            return status, decoded.raw
        if status == -1:
            self.stats[f"route{route}_caps"] += 1
        return status, None

    def query(self, crib, first, held, setting, banned=(-1, -1)):
        first_state, row = self.route(crib, first, held, setting, banned, 0)
        if first_state == 1:
            return "feasible", row
        second_state, row = self.route(crib, first, held, setting, banned, 1)
        if second_state == 1:
            assert first_state == -1
            return "feasible", row
        if first_state == second_state == 0:
            self.stats["double_exhaustions"] += 1
            return "infeasible", None
        self.stats["unresolved_queries"] += 1
        return "unknown", None


def separate_forecast(bank, wire, following, menu, fits, queries):
    panels, width = len(wire), len(following[0])
    width_cases = tuple(normalized_wire(first, held) for first, held in zip(wire, following))
    panel_order = sorted(range(panels), key=lambda i: (
        -sum(glyph in width_cases[i][0] for glyph in width_cases[i][1]), i
    ))
    all_settings = sum(map(len, fits))
    all_cells = {(panel, cell) for panel in range(panels) for cell in range(width)}
    ambiguous, unknown = set(), set()
    reference, results = None, []
    start_stats = queries.stats.copy()
    for member, indices in enumerate(fits):
        for index in indices:
            if reference is not None and all_cells <= ambiguous | unknown:
                break
            args = [(bytes(crib), *wire_parts, bytes(menu[index]))
                    for crib, wire_parts in zip(bank[member], width_cases)]
            rows, uncertain = [None] * panels, False
            state = "feasible"
            for panel in panel_order:
                status, tail = queries.baseline(*args[panel])
                if status == "infeasible":
                    state = "infeasible"
                    break
                uncertain |= status == "unknown"
                rows[panel] = tail
            if state != "infeasible" and uncertain:
                state = "unknown"
                unknown.update(all_cells)
            results.append({"member": member, "schedule_index": index, "state": state})
            if state != "feasible":
                continue
            if reference is None:
                reference = rows
            for panel, cell in all_cells - ambiguous:
                if rows[panel][cell] != reference[panel][cell]:
                    ambiguous.add((panel, cell))
            for panel, cell in sorted(all_cells - ambiguous - unknown):
                if (panel, cell) in ambiguous:
                    continue
                status, tail = queries.query(*args[panel], (cell, reference[panel][cell]))
                if status == "unknown":
                    unknown.add((panel, cell))
                elif status == "feasible":
                    ambiguous.update((panel, i) for i in range(width) if tail[i] != reference[panel][i])
        if reference is not None and all_cells <= ambiguous | unknown:
            break
    rows = [[None] * width for _ in range(panels)]
    if reference is not None:
        for panel, cell in all_cells - ambiguous - unknown:
            rows[panel][cell] = reference[panel][cell]
    return {
        "memberships": results, "forecast": rows, "unexamined": all_settings - len(results),
        "ambiguous_cells": len(ambiguous), "unknown_cells": len(unknown - ambiguous),
        "work": queries.stats - start_stats,
    }
