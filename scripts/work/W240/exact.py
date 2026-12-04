#!/usr/bin/env python3
"""Exhaust or witness legal continuations without guessing unused cards."""

import argparse
import itertools
import json
import sys
import time
from collections import Counter

from source import ROOT, model, stream
from engine import BULK, RESULT, action_menu, checked_bindings, encode
from study import CpuCap, grade, packet_path
from stress import bounded, collect

import oracle
import slots
from run import consensus, file_pin, load, save


NODE_CAP = 25_000
TINY_SEEDS = range(240900, 240932)


class NodeCap(Exception):
    pass


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


class Continuation:
    """A query asks for one legal extension, optionally excluding one cell value."""

    def __init__(self, cribs, prefix, following, schedule, size, n):
        self.cribs = cribs
        self.prefix = prefix
        self.following = following
        self.schedule = schedule
        self.size = size
        self.n = n
        self.cells = [(panel, cell) for panel, row in enumerate(following) for cell in range(len(row))]
        self.bindings = checked_bindings(cribs, prefix, schedule, size, n)
        a, b, self.depth = schedule
        self.reads = [(a * p + b) % size for p in range(n)]
        self.letters = dict(zip(self.reads, range(n)))
        self.slot_for = {glyph: slot for slot, glyph, _ in self.bindings}
        self.stats = Counter()

    def positions(self, banned, limit):
        """Track original positions, branching on the glyph with the smallest head domain."""
        tapes = [oracle.trace(crib, range(self.size), self.schedule)[1] for crib in self.cribs]
        slot_for = self.slot_for.copy()
        empty = [[] for _ in self.cribs]
        used = sum(1 << slot for slot in slot_for.values())
        visited = 0

        def search(tapes, prefixes, used):
            nonlocal visited
            visited += 1
            if visited > limit:
                raise NodeCap()
            options, advanced, plaintext = {}, [], []
            for panel, (old, start, wire) in enumerate(zip(tapes, prefixes, self.following)):
                tape, decoded = old.copy(), start.copy()
                for cell in range(len(start), len(wire)):
                    glyph = wire[cell]
                    slot = slot_for.get(glyph)
                    forgo = banned is not None and banned[:2] == (panel, cell)
                    if slot is None:
                        choices = sum(
                            1 << tape[rank] for p, rank in enumerate(self.reads) if not forgo or p != banned[2]
                        ) & ~used
                        narrowed = options[glyph] & choices if glyph in options else choices
                        if not narrowed:
                            return None
                        options[glyph] = narrowed
                        break
                    rank = tape.index(slot)
                    p = self.letters.get(rank)
                    if p is None or (forgo and p == banned[2]):
                        return None
                    slots.move(tape, rank, self.depth)
                    decoded.append(p)
                advanced.append(tape)
                plaintext.append(decoded)
            if not options:
                return slot_for.copy(), plaintext
            glyph = min(options, key=lambda g: (bin(options[g]).count("1"), g))
            for slot in bits(options[glyph]):
                slot_for[glyph] = slot
                witness = search(advanced, plaintext, used | (1 << slot))
                del slot_for[glyph]
                if witness is not None:
                    return witness
            return None

        try:
            return search(tapes, empty, used)
        finally:
            self.stats["slot_search_nodes"] += visited

    def physical(self, banned, limit):
        """Replay physical glyph decks and branch chronologically over readable ranks."""
        assigned = self.slot_for.copy()
        initial = [-slot - 1 for slot in range(self.size)]
        for glyph, slot in assigned.items():
            initial[slot] = glyph
        decks = [oracle.trace(crib, initial, self.schedule)[1] for crib in self.cribs]
        empty = [[] for _ in self.cribs]
        a, b, depth = self.schedule
        inverse = pow(a, -1, self.size)
        order = list(reversed(range(len(decks))))
        if banned is not None:
            order.remove(banned[0])
            order.insert(0, banned[0])
        visited = 0

        def search(decks, texts):
            nonlocal visited
            visited += 1
            if visited > limit:
                raise NodeCap()
            decks = [deck.copy() for deck in decks]
            texts = [row.copy() for row in texts]
            blocked = []
            for panel in order:
                deck, text = decks[panel], texts[panel]
                for cell in range(len(text), len(self.following[panel])):
                    glyph = self.following[panel][cell]
                    if glyph not in deck:
                        blocked.append((panel, cell, glyph))
                        break
                    rank = deck.index(glyph)
                    p = ((rank - b) * inverse) % self.size
                    if p >= self.n or (panel, cell, p) == banned:
                        return None
                    text.append(p)
                    deck.insert(depth, deck.pop(rank))
            if not blocked:
                return assigned.copy(), texts
            panel, cell, glyph = blocked[0]
            deck = decks[panel]
            for rank in reversed(range(self.size)):
                tag = deck[rank]
                p = ((rank - b) * inverse) % self.size
                if tag >= 0 or p >= self.n or (panel, cell, p) == banned:
                    continue
                replacement = [other.copy() for other in decks]
                for other in replacement:
                    other[other.index(tag)] = glyph
                assigned[glyph] = -tag - 1
                witness = search(replacement, texts)
                del assigned[glyph]
                if witness is not None:
                    return witness
            return None

        try:
            return search(decks, empty)
        finally:
            self.stats["physical_search_nodes"] += visited

    def replay(self, witness, banned):
        by_glyph, plaintext = witness
        deck = [None] * self.size
        assert len(set(by_glyph.values())) == len(by_glyph)
        for glyph, slot in by_glyph.items():
            deck[slot] = glyph
        unused = iter(sorted(set(range(self.size)) - set(by_glyph)))
        for slot, glyph in enumerate(deck):
            if glyph is None:
                deck[slot] = next(unused)
        assert sorted(deck) == list(range(self.size))
        assert banned is None or plaintext[banned[0]][banned[1]] != banned[2]
        for crib, row, given, held in zip(self.cribs, plaintext, self.prefix, self.following):
            assert oracle.trace(list(crib) + row, deck, self.schedule)[0] == given + held
            assert oracle.decode_toy(crib, held, self.schedule, deck, self.n) == row
        self.stats["witnesses_replayed"] += 1
        return {"deck": deck, "plaintext": plaintext}

    def query(self, banned=None):
        self.stats["queries"] += 1
        try:
            witness = self.positions(banned, NODE_CAP)
        except NodeCap:
            self.stats["capped_slot_queries"] += 1
            return "unknown", None
        if witness is not None:
            return "feasible", self.replay(witness, banned)
        try:
            audited = self.physical(banned, NODE_CAP)
        except NodeCap:
            self.stats["capped_physical_queries"] += 1
            return "unknown", None
        assert audited is None
        self.stats["double_exhaustions"] += 1
        return "infeasible", None

    def certificate(self):
        state, baseline = self.query()
        if state != "feasible":
            return {"state": state, "stats": self.stats}
        reference = baseline["plaintext"]
        rows = [[None] * len(wire) for wire in self.following]
        ambiguous, unknown = set(), set()
        for panel, cell in self.cells:
            if (panel, cell) in ambiguous:
                continue
            p = reference[panel][cell]
            status, alternative = self.query((panel, cell, p))
            if status == "infeasible":
                rows[panel][cell] = p
            elif status == "unknown":
                unknown.add((panel, cell))
            else:
                for j, k in self.cells:
                    if reference[j][k] != alternative["plaintext"][j][k]:
                        assert rows[j][k] is None
                        ambiguous.add((j, k))
        return {
            "state": state, "stats": self.stats, "physical_witness": baseline, "rows": rows,
            "ambiguous_cells": len(ambiguous), "unknown_cells": len(unknown - ambiguous),
        }


