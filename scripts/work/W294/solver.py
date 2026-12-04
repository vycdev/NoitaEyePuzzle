"""Batch continuation, literal witnesses, and bank-wide consensus."""

import ctypes
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BULK = ROOT / "generated/work_W294"
RESULT = ROOT / "results/work/W294"
NOTE = ROOT / "notes/work/WORK_W294.md"
BANK = BULK / "bank.sealed.json.gz"
sys.path.insert(0, str(ROOT / "scripts/work/W272"))

import fixtures
import engine
import fast
import shared
import oracle
from run import consensus

for module in (engine, fast, shared):
    module.BULK = BULK


@lru_cache(maxsize=1)
def native():
    query = ctypes.CDLL(str(BULK / "batch.so")).continue_batch
    query.argtypes = [ctypes.c_char_p] * 9 + [ctypes.POINTER(ctypes.c_int)] + [ctypes.c_int] * 7
    query.restype = ctypes.c_int
    return query


class BatchQueries:
    def __init__(self, cribs, prefix, following, setting, size, readers, future=False):
        self.cribs = cribs
        self.prefix = prefix
        self.following = following
        self.setting = setting
        self.size = size
        self.readers = readers
        self.future = future
        self.lengths = [len(row) for row in following]
        self.args = engine.flatten(cribs), engine.flatten(prefix), engine.flatten(following), bytes(setting)
        self.stats = Counter()

    def replay(self, deck, rows, reference):
        assert sorted(deck) == list(range(self.size))
        assert [len(row) for row in rows] == self.lengths
        for crib, row, given, held in zip(self.cribs, rows, self.prefix, self.following):
            assert fixtures.reencrypt(list(crib) + row, deck, self.setting) == given + held
        if reference is not None:
            assert any(old != 255 and old != p for old, p in zip(reference, engine.flatten(rows)))
        self.stats["physical_witnesses_replayed"] += 1
        self.stats["replayed_cells"] += sum(self.lengths) + len(self.prefix) * len(self.prefix[0])
        return {"deck": deck, "plaintext": rows}

    def route(self, reference, hint, cap, route):
        key = ctypes.create_string_buffer(self.size)
        text = ctypes.create_string_buffer(sum(self.lengths))
        nodes = ctypes.c_int()
        status = native()(*self.args, reference, bytes(hint) if hint is not None else None, bytes(self.lengths),
                          key, text, ctypes.byref(nodes), self.size, self.readers, len(self.cribs),
                          len(self.prefix[0]), cap, route, self.future)
        self.stats[f"route{route}_queries"] += 1
        self.stats[f"route{route}_nodes"] += nodes.value
        if status == 1:
            cursor, rows = 0, []
            for length in self.lengths:
                rows.append(list(text.raw[cursor:cursor + length]))
                cursor += length
            return status, self.replay(list(key.raw), rows, reference)
        if status == -1:
            self.stats[f"route{route}_caps"] += 1
        return status, None

    def query(self, reference=None, hint=None):
        if reference is None and hint is not None:
            rows = [oracle.decode_toy(crib, wire, self.setting, hint, self.readers)
                    for crib, wire in zip(self.cribs, self.following)]
            if [len(row) for row in rows] == self.lengths:
                self.stats["prior_decks_extended"] += 1
                return "feasible", self.replay(hint, rows, reference)
        cap = shared.BASE_CAP if reference is None else shared.ALTERNATIVE_CAP
        first, witness = self.route(reference, hint, cap, 0)
        if first == 1:
            return "feasible", witness
        second, witness = self.route(reference, hint, cap, 1)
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
        rows = [[None] * length for length in self.lengths]
        hint = None
        if prior is not None:
            if "physical_witness" in prior:
                hint = prior["physical_witness"]["deck"]
            for row, old in zip(rows, prior.get("rows", ())):
                row[:len(old)] = old
            self.stats["inherited_cells"] = sum(p is not None for row in rows for p in row)
        state, key = self.query(hint=hint)
        if state == "infeasible":
            return {"state": state, "stats": self.stats}
        if state == "unknown":
            return {"state": state, "stats": self.stats, "rows": rows}
        known = key["plaintext"]
        pending = {(panel, j) for panel, row in enumerate(rows) for j, p in enumerate(row) if p is None}
        assert all(p is None or known[i][j] == p for i, row in enumerate(rows) for j, p in enumerate(row))
        ambiguous, alternatives = set(), []
        while pending:
            reference = bytes(p if (i, j) in pending else 255 for i, row in enumerate(known) for j, p in enumerate(row))
            self.stats["disjunctions"] += 1
            self.stats["target_cells_queried"] += len(pending)
            self.stats["largest_disjunction"] = max(self.stats["largest_disjunction"], len(pending))
            status, witness = self.query(reference, key["deck"])
            if status == "unknown":
                break
            if status == "infeasible":
                self.stats["cells_certified_together"] += len(pending)
                for i, j in pending:
                    rows[i][j] = known[i][j]
                pending.clear()
                break
            changed = {(i, j) for i, row in enumerate(witness["plaintext"]) for j, p in enumerate(row)
                       if p != known[i][j]}
            assert pending & changed and all(rows[i][j] is None for i, j in changed)
            self.stats["largest_witness_change"] = max(self.stats["largest_witness_change"], len(changed & pending))
            ambiguous.update(changed)
            pending.difference_update(changed)
            alternatives.append(witness["deck"])
        return {"state": state, "stats": self.stats, "physical_witness": key, "rows": rows,
                "ambiguous_cells": len(ambiguous), "unknown_cells": len(pending), "alternative_decks": alternatives}


