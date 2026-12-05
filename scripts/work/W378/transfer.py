"""Turn near-injective projections into independently checked literal repairs."""

import argparse
from collections import defaultdict
from copy import copy
from itertools import product
from time import process_time

from model import Columns, RESULTS, all_cpu, finish, projection
from repair_audit import Independent, archive_eye
from solve import load, store
from split_start import BudgetReached
from tagged_decks import make_witness


def printed_shifts(rows, coordinates, prime):
    shifts = {}
    membership = defaultdict(set)
    for p, row in enumerate(rows):
        shifts[p, 1] = 0
        for t in range(2, len(row) + 1):
            previous, current = (p, row[t - 2]), (p, row[t - 1])
            shifts[p, t] = (coordinates[current] - coordinates[previous]) % prime
            membership[previous].add((p, t))
            membership[current].add((p, t))
    return shifts, membership


def relocate(menu, coordinates, prime, incumbent, deadline):
    buckets = defaultdict(list)
    for card, coordinate in coordinates.items():
        buckets[card[0], coordinate].append(card)
    duplicates = [tuple(sorted(cards)) for cards in buckets.values() if len(cards) > 1]
    collision_count = sum(len(group) - 1 for group in duplicates)
    report = {"duplicate_sites": len(duplicates), "displaced_cards": collision_count, "tested": 0}
    if collision_count > 3:
        return None, report

    unused = [sorted(set(range(prime)) - {coord for panel, coord in buckets if panel == p})
              for p in range(len(menu.rows))]
    shifts, membership = printed_shifts(menu.rows, coordinates, prime)
    assert all(t != 1 for cells in menu.columns.values() if any(t > 1 for _, t in cells)
               for _, t in cells)
    original_failed = {col for col, cells in menu.columns.items()
                       if len({shifts[cell] for cell in cells}) > 1}
    assert not original_failed.intersection(menu.anchors)
    best = None
    alphabet = tuple(sorted(set().union(*menu.rows)))

    try:
        for keepers in product(*duplicates):
            held = set(keepers)
            moved = tuple(card for group in duplicates for card in group if card not in held)
            affected_cells = set().union(*(membership[card] for card in moved))
            affected_columns = {col for cell in affected_cells for col in menu.members[cell]}
            fixed_failures = original_failed - affected_columns
            if len(fixed_failures) >= incumbent:
                continue
            for positions in product(*(unused[card[0]] for card in moved)):
                report["tested"] += 1
                if report["tested"] % 64 == 1 and process_time() >= deadline:
                    raise BudgetReached
                if len({(panel, slot) for (panel, _), slot in zip(moved, positions)}) != len(positions):
                    continue
                moved_coords = dict(zip(moved, positions))
                changed = {}
                for p, t in affected_cells:
                    row = menu.rows[p]
                    current, previous = (p, row[t - 1]), (p, row[t - 2])
                    changed[p, t] = (moved_coords.get(current, coordinates[current])
                                     - moved_coords.get(previous, coordinates[previous])) % prime
                removed = set(fixed_failures)
                for col in affected_columns:
                    if len({changed.get(cell, shifts[cell]) for cell in menu.columns[col]}) > 1:
                        if col in menu.anchors:
                            break
                        removed.add(col)
                        if len(removed) >= incumbent:
                            break
                else:
                    incumbent = len(removed)
                    chosen = {**coordinates, **moved_coords}
                    assert len({(p, chosen[p, g]) for p, g in chosen}) == len(chosen)
                    words = menu.partition(set(menu.columns) - removed)
                    witness = make_witness(words, menu.rows, chosen, prime, alphabet)
                    best = {"deletions": sorted(removed), "witness": witness,
                            "relocations": [[*card, coordinates[card], chosen[card]] for card in moved]}
    except BudgetReached:
        report["relocation_capped"] = True

    return best, report


