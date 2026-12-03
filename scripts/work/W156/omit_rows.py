"""Screen the shared-rotation model when up to two atlas claims may be false."""

import hashlib
import heapq
import json
import random
import sys
import time
from collections import Counter
from itertools import combinations, product

import pair_origins as origins
import replay
import simultaneous
import trial


P = 83
GROUPS = (range(P), range(P, 2 * P))
BUDGET = 2
CAP = 900


def bits(mask):
    return bin(mask).count("1")


def omission_search(supports, forced, budget, checker):
    pending = [(bits(forced), forced)]
    seen = {forced}
    checks = 0
    largest_witness = 0
    while pending:
        _, removed = heapq.heappop(pending)
        active = [i for i, mask in enumerate(supports) if mask & ~removed]
        witness = checker(active)
        checks += 1
        if witness is None:
            return removed, checks, largest_witness
        largest_witness = max(largest_witness, len(witness))
        assert witness and all(supports[i] & ~removed for i in witness)
        for i in witness:
            next_removed = removed | supports[i]
            if bits(next_removed) <= budget and next_removed not in seen:
                seen.add(next_removed)
                heapq.heappush(pending, (bits(next_removed), next_removed))
    return None, checks, largest_witness


def tiny_controls():
    rng = random.Random(trial.MASTER_SEED)
    cases = 0
    for budget, index in product(range(3), range(128)):
        equations = []
        supports = []
        forced = (1 << min(budget, index % 3)) - 1
        for _ in range(index % 8):
            terms = {j: c for j, c in enumerate(rng.choices(range(3), k=4)) if c}
            equations.append((terms, rng.randrange(3)))
            supports.append(rng.randrange(1, 32))
        groups = ((0, 1), (2, 3))

        def check(active):
            indexed = [equations[i] for i in active]
            status, trace, target = simultaneous.rank_test(indexed, groups, 3)
            simultaneous.verify(indexed, status, trace, target, 3)
            return None if status == "neither" else [active[i] for i in trace]

        exact = [removed for removed in range(32) if forced & ~removed == 0 and
                 bits(removed) <= budget and
                 check([i for i, required in enumerate(supports) if required & ~removed]) is None]
        found, _, _ = omission_search(supports, forced, budget, check)
        assert (found is None) == (not exact)
        if exact:
            assert found in exact and bits(found) == min(map(bits, exact))
        cases += 1
    return cases


def check_case(ranks, physical, windows, layout, directions, slope, forced, deadline):
    coordinates = {}
    for index, row in enumerate(windows):
        label, left, _, right, _, _ = row
        lo, ro = (layout[origins.BODY_INDEX[name]] for name in (left, right))
        cells = origins.row_cells(ranks, row, lo, ro)
        assert cells == origins.physical_cells(physical, row, lo, ro)
        for lane in cells:
            for i, j, _, _ in lane:
                ordered = tuple(sorted(((left, i), (right, j))))
                coordinate = (*ordered[0], *ordered[1])
                if coordinate not in coordinates:
                    coordinates[coordinate] = [label, 0]
                coordinates[coordinate][1] |= 1 << index
    equations = [simultaneous.build_equation(row, layout, directions, slope, True, ranks)
                 for row in coordinates]
    evidence = [(data[0], *row) for row, data in coordinates.items()]
    supports = [value[1] for value in coordinates.values()]
    checks = []

    def checker(active):
        if time.process_time() >= deadline:
            raise TimeoutError("Scheduled CPU cap reached")
        subset = [equations[i] for i in active]
        status, trace, target = simultaneous.rank_test(subset, GROUPS, P)
        unfolded = {
            i: simultaneous.audit_equation(evidence[active[i]], layout, directions, slope, True, physical)
            for i in trace
        }
        assert unfolded == {i: subset[i] for i in trace}
        simultaneous.verify(unfolded, status, trace, target)
        if status == "neither":
            return None
        witness = [active[i] for i in trace]
        checks.append({
            "status": status, "target": target,
            "equations": [[weight, *evidence[active[i]], supports[active[i]]] for i, weight in trace.items()],
        })
        return witness

    removed, visited, largest = omission_search(supports, forced, BUDGET, checker)
    return removed, visited, largest, checks


def eye_candidates(ranks, physical, windows, audit=False):
    masks = {}
    for (index, row), lo, ro in product(enumerate(windows), (0, 1), (0, 1)):
        _, _, a, _, b, _ = row
        cells = origins.row_cells(ranks, row, lo, ro)
        assert cells == origins.physical_cells(physical, row, lo, ro)
        masks[index, lo, ro] = origins.local_masks(cells, ((a - lo) - (b - ro)) % 2 == 0)
    candidates = []
    for slope_i, slope in enumerate((1, -1)):
        for mode in range(512):
            layout = tuple(mode >> i & 1 for i in range(len(trial.NAMES)))
            zero, one, two = origins.ALL, 0, 0
            row_masks = []
            for index, (_, left, _, right, _, _) in enumerate(windows):
                lo, ro = (layout[origins.BODY_INDEX[name]] for name in (left, right))
                passing = masks[index, lo, ro][slope_i]
                failed = origins.ALL ^ passing
                zero, one, two = zero & passing, (one & passing) | (zero & failed), (
                    (two & passing) | (one & failed)
                )
                row_masks.append(passing)
            if audit:
                # Count the number of successful rows instead of tracking failures.
                feasible = [origins.ALL] + [0] * len(windows)
                for j, mask in enumerate(row_masks, 1):
                    for count in range(j, 0, -1):
                        feasible[count] |= feasible[count - 1] & mask
                assert zero | one | two == feasible[len(windows) - BUDGET]
            for index in origins.bit_iter(zero | one | two):
                directions = origins.PAIR_MENU[index]
                forced = sum(1 << j for j, mask in enumerate(row_masks) if not mask & (1 << index))
                independent = sum(
                    1 << j for j, row in enumerate(windows)
                    if not origins.directly_valid(physical, row, layout, directions, slope)
                )
                assert forced == independent and bits(forced) <= BUDGET
                candidates.append((mode, layout, directions, slope, forced))
    return candidates