def held_consensus(records, extra):
    blanks = [[None] * len(row) for row in extra]
    compatible = [
        row["rows"] if row["state"] == "feasible" else blanks
        for row in records if row["state"] != "infeasible"
    ]
    return consensus(compatible, len(extra[0]), len(extra))


def check_toys():
    size, n, width = 5, 3, 4
    decks = list(itertools.permutations(range(size)))
    menu = oracle.menu(size, n)
    stats = Counter()
    for seed in TINY_SEEDS:
        rng = stream(seed, "exact-toy")
        deck, schedule = rng.choice(decks), rng.choice(menu)
        head = [rng.randrange(n) for _ in range(2)]
        bodies = [head + [p] + [rng.randrange(n) for _ in range(5)] for p in range(n)]
        wire = [oracle.trace(row, deck, schedule)[0] for row in bodies]
        prefix, extra = [row[:width] for row in wire], [row[width:] for row in wire]
        cribs = [row[:width] for row in bodies]
        edit = [row.copy() for row in cribs]
        edit[0][-1] = (edit[0][-1] + 1) % n
        for bank_member in (cribs, edit):
            for candidate in menu:
                feasible = []
                training_legal = False
                for key in decks:
                    stats["toy_complete_key_trials"] += 1
                    if any(oracle.trace(row, key, candidate)[0] != observed
                           for row, observed in zip(bank_member, prefix)):
                        continue
                    training_legal = True
                    plaintext = [oracle.decode_toy(row, obs, candidate, key, n)
                                 for row, obs in zip(bank_member, extra)]
                    if all(len(row) == len(obs) for row, obs in zip(plaintext, extra)):
                        feasible.append(plaintext)
                if not training_legal:
                    continue
                instance = Continuation(bank_member, prefix, extra, candidate, size, n)
                statuses = [None]
                statuses.extend((panel, cell, p) for panel, cell in instance.cells for p in range(n))
                for banned in statuses:
                    expected = any(banned is None or rows[banned[0]][banned[1]] != banned[2] for rows in feasible)
                    for run in (instance.positions, instance.physical):
                        witness = run(banned, NODE_CAP)
                        assert (witness is not None) == expected
                        if witness is not None:
                            instance.replay(witness, banned)
                    stats["toy_dual_queries"] += 1
                    stats["toy_queries_satisfiable" if expected else "toy_queries_infeasible"] += 1
                stats["toy_training_legal"] += 1
        stats["toy_packets"] += 1
    return stats


