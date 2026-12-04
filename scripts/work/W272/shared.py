"""Bounded common-reset proofs and monotone inheritance across horizons."""

import ctypes
from collections import Counter
from functools import lru_cache

from fixtures import BULK, reencrypt
from engine import flatten
from forecast import summarize_memberships
import oracle

BASE_CAP = 1_000_000
ALTERNATIVE_CAP = 250_000


@lru_cache(maxsize=1)
def native():
    query = ctypes.CDLL(str(BULK / "shared.so")).continue_shared
    query.argtypes = [ctypes.c_char_p] * 7 + [ctypes.POINTER(ctypes.c_int)] + [ctypes.c_int] * 10
    query.restype = ctypes.c_int
    return query


class SharedQueries:
    def __init__(self, cribs, prefix, following, setting, size, readers):
        self.cribs = cribs
        self.prefix = prefix
        self.following = following
        self.setting = setting
        self.size = size
        self.readers = readers
        self.panels = len(cribs)
        self.width = len(prefix[0])
        self.held = len(following[0])
        self.args = flatten(cribs), flatten(prefix), flatten(following), bytes(setting)
        self.stats = Counter()

    def replay(self, deck, plaintext, banned):
        assert sorted(deck) == list(range(self.size))
        for crib, row, given, extra in zip(self.cribs, plaintext, self.prefix, self.following):
            assert len(row) == self.held
            assert reencrypt(list(crib) + row, deck, self.setting) == given + extra
        assert banned[0] < 0 or plaintext[banned[0]][banned[1]] != banned[2]
        self.stats["physical_witnesses_replayed"] += 1
        return {"deck": deck, "plaintext": plaintext}

    def route(self, banned, hint, cap, route):
        deck = ctypes.create_string_buffer(self.size)
        text = ctypes.create_string_buffer(self.panels * self.held)
        states = ctypes.c_int()
        status = native()(*self.args, bytes(hint) if hint is not None else None, deck, text, ctypes.byref(states),
                          self.size, self.readers, self.panels, self.width, self.held, *banned, cap, route)
        self.stats[f"route{route}_queries"] += 1
        self.stats[f"route{route}_nodes"] += states.value
        if status == 1:
            plaintext = [list(text.raw[i:i + self.held]) for i in range(0, len(text.raw), self.held)]
            return status, self.replay(list(deck.raw), plaintext, banned)
        if status == -1:
            self.stats[f"route{route}_caps"] += 1
        return status, None

    def query(self, banned=(-1, -1, -1), hint=None):
        baseline = banned[0] < 0
        cap = BASE_CAP if baseline else ALTERNATIVE_CAP
        if baseline and hint is not None:
            rows = [oracle.decode_toy(crib, wire, self.setting, hint, self.readers)
                    for crib, wire in zip(self.cribs, self.following)]
            if all(len(row) == self.held for row in rows):
                self.stats["prior_decks_extended"] += 1
                return "feasible", self.replay(hint, rows, banned)
        first, witness = self.route(banned, hint, cap, 0)
        if first == 1:
            return "feasible", witness
        second, witness = self.route(banned, hint, cap, 1)
        if second == 1:
            assert first == -1
            return "feasible", witness
        if first == second == 0:
            self.stats["double_exhaustions"] += 1
            return "infeasible", None
        self.stats["unresolved_queries"] += 1
        return "unknown", None

    def certificate(self, prior):
        if prior is not None and prior["state"] == "infeasible":
            return {"state": "infeasible", "stats": {"inherited_exclusions": 1}}
        rows = [[None] * self.held for _ in range(self.panels)]
        hint = None
        if prior is not None:
            if "physical_witness" in prior:
                hint = prior["physical_witness"]["deck"]
            for i, old in enumerate(prior.get("rows", ())):
                rows[i][:len(old)] = old
            self.stats["inherited_cells"] = sum(letter is not None for row in rows for letter in row)
        state, key = self.query(hint=hint)
        if state == "infeasible":
            return {"state": state, "stats": self.stats}
        if state == "unknown":
            return {"state": state, "stats": self.stats, "rows": rows}
        known = key["plaintext"]
        ambiguous, unknown = set(), set()
        for panel, row in enumerate(known):
            for cell, p in enumerate(row):
                if rows[panel][cell] is not None:
                    assert rows[panel][cell] == p and (panel, cell) not in ambiguous
                    continue
                if (panel, cell) in ambiguous:
                    continue
                alternate, witness = self.query((panel, cell, p), key["deck"])
                if alternate == "infeasible":
                    rows[panel][cell] = p
                elif alternate == "unknown":
                    unknown.add((panel, cell))
                else:
                    alternative = witness["plaintext"]
                    for j, (reference, changed) in enumerate(zip(known, alternative)):
                        for k, (old, new) in enumerate(zip(reference, changed)):
                            if old != new:
                                assert rows[j][k] is None
                                ambiguous.add((j, k))
        return {
            "state": state, "stats": self.stats, "physical_witness": key, "rows": rows,
            "ambiguous_cells": len(ambiguous), "unknown_cells": len(unknown - ambiguous),
        }


def shared_forecast(bank, wire, following, menu, fits, size, readers, prior=None):
    prior_records = {(row["member"], row["schedule_index"]): row for row in (prior or {}).get("memberships", ())}
    memberships = []
    for member, settings in enumerate(fits):
        for index in settings:
            query = SharedQueries(bank[member], wire, following, menu[index], size, readers)
            row = query.certificate(prior_records.get((member, index)))
            memberships.append({**row, "member": member, "schedule_index": index})
    return {"memberships": memberships,
            "forecast": summarize_memberships(memberships, (len(wire), len(following[0])))}
