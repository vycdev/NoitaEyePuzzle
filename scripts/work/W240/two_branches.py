#!/usr/bin/env python3
"""Check joint near-source alternatives that isolated branch edits could miss."""

import argparse
import itertools
import json
import sys
import time
from collections import Counter

from source import ROOT, libraries, model, stream, verse_halves
from engine import BULK, RESULT, action_menu, census, checked_bindings, encode
from run import file_pin, load, save
from stress import bounded, collect
from study import CpuCap, packet_path

import oracle


def replace(rows, panel, row):
    return rows[:panel] + (row,) + rows[panel + 1:]


def toy_audit():
    size, n, width = 5, 3, 4
    menu = oracle.menu(size, n)
    decks = list(itertools.permutations(range(size)))
    counts = Counter()
    for seed in range(240950, 241014):
        rng = stream(seed, "two-branch-toy")
        known = [rng.randrange(n) for _ in range(2)]
        cribs = tuple(tuple(known + [fork, rng.randrange(n)]) for fork in range(n))
        planted = rng.choice(menu)
        deck = rng.choice(decks)
        wire = [oracle.trace(crib, deck, planted)[0] for crib in cribs]
        singles = {
            (i, p): replace(cribs, i, cribs[i][:width - 1] + (p,))
            for i, crib in enumerate(cribs) for p in range(n) if p != crib[-1]
        }
        edits = list(singles)
        pairs = {}
        for left, right in itertools.combinations(edits, 2):
            i, j = left[0], right[0]
            if i != j:
                pairs[left, right] = replace(singles[left], j, singles[right][j])
        bank = [cribs, *singles.values(), *pairs.values()]
        solutions = census(bank, wire, menu, size, n)["shared"]
        allowed = {}
        for entry, observed in zip(bank, solutions):
            correct = []
            for index, schedule in enumerate(menu):
                matched = False
                for key in decks:
                    fits = all(
                        oracle.trace(row, key, schedule)[0] == glyphs for row, glyphs in zip(entry, wire)
                    )
                    matched = matched or fits
                    counts["complete_deck_trials"] += 1
                if matched:
                    correct.append(index)
            assert correct == observed
            allowed[entry] = bool(correct)
        for (left, right), entry in pairs.items():
            if allowed[entry]:
                counts["legal_pairs"] += 1
                counts["compensated_pairs"] += not allowed[singles[left]] and not allowed[singles[right]]
        counts["two_edit_candidates"] += len(pairs)
        counts["packets"] += 1
    return counts


def two_branch_packet(path, inventory, seed):
    prefix = load(path / "prefix.json.gz")
    score = load(path / "score.json")
    lib = load(path / "library.score.json")
    assert lib["members"] == file_pin(path / "library.members.json.gz")
    singles = {(row["panel"], row["tail"]) for row in load(path / "library.members.json.gz")}
    alphabet, menu = model.ALPHABETS[inventory], action_menu(inventory)
    n = len(alphabet)
    truth = prefix["bank"][score["truth_index"]]
    codes = encode(truth, alphabet)
    wire = prefix["wire"]
    early, _ = verse_halves(inventory)
    branch_minima = {}
    for i, boundary, tails, _, _ in libraries(early, truth):
        expected = truth[i][boundary:]
        ordered = sorted(tails, key=lambda tail: (sum(a != b for a, b in zip(tail, expected)), tail))
        branch_minima[i] = (boundary, ordered[:8])
    lead = [
        i for i, schedule in enumerate(menu)
        if oracle.scan([codes[0]], [wire[0]], schedule, model.SIZE)[0] is None
    ]
    counters = Counter()
    witnesses = []
    for left, right in itertools.combinations(branch_minima, 2):
        unchanged = [i for i in range(len(truth)) if i not in (left, right)]
        fixed_codes, fixed_wire = [codes[i] for i in unchanged], [wire[i] for i in unchanged]
        frontier = census([fixed_codes], fixed_wire, menu, model.SIZE, n)["shared"][0]
        direct = [
            i for i in lead
            if oracle.scan(fixed_codes, fixed_wire, menu[i], model.SIZE)[0] is None
        ]
        assert frontier == direct
        left_edge, left_options = branch_minima[left]
        right_edge, right_options = branch_minima[right]
        pair_labels = list(itertools.product(left_options, right_options))
        bank = [
            replace(replace(codes, left, codes[left][:left_edge] + encode([a], alphabet)[0]),
                    right, codes[right][:right_edge] + encode([b], alphabet)[0])
            for a, b in pair_labels
        ]
        counters.update(
            panel_pairs=1, joint_candidates=len(bank),
            full_frontier_decisions=len(menu), reduced_schedule_decisions=len(bank) * len(frontier),
        )
        reduced = [menu[i] for i in frontier]
        legal = census(bank, wire, reduced, model.SIZE, n)["shared"]
        for entry, (a, b), indices in zip(bank, pair_labels, legal):
            check = [
                i for i, schedule in enumerate(reduced)
                if oracle.scan(entry, wire, schedule, model.SIZE)[0] is None
            ]
            assert check == indices
            if not indices:
                continue
            isolated = int((left, a) in singles) + int((right, b) in singles)
            counters["legal_pairs"] += 1
            counters[f"legal_pairs_with_{isolated}_legal_single_edits"] += 1
            counters["legal_schedule_memberships"] += len(indices)
            for index in indices:
                checked_bindings(entry, wire, reduced[index], model.SIZE, n)
            witnesses.append({
                "panels": [left, right], "boundaries": [left_edge, right_edge], "tails": [a, b],
                "indices": [frontier[i] for i in indices], "legal_single_edits": isolated,
            })
    witness_path = path / "two_branches.witnesses.json.gz"
    save(witness_path, witnesses)
    return {
        "seed": seed, "inventory": inventory, "counts": counters, "examples": witnesses[:2],
        "witnesses": file_pin(witness_path),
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
            bounded(path, "two_branches", lambda: two_branch_packet(path, inventory, seed), 15)
        except CpuCap:
            sys.exit(124)
    else:
        began = time.process_time()
        toy = toy_audit()
        save(RESULT / "two_branches_toy.json", {
            "counts": toy, "cpu_seconds": time.process_time() - began,
            "code": file_pin(ROOT / "scripts/work/W240/two_branches.py"),
        })
        print(json.dumps(toy), flush=True)
        program = str(ROOT / "scripts/work/W240/two_branches.py")
        collect(directory, "two_branches", "### Follow-up 5 — Try two private branch replacements together\n",
                "\n<!-- End of Follow-up 5 protocol. -->", program,
                lambda inv, seed: ["--packet", inv, seed])


if __name__ == "__main__":
    main()