def audit_cover(omissions, forced, checks):
    support_sets = [[equation[-1] for equation in certificate["equations"]] for certificate in checks]
    covered = 0
    for removed in omissions:
        if forced & ~removed:
            continue
        assert any(all(mask & ~removed for mask in support) for support in support_sets)
        covered += 1
    return covered


def main():
    audit = sys.argv[1:] == ["--audit"]
    if sys.argv[1:] and not audit:
        raise SystemExit("usage: omit_rows.py [--audit]")
    started = trial.utc()
    timer = time.perf_counter()
    started_cpu = time.process_time()
    deadline = started_cpu + CAP
    tiny = tiny_controls()
    windows = trial.read_atlas()
    prior = json.loads((trial.RESULTS / "pair_origins.json").read_text(encoding="utf-8"))
    for record in prior["plants"]:
        ranks, layout, directions, slope = simultaneous.build_plant(windows, record)
        result = check_case(ranks, ranks, windows, layout, directions, slope, 0, deadline)
        assert result[0] == 0 and result[1] == 1
    primary = json.loads((trial.RESULTS / "trial.json").read_text(encoding="utf-8"))
    csv_bytes, json_bytes = trial.CSV.read_bytes(), trial.JSON.read_bytes()
    for path, data in ((trial.CSV, csv_bytes), (trial.JSON, json_bytes),
                       (trial.ATLAS, trial.ATLAS.read_bytes())):
        assert trial.digest(data) == primary["inputs_sha256"][str(path.relative_to(trial.ROOT))]
    sequences = trial.read_eye(csv_bytes)
    physical = replay.read_physical(csv_bytes, json_bytes)
    chart = primary["chart"]
    ranks = {name: [chart.index(x) for x in values[1:]] for name, values in sequences.items()}
    physical_ranks = {
        name: [chart.index(slot["value"]) for slot in slots[1:]]
        for name, (_, slots, _) in physical.items()
    }

    candidates = eye_candidates(ranks, physical_ranks, windows, audit)
    statuses, branch_counts = Counter(), Counter()
    compatible, first_examples = [], {}
    digest = hashlib.sha256()
    omissions = [sum(1 << i for i in rows)
                 for n in range(BUDGET + 1) for rows in combinations(range(len(windows)), n)]
    covered = 0
    for mode, layout, directions, slope, forced in candidates:
        try:
            result = check_case(ranks, physical_ranks, windows, layout, directions, slope, forced, deadline)
        except TimeoutError:
            break
        removed, branches, largest, checks = result
        key = f"{slope:+d}/{bits(forced)}"
        branch_counts[branches] += 1
        status = "empty" if removed is None else "necessary_condition_only"
        statuses[f"{key}/{status}"] += 1
        record = {"origins_mask": mode, "directions": directions, "slope": slope, "forced_mask": forced,
                  "removed_mask": removed, "nodes": branches, "largest_witness": largest,
                  "certificates": checks}
        digest.update((json.dumps(record, sort_keys=True) + "\n").encode())
        if audit:
            assert removed is None
            covered += audit_cover(omissions, forced, checks)
        if removed is not None:
            compatible.append({k: v for k, v in record.items() if k != "certificates"})
        first_examples.setdefault(f"{key}/{status}", record)
    complete = sum(statuses.values())
    receipt = {
        "started_utc": started, "complete_utc": trial.utc(),
        "runtime_seconds": time.perf_counter() - timer,
        "cpu_seconds": time.process_time() - started_cpu,
        "command": "python3 -B scripts/work/W156/omit_rows.py" + (" --audit" if audit else ""),
        "tiny_omission_controls": tiny, "supplied_plant_checks": len(prior["plants"]),
        "cpu_cap": CAP, "initial_candidates": len(candidates), "complete": complete,
        "unfinished": len(candidates) - complete,
        "initial_by_slope_and_failures": dict(Counter(f"{s:+d}/{bits(f)}" for _, _, _, s, f in candidates)),
        "result_counts": dict(statuses), "branch_count_histogram": dict(sorted(branch_counts.items())),
        "certificate_chain_sha256": digest.hexdigest(),
        "compatible": compatible, "first_examples": first_examples,
    }
    if audit:
        original = json.loads((trial.RESULTS / "omit_rows.json").read_text(encoding="utf-8"))
        for field in ("complete", "unfinished", "result_counts", "certificate_chain_sha256"):
            assert receipt[field] == original[field]
        receipt["independent_omissions_covered"] = covered
        trial.save_json(trial.RESULTS / "omit_audit.json", receipt)
    else:
        trial.save_json(trial.RESULTS / "omit_rows.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key not in {"compatible", "first_examples"}},
                     indent=2))


if __name__ == "__main__":
    main()