def exact_packet(path, inventory, seed):
    alphabet, menu = model.ALPHABETS[inventory], action_menu(inventory)
    size, n = model.SIZE, len(alphabet)
    prefix, hold, fitted = [
        load(path / file) for file in ("prefix.json.gz", "hold-cipher.json.gz", "fitted.sealed.json.gz")
    ]
    bank = [encode(rows, alphabet) for rows in prefix["bank"]]
    wire, extra = prefix["wire"], hold["wire"]
    records, cache = [], {}
    for member, indices in enumerate(fitted["fits"]["shared"]):
        for index in indices:
            candidate = Continuation(bank[member], wire, extra, menu[index], size, n)
            record = candidate.certificate()
            records.append({**record, "member": member, "index": index})
            cache[bank[member], index] = record["state"]
    by_omission = [
        held_consensus([row for row in records if row["member"] != member], extra)
        for member in range(len(bank))
    ]
    seal = path / "exact.sealed.json.gz"
    present = held_consensus(records, extra)
    save(seal, {"memberships": records, "present": present, "leave_one_out": by_omission})

    answers = load(path / "answers.json.gz")
    truth = answers["labels"].index("truth")
    main_record = load(path / "score.json")
    actual = [row[model.CRIB:model.CRIB + model.HOLD] for row in answers["bodies"]]
    baseline = main_record["modes"]["shared"]["forecasts_present"]
    exact = grade(present, actual, alphabet)
    assert exact["errors"] == 0
    if not any(row["state"] == "unknown" or row.get("unknown_cells", 0) for row in records):
        assert exact["correct"] >= baseline["correct"]
    for row in records:
        if row["member"] == truth and row["index"] == main_record["planted_index"]:
            assert row["state"] != "infeasible"
    modes = Counter(row["state"] for row in records)
    work = Counter()
    for row in records:
        work.update(row["stats"])
    library = path / "library.members.json.gz"
    stress_results = []
    if (path / "library.score.json").exists():
        library_record = load(path / "library.score.json")
        assert library_record["members"] == file_pin(library)
        for member in load(library):
            panel, boundary = member["panel"], member["boundary"]
            revised = list(prefix["bank"][truth])
            revised[panel] = revised[panel][:boundary] + member["tail"]
            codes = encode(revised, alphabet)
            states = {}
            for index in member["indices"]:
                if (codes, index) in cache:
                    states[str(index)] = cache[codes, index]
                    continue
                candidate = Continuation(codes, wire, extra, menu[index], size, n)
                state, witness = candidate.query()
                states[str(index)] = state
                work.update(candidate.stats)
                if witness is not None and "witness" not in member:
                    member["witness"] = {"index": index, **witness}
            status = "infeasible"
            if "feasible" in states.values():
                status = "feasible"
            elif "unknown" in states.values():
                status = "unknown"
            stress_results.append({**member, "state": status, "schedule_states": states})
    stress = path / "exact.library.json.gz"
    save(stress, stress_results)
    return {
        "seed": seed, "inventory": inventory, "primary_memberships": modes,
        "primary_forecast": exact, "primary_baseline_correct": baseline["correct"],
        "primary_absent_forecast": grade(by_omission[truth], actual, alphabet),
        "primary_unknown_cells": sum(row.get("unknown_cells", 0) for row in records),
        "library_available": (path / "library.score.json").exists(),
        "library_states": Counter(row["state"] for row in stress_results),
        "stats": work, "bank_seal": file_pin(seal), "library_witnesses": file_pin(stress),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--packet", nargs=2)
    args = parser.parse_args()
    directory = BULK / "primary"
    if args.packet:
        inventory, seed = args.packet[0], int(args.packet[1])
        path = packet_path(directory, inventory, seed)
        try:
            bounded(path, "exact", lambda: exact_packet(path, inventory, seed), 25)
        except CpuCap:
            sys.exit(124)
    else:
        began = time.process_time()
        toys = check_toys()
        save(RESULT / "exact_toy.json", {
            "counts": toys, "cpu_seconds": time.process_time() - began,
            "node_cap": NODE_CAP, "seeds": list(TINY_SEEDS), "code": file_pin(ROOT / "scripts/work/W240/exact.py"),
        })
        print(json.dumps(toys), flush=True)
        program = str(ROOT / "scripts/work/W240/exact.py")
        collect(directory, "exact", "### Follow-up 3 — Test complete continuation feasibility\n",
                "\n## Results\n", program, lambda inv, seed: ["--packet", inv, seed])


if __name__ == "__main__":
    main()
