"""Certify unanimous withheld cells with two exact continuation routes."""

import itertools
from collections import Counter

from fixtures import TOYS, anchored, reencrypt, stream
import engine
import oracle
from exact import Continuation
from run import consensus


class AuditedContinuation(Continuation):
    def replay(self, witness, banned):
        physical = super().replay(witness, banned)
        for crib, row, prefix, following in zip(self.cribs, physical["plaintext"], self.prefix, self.following):
            assert reencrypt(list(crib) + row, physical["deck"], self.schedule) == prefix + following
        return physical


def summarize_memberships(memberships, shape):
    panels, width = shape
    blanks = [[None] * width for _ in range(panels)]
    compatible = [row for row in memberships if row["state"] != "infeasible"]
    if not any(row["state"] == "feasible" for row in compatible):
        return blanks
    return consensus([row.get("rows", blanks) for row in compatible], width, panels)


def certify(bank, wire, following, menu, fits, size, readers):
    """Use frozen training candidates and rule out only proved infeasible continuations."""
    states = {}
    shape = len(wire), len(following[0])
    for mode in engine.MODES:
        records = []
        for member, indices in enumerate(fits[mode]):
            for index in indices:
                cribs = bank[member]
                setting = menu[index]
                if mode == "shared":
                    record = AuditedContinuation(cribs, wire, following, setting, size, readers).certificate()
                else:
                    record = separate(cribs, wire, following, setting, size, readers)
                records.append({**record, "member": member, "schedule_index": index})
        states[mode] = {"memberships": records, "forecast": summarize_memberships(records, shape)}
    return states


def separate(cribs, wire, following, setting, size, readers):
    """A separate-reset candidate needs the same schedule and one legal deck per panel."""
    records = []
    stats = Counter()
    for crib, first, held in zip(cribs, wire, following):
        result = AuditedContinuation([crib], [first], [held], setting, size, readers).certificate()
        stats.update(result["stats"])
        records.append(result)
        if result["state"] == "infeasible":
            return {"state": "infeasible", "stats": stats, "panels": records}
    state = "unknown" if any(row["state"] == "unknown" for row in records) else "feasible"
    rows = [record["rows"][0] if "rows" in record else [None] * len(held)
            for record, held in zip(records, following)]
    unknown = sum(row.get("unknown_cells", 0) for row in records)
    return {"state": state, "stats": stats, "rows": rows, "unknown_cells": unknown, "panels": records}


def brute_plaintext(crib, observed, key, schedule, readers):
    """Enumerate full keys with a forward read map and direct deck reconstruction."""
    a, b, depth = schedule
    size = len(key)
    ranks = {(a * p + b) % size: p for p in range(readers)}
    assert all(0 <= p < readers for p in crib)
    state = list(key)
    row = []
    for cell, glyph in enumerate(observed):
        rank = state.index(glyph)
        if rank not in ranks:
            return None
        p = ranks[rank]
        if cell < len(crib) and crib[cell] != p:
            return None
        row.append(p)
        shortened = state[:rank] + state[rank + 1:]
        state = shortened[:depth] + [glyph] + shortened[depth:]
    return tuple(row[len(crib):])


def exhaustive_wire(bank, wire, following, menu, keys, readers, totals):
    panels, width = len(wire), len(following[0])
    fits = engine.census(bank, wire, menu, len(keys[0]), readers)
    engine.binding_replays(bank, wire, menu, fits, len(keys[0]), readers)
    exact = certify(bank, wire, following, menu, fits, len(keys[0]), readers)
    viable = {mode: [] for mode in engine.MODES}
    for member, cribs in enumerate(bank):
        for index, setting in enumerate(menu):
            by_panel, extended = [], []
            for crib, first, held in zip(cribs, wire, following):
                allowed = {key for key in keys if brute_plaintext(crib, first, key, setting, readers) == ()}
                extended.append({
                    key: decoded for key in allowed
                    if (decoded := brute_plaintext(crib, first + held, key, setting, readers)) is not None
                })
                by_panel.append(allowed)
                totals["panel_complete_deck_trials"] += len(keys)
                totals["panel_extension_key_trials"] += len(allowed)
            training = {"shared": bool(set.intersection(*by_panel)), "separate": all(by_panel)}
            common = set.intersection(*(set(valid) for valid in extended))
            expected = {
                "shared": [tuple(valid[key] for valid in extended) for key in common],
                "separate": list(itertools.product(*(set(valid.values()) for valid in extended))),
            }
            for mode in engine.MODES:
                totals["training_decisions"] += 1
                assert (index in fits[mode][member]) == training[mode]
                records = [row for row in exact[mode]["memberships"]
                           if row["member"] == member and row["schedule_index"] == index]
                if not training[mode]:
                    assert not records
                    continue
                (record,) = records
                wanted = expected[mode]
                assert record["state"] == ("feasible" if wanted else "infeasible")
                totals["continuation_decisions"] += 1
                if wanted:
                    assert record["rows"] == consensus(wanted, width, panels)
                    totals["member_forecast_cells"] += sum(cell is not None for row in record["rows"] for cell in row)
                    viable[mode].extend(wanted)
    for mode in engine.MODES:
        assert exact[mode]["forecast"] == consensus(viable[mode], width, panels)
        totals["bank_forecast_cells"] += sum(cell is not None for row in exact[mode]["forecast"] for cell in row)
    return exact, fits


def toy_cases():
    size, readers, width = 5, 3, 4
    keys = list(itertools.permutations(range(size)))
    menu = oracle.menu(size, readers)
    totals = Counter()
    for seed in TOYS:
        rng = stream(seed, "tiny")

        def opening():
            head = tuple(rng.randrange(readers) for _ in range(2))
            return tuple(head + (fork, rng.randrange(readers)) for fork in rng.sample(range(readers), readers))

        bank = []
        while len(bank) < 4:
            rival = opening()
            if rival not in bank:
                bank.append(rival)
        if seed % 2:
            crib = opening()
            while crib in bank:
                crib = opening()
        else:
            crib = rng.choice(bank)
        bodies = [row + tuple(rng.randrange(readers) for _ in range(8)) for row in crib]
        schedule, deck = rng.choice(menu), list(rng.choice(keys))
        native_wire = [reencrypt(row, deck, schedule) for row in bodies]
        toy_clone, toy_maps = anchored(seed, native_wire, size, [2] * readers)
        for panel, row in enumerate(bodies):
            assert oracle.trace(row, deck, schedule)[0] == native_wire[panel]
            assert oracle.trace(row, [toy_maps[panel][g] for g in deck], schedule)[0] == toy_clone[panel]
        for horizon in (8, 12):
            compared = []
            for rows in (native_wire, toy_clone):
                before = [row[:width] for row in rows]
                after = [row[width:horizon] for row in rows]
                predictions, fits = exhaustive_wire(bank, before, after, menu, keys, readers, totals)
                compared.append((fits["separate"], predictions["separate"]["forecast"]))
                if crib in bank and rows == native_wire:
                    assert schedule in [menu[i] for i in fits["shared"][bank.index(crib)]]
                    assert all(p is None or p == bodies[j][width + cell]
                               for j, row in enumerate(predictions["shared"]["forecast"])
                               for cell, p in enumerate(row))
            assert compared[0] == compared[1]
        totals["packets"] += 1
        totals["truth_absent" if seed % 2 else "truth_present"] += 1
    return totals