def whole_bank(memberships, lengths):
    live = [row for row in memberships if row["state"] != "infeasible"]
    blanks = [[None] * length for length in lengths]
    if not any(row["state"] == "feasible" for row in live):
        return blanks
    votes = [row.get("rows", blanks) for row in live]
    return [consensus([[vote[panel]] for vote in votes], length, 1)[0] for panel, length in enumerate(lengths)]


def shared_forecast(bank, prefix, following, menu, fits, size, readers, prior=None, legacy=False, future=False):
    earlier = {(row["member"], row["schedule_index"]): row for row in (prior or {}).get("memberships", ())}
    memberships = []
    for member, settings in enumerate(fits):
        for index in settings:
            args = bank[member], prefix, following, menu[index], size, readers
            query = shared.SharedQueries(*args) if legacy else BatchQueries(*args, future=future)
            row = query.certificate(earlier.get((member, index)))
            memberships.append({**row, "member": member, "schedule_index": index})
    return {"memberships": memberships, "forecast": whole_bank(memberships, list(map(len, following)))}


def separate_forecast(bank, wire, following, menu, fits, queries):
    """Keep W272's separate-panel proofs and visit every baseline setting."""
    panels, width = len(wire), len(following[0])
    canonical = [fast.normalized_wire(first, held) for first, held in zip(wire, following)]
    panel_order = sorted(range(panels), key=lambda i: (-sum(g in canonical[i][0] for g in canonical[i][1]), i))
    all_cells = {(i, j) for i in range(panels) for j in range(width)}
    ambiguous, unknown = set(), set()
    reference, results = None, []
    before = queries.stats.copy()
    for member, indices in enumerate(fits):
        for index in indices:
            args = [(bytes(crib), *parts, bytes(menu[index])) for crib, parts in zip(bank[member], canonical)]
            tails, uncertain = [None] * panels, False
            state = "feasible"
            for panel in panel_order:
                status, tail = queries.baseline(*args[panel])
                if status == "infeasible":
                    state = "infeasible"
                    break
                uncertain |= status == "unknown"
                tails[panel] = tail
            if state != "infeasible" and uncertain:
                state = "unknown"
                unknown.update(all_cells)
            results.append({"member": member, "schedule_index": index, "state": state})
            if state != "feasible":
                continue
            if reference is None:
                reference = tails
            if all_cells <= ambiguous | unknown:
                continue
            ambiguous.update((i, j) for i, j in all_cells - ambiguous if tails[i][j] != reference[i][j])
            for panel, cell in sorted(all_cells - ambiguous - unknown):
                if (panel, cell) in ambiguous:
                    continue
                status, tail = queries.query(*args[panel], (cell, reference[panel][cell]))
                if status == "unknown":
                    unknown.add((panel, cell))
                elif status == "feasible":
                    ambiguous.update((panel, j) for j in range(width) if tail[j] != reference[panel][j])
    rows = [[None] * width for _ in range(panels)]
    if reference is not None:
        for i, j in all_cells - ambiguous - unknown:
            rows[i][j] = reference[i][j]
    assert len(results) == sum(map(len, fits))
    return {"memberships": results, "forecast": rows, "unexamined": 0, "work": queries.stats - before,
            "unknown_cells": len(unknown - ambiguous), "ambiguous_cells": len(ambiguous)}