def qualify(weighted=False):
    rows = ((0, 1, 3, 0, 2, 3, 0, 3, 4),)
    columns = {0: ((0, 2), (0, 6)), 1: ((0, 3), (0, 5)), 2: ((0, 8), (0, 9))}
    menu = Columns(rows, columns, {0, 1})
    audit = Independent(rows, columns, {0, 1})
    coords = {(0, g): x for g, x in enumerate((0, 1, 2, 3, 1))}
    witness, report = relocate(menu, coords, 5, 3, process_time() + 2)
    assert witness["deletions"] == [2] and witness["relocations"] == [[0, 4, 1, 4]]
    audit.witness(witness)
    _, forms, proof = projection(menu, set(columns), 5, process_time() + 2)
    assert proof is None
    unsolved, details = finish(menu, set(columns), forms, 5, None, .05, .1, 378, diagnostic=True, weighted=weighted)
    assert details["status"] == "EXHAUSTED"
    assert len(set(unsolved.values())) < 5
    corrected, _ = relocate(menu, unsolved, 5, 3, process_time() + 2)
    assert corrected["deletions"] == [2]
    audit.witness(corrected)
    source = {(0, g): x for g, x in enumerate((0, 1, 2, 3, 4))}
    legal, _ = relocate(menu, source, 5, 3, process_time() + 2)
    assert legal["deletions"] == [2] and not legal["relocations"]
    audit.witness(legal)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpu", type=float, required=True)
    parser.add_argument("--weighted", action="store_true")
    parser.add_argument("--restore", action="store_true")
    args = parser.parse_args()
    began = all_cpu()
    cap = began + args.cpu
    assert not args.restore or args.weighted
    checks = qualify(args.weighted)
    archive, _ = archive_eye()
    menu = Columns(archive.rows, archive.columns, archive.anchors)
    primary = load(RESULTS / "solve.json")
    target = tuple(primary["target"])
    best = primary["selected"]
    if args.weighted and (RESULTS / "transfer.json").is_file():
        prior_transfer = load(RESULTS / "transfer.json")["selected"]
        if len(prior_transfer["deletions"]) < len(best["deletions"]):
            best = prior_transfer
    if args.restore or not args.weighted:
        for name in ("weighted", "restore"):
            path = RESULTS / f"{name}.json"
            if path.is_file():
                prior = load(path)["selected"]
                if len(prior["deletions"]) < len(best["deletions"]):
                    best = prior
    old = len(best["deletions"])
    frontier = load(RESULTS / "frontier_field.json")
    main_scores = {tuple(entry["deletions"]): entry.get("best_core_violations")
                   for entry in primary["attempts"]}
    candidates = [tuple(row["deletions"]) for row in frontier["open"]]
    candidates = sorted(set(candidates), key=lambda mask: (
        mask != target, main_scores.get(mask) is None,
        main_scores.get(mask) or 0, -len(set(mask) & set(target)), mask))
    if args.restore:
        extras = sorted(set(best["deletions"]) - set(target))
        if old <= 7:
            candidates = []
        else:
            assert set(target) <= set(best["deletions"]) and len(extras) == 2
            candidates = [tuple(sorted(set(best["deletions"]) - {col})) for col in extras]
    # Alternate chart order on the same selected masks to change elimination basis.
    alternate = copy(menu)
    alternate.cards = tuple(reversed(menu.cards))
    filename = "restore.json" if args.restore else ("weighted.json" if args.weighted else "transfer.json")
    saved = RESULTS / filename
    if saved.is_file():
        report = load(saved)
        if report["upper"] < len(best["deletions"]):
            best = report["selected"]
        report["capped"] = False
    else:
        report = {"controls": checks, "primary_upper": old, "attempts": [],
                  "incumbents": [], "capped": False, "cpu_seconds": 0.0}
    earlier_cpu = report["cpu_seconds"]
    attempted = {(tuple(row["deletions"]), row["basis"]) for row in report["attempts"]}
    for round_index in range(1 if args.restore else 2):
        for removed in candidates[:12]:
            if (removed, round_index) in attempted:
                continue
            budget = cap - all_cpu() - 3
            if budget <= 1:
                report["capped"] = True
                break
            if len(best["deletions"]) <= (7 if args.restore else 6):
                break
            order = menu if round_index == 0 else alternate
            kept = set(menu.columns) - set(removed)
            _, forms, proof = projection(order, kept, 83, process_time() + 6)
            assert proof is None
            coordinates, completion = finish(order, kept, forms, 83,
                                             best["witness"] if round_index == 0 else None,
                                             min(4 if not args.weighted else 7, budget / 2),
                                             min(1 if not args.weighted else 5, budget / 2),
                                             (378701 if args.restore else (378501 if args.weighted else 378301))
                                             + len(report["attempts"]),
                                             diagnostic=True, weighted=args.weighted)
            attempt = {"deletions": removed, "basis": round_index, "completion": completion}
            report["attempts"].append(attempt)
            if coordinates is None:
                continue
            shifts, _ = printed_shifts(menu.rows, coordinates, 83)
            assert all(len({shifts[cell] for cell in menu.columns[col]}) == 1 for col in kept)
            proposal, details = relocate(menu, coordinates, 83, len(best["deletions"]),
                                         process_time() + 2)
            attempt["repair"] = details
            if proposal is not None:
                replay = archive.witness(proposal)
                best = proposal
                report["incumbents"].append({"deletions": proposal["deletions"], "check": replay})
                print("transfer incumbent", proposal["deletions"], "CPU",
                      round(all_cpu() - began, 3), flush=True)
                report["selected"] = best
                report["upper"] = len(best["deletions"])
                report["cpu_seconds"] = earlier_cpu + all_cpu() - began
                store(saved, report)
        if report["capped"] or len(best["deletions"]) == 6:
            break

    report["selected"] = best
    report["cpu_seconds"] = earlier_cpu + all_cpu() - began
    report["upper"] = len(best["deletions"])
    report["replay"] = archive.witness(best)
    store(saved, report)
    print("transfer", old, report["upper"], len(report["attempts"]), report["cpu_seconds"], flush=True)


if __name__ == "__main__":
    main()
