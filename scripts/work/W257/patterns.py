"""Count and directly replay all rigorously classified minimum-population patterns."""

from argparse import ArgumentParser
from collections import Counter
import time

from catalog import BULK, OUT, physical_bodies, read_json, write_json
from check import make_witness
from interface import (bridge_cases, clause_menu, condition, labels, load_menu, mask, proof_check,
                       solve_residual)
from replay import csv_bodies, verify_witness
from tighten import replay_reduction


def groups_only(groups, optional):
    return [tuple(group) for group in groups if not (set(group) & optional)]


def replay_pattern(bridges, middle, broad, optional, physical, csv):
    occupied = {a for group in [*bridges, *middle, *broad] for a in group}
    strict = [*bridges, *middle, *((a,) for a in sorted(optional - occupied))]
    assert len(strict) == 24 and sorted(map(len, broad)) == [4, 5, 5]
    witness = make_witness(physical, strict, broad)
    p = verify_witness(physical, witness, 83, 27, 3, 5)
    c = verify_witness(csv, witness, 83, 27, 3, 5)
    assert p["exceptions"] == c["exceptions"] == 3 and c == p
    return {"strict": strict, "exceptional": broad, "per_source": p}


def run(utc, cpu, conflicts):
    start = time.process_time()
    deadline = start + cpu
    checked_join = read_json(OUT / "join_patterns.json")
    exact = read_json(OUT / "classify.json")
    assert exact["status"] == "CLASSIFIED"
    pattern_rows = {row["mask"]: row for row in checked_join["patterns"]}
    assert exact["patterns"] == [{k: row[k] for k in ("mask", "count", "union", "intersection")}
                                 for row in pattern_rows.values()]
    assert all(exact[key] == checked_join[key] for key in
               ("loose_candidates", "weight_pass", "exceptional_pass"))
    n, slots, sizes, optional, weights, strict, broad = load_menu(BULK / "checked.txt")
    only, residuals, counts = bridge_cases(n, slots, sizes, optional, strict, checked_join, weights, broad)
    optional = set(optional)
    option_bits = {a: 1 << p for p, a in enumerate(checked_join["interface_labels"])}

    compatible = {p: {} for p in pattern_rows}
    for original, entries in residuals.items():
        for bridges, _ in entries:
            used = set(a for group in bridges for a in group if a in optional)
            occupied = sum(option_bits[a] for a in used)
            for p in pattern_rows:
                if not occupied & p:
                    compatible[p].setdefault(original, bridges)

    data = read_json(OUT / "tightened.json")
    checks = read_json(OUT / "tightened_replay.json")
    rejects = {int(row["original"]) for row in data["rows"] if row["status"] == "REFUTED"}
    assert sum(checks["verified_obstructions"].values()) - checks["verified_obstructions"]["unproved"] == len(rejects)
    source_positive = next(int(row["original"]) for row in data["rows"] if row["status"] == "SAT")
    positives = {source_positive: groups_only(data["strict_bags"], optional)}
    pending = {}
    for row in data["rows"]:
        if row["status"] not in ("PENDING", "UNKNOWN"):
            continue
        original = int(row["original"])
        rest, slots, columns, first, error = condition(original, counts["residual_slots"], only)
        assert not error
        final, slots, columns, anchor, error = replay_reduction(rest, slots, columns, row["trace"])
        assert not error and slots == row["slots"] and len(columns) == row["cols"]
        assert final == int(row["core"]) and list(labels(anchor)) == row["anchor"]
        forced = [*first, *(pair for step in row["trace"] for pair in step["forced"])]
        pending[original] = (final, slots, columns, forced, anchor)
    assert set(pending) | set(positives) | rejects == set(residuals)

    def partition():
        supported = {}
        impossible = set()
        open_ = set()
        for p, matching in compatible.items():
            support = min((original for original in matching if original in positives), default=None)
            if support is not None:
                supported[p] = support
            elif rejects.issuperset(matching):
                impossible.add(p)
            else:
                open_.add(p)
        return supported, impossible, open_

    attempts = []
    remaining = set(pending)
    while remaining and time.process_time() < deadline - 25:
        possible = partition()[2]
        if not possible:
            break
        scores = {original: sum(pattern_rows[p]["count"] for p in possible if original in compatible[p])
                  for original in remaining}
        original = min(remaining, key=lambda a: (-scores[a], len(pending[a][2]), a))
        if not scores[original]:
            break
        remaining.remove(original)
        rest, slots, columns, forced, anchor = pending[original]
        proof_path = BULK / f"pattern_{len(attempts):03d}.drup"
        verdict, solution = solve_residual(rest, slots, columns, conflicts, proof_path, deadline, anchor)
        if verdict["grade"] == "SAT":
            positives[original] = [*(tuple(group) for _, group in forced), *solution]
        elif verdict["grade"] == "REFUTED":
            clauses = clause_menu(rest, slots, columns, anchor)
            assert proof_check(clauses, proof_path.read_text().splitlines()) == verdict["rup_steps"]
            rejects.add(original)
        attempts.append({"original": str(original), "new_sets_at_issue": scores[original],
                         "columns": len(columns), **verdict})
        print("pattern residual", len(attempts), verdict["grade"], scores[original],
              len(columns), flush=True)

    feasible, impossible, unresolved = partition()
    physical, csv = physical_bodies(), csv_bodies()
    assert physical == csv
    rows = []
    counts = Counter()
    potential = set()
    necessary = set(range(n))
    for p, row in pattern_rows.items():
        result = {k: row[k] for k in ("mask", "count", "union", "intersection")}
        result["compatible_residuals"] = len(compatible[p])
        if p in feasible:
            original = feasible[p]
            replay = replay_pattern(compatible[p][original], positives[original], row["bags"],
                                    optional, physical, csv)
            result.update(status="FEASIBLE", residual=str(original), replay=replay)
            potential.update(row["union"])
            necessary.intersection_update(row["intersection"])
        elif p in impossible:
            result["status"] = "IMPOSSIBLE"
        else:
            assert p in unresolved
            result["status"] = "UNKNOWN"
        counts[result["status"]] += row["count"]
        rows.append(result)
    assert sum(counts.values()) == exact["exceptional_pass"]
    potential_future = potential | set().union(*(set(pattern_rows[p]["union"]) for p in unresolved))
    result = {"utc": utc, "patterns_by_status": Counter(row["status"] for row in rows),
              "sets_by_status": counts, "ever_exceptional_proven": sorted(potential),
              "ever_exceptional_upper": sorted(potential_future),
              "always_exceptional_over_proven": sorted(necessary),
              "strict_in_all_feasible_proven": sorted(set(range(n)) - potential_future),
              "attempts": attempts, "patterns": rows, "cpu_seconds": time.process_time() - start}
    write_json(OUT / "patterns.json", result)
    print(dict(counts), "new residual attempts", len(attempts), flush=True)


def main():
    parser = ArgumentParser()
    parser.add_argument("--utc", required=True)
    parser.add_argument("--cpu", type=int, default=390)
    parser.add_argument("--conflicts", type=int, default=5500)
    args = parser.parse_args()
    run(args.utc, args.cpu, args.conflicts)


if __name__ == "__main__":
    main()
