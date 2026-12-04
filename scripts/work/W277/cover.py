"""Reconcile both 14-set traversals and certify their remaining strict covers."""

from argparse import ArgumentParser
from collections import Counter
import time

from bags import ARMS, BitStarts, BULK, OUT, ROOT, csv_bodies, groups_at, physical_bodies
from bags import prior_certificates, read_json, signature, vectors, write_json
from finalcheck import physical_spread
from interface import bridge_cases, clause_menu, condition, integer_bound, labels, load_menu
from interface import mask, proof_check, solve_residual
from replay import spread_at_prefixes
from tighten import reduce_case, replay_reduction


def audit(rows, bodies, groups, spread=spread_at_prefixes):
    sizes = [len(bag) for bag, lead, _ in rows if lead == 2]
    assert len(rows) == 27 and sorted(sizes) == [4, 5, 5]
    assert sorted(a for bag, _, _ in rows for a in bag) == list(range(83))
    states = rejected = 0
    for bag, lead, starts in rows:
        assert 1 <= len(bag) <= 5 and lead in (1, 2)
        assert len(starts) == len(groups)
        for group, start in zip(groups, starts, strict=True):
            assert min(start) == 0 and max(start) <= lead
            for panel in group:
                assert spread(bodies[panel], bag, start) <= lead
                states += 1 + len(bodies[panel])
        if lead == 2:
            impossible = next((group for group in groups if not any(
                all(spread(bodies[p], bag, start) <= 1 for p in group)
                for start in vectors(len(bag), 1))), None)
            assert impossible is not None
            rejected += len(vectors(len(bag), 1))
    return {"class_prefix_states": states, "lead_one_starts_exhausted": rejected}


def witness(strict, broad, bodies, csv, groups):
    oracle = BitStarts(bodies, 83, groups, float("inf"))
    rows = []
    for lead, catalog in ((1, strict), (2, broad)):
        for bag in sorted(map(tuple, catalog)):
            choices = vectors(len(bag), lead)
            starts = []
            for domain in oracle.domains(bag, lead):
                assert domain
                starts.append(choices[(domain & -domain).bit_length() - 1])
            rows.append((bag, lead, starts))
    return {"bags": rows, "physical": audit(rows, bodies, groups, physical_spread), "csv": audit(rows, csv, groups)}


def checked_frontier(arm):
    first = read_json(OUT / f"menu_{arm}_physical.json")
    second = read_json(OUT / f"menu_{arm}_csv.json")
    for field in ("groups", "signature", "sha256", "all_strict_sha256", "strict_counts",
                  "retained_strict", "eligible", "exceptional_menu", "exceptional_counts",
                  "demoted", "actual_weight_capacities", "capacity_lower_bounds"):
        assert first[field] == second[field], field
    for suffix in (".txt", "_strict.json"):
        assert (BULK / f"{arm}_physical{suffix}").read_bytes() == (
            BULK / f"{arm}_csv{suffix}").read_bytes()
    forward = read_json(OUT / f"forward_{arm}.json")
    union = read_json(OUT / f"join_{arm}.json")
    assert forward["status"] == "CLASSIFIED" and forward["frontier_complete"]
    keys = ("loose_candidates", "weight_pass", "exceptional_pass")
    projection = [{k: row[k] for k in ("mask", "count", "union", "intersection")}
                  for row in union["patterns"]]
    assert all(forward[k] == union[k] for k in keys)
    assert forward["patterns"] == projection
    if arm == "independent":
        old = ROOT / "results/work/W257"
        old_forward = read_json(old / "classify.json")
        old_union = read_json(old / "join_patterns.json")
        assert all(forward[k] == old_forward[k] and union[k] == old_union[k] for k in keys)
        assert old_forward["patterns"] == projection and old_union["patterns"] == union["patterns"]
    return first, union


def integer_floor(arm, summary):
    certs, _ = prior_certificates(summary["signature"])
    largest = max(range(len(certs)), key=summary["capacity_lower_bounds"].__getitem__)
    w = certs[largest]["weights"]
    cap = summary["actual_weight_capacities"][largest]
    strict = read_json(BULK / f"{arm}_csv_strict.json")
    assert cap == max(sum(w[a] for a in bag) for bag in strict)
    floor = (sum(w) + cap - 1) // cap
    assert floor == summary["capacity_lower_bounds"][largest] and floor >= 38
    return {"index": largest, "weights": w, "capacity": cap, "total": sum(w), "floor": floor,
            "equivalent_all_strict_bags_at_14": 24 + 14}


def classify(arm, utc, cpu, conflicts):
    start = time.process_time()
    deadline = start + cpu
    summary, joined = checked_frontier(arm)
    strongest = integer_floor(arm, summary)
    snapshot = {"utc": utc, "arm": arm, "verified_strict_floor": strongest}
    patterns = {row["mask"]: row for row in joined["patterns"]}
    if strongest["floor"] > 38 or not patterns:
        snapshot.update(patterns=[dict(row, grade="REFUTED") for row in patterns.values()],
                        rosters={"REFUTED": joined["exceptional_pass"]},
                        proof="integer_floor" if strongest["floor"] > 38 else "empty_frontier",
                        cpu_seconds=time.process_time() - start)
        write_json(OUT / f"cover_{arm}.json", snapshot)
        print(arm, snapshot["proof"], snapshot["rosters"], flush=True)
        return
    n, slots, sizes, optional, weights, strict, broad = load_menu(BULK / f"{arm}_csv.txt")
    only, residuals, counts = bridge_cases(n, slots, sizes, optional, strict, joined, weights, broad)
    optional_set = set(optional)
    option_bits = {a: 1 << p for p, a in enumerate(joined["interface_labels"])}
    compatible = {p: {} for p in patterns}
    for original, entries in residuals.items():
        for bridges, _ in entries:
            used = set(a for bag in bridges for a in bag if a in optional_set)
            occupied = sum(option_bits[a] for a in used)
            for pattern in patterns:
                if not occupied & pattern:
                    compatible[pattern].setdefault(original, bridges)

    physical, csv = physical_bodies(), csv_bodies()
    assert physical == csv and signature(physical) == summary["signature"]
    groups = groups_at(physical, ARMS[arm])
    source_positives = {}
    if arm == "independent":
        seeds = read_json(ROOT / "results/work/W257/eye_witness.json")["witness"]
        old_strict = [tuple(bag) for bag, lead, _ in seeds if lead == 1]
        old_broad = [tuple(bag) for bag, lead, _ in seeds if lead == 2]
        baseline = witness(old_strict, old_broad, physical, csv, groups)
        assert set(old_strict) <= set(strict) and set(old_broad) <= set(broad)
        inner = [bag for bag in old_strict if not optional_set.intersection(bag)]
        source_positives[mask(a for bag in inner for a in bag)] = inner
        snapshot["prior_witness_replay"] = baseline

    rejects, conditioned = set(), {}
    reduced_rows = []
    for remainder in sorted(residuals):
        if time.process_time() >= deadline:
            break
        rest, need, columns, forced, err = condition(remainder, counts["residual_slots"], only)
        if err is not None:
            # Replay the forced-prefix chain directly on the physical catalog's incidence.
            catalog = [set(bag) for _, bag in only if mask(bag) & remainder == mask(bag)]
            left = set(labels(remainder))
            for pivot, bag in forced:
                options = [row for row in catalog if pivot in row and row <= left]
                assert options == [set(bag)]
                left.difference_update(bag)
            assert left == set(labels(rest)) and need == counts["residual_slots"] - len(forced)
            if err[0] == "unsupported":
                assert err[1] in left and not any(err[1] in row and row <= left for row in catalog)
            elif err[0] == "size":
                assert need < 0 or not need <= len(left) <= 5 * need
            elif err[0] == "empty":
                assert not left and need == 0
                source_positives[remainder] = [bag for _, bag in forced]
                continue
            else:
                raise AssertionError(err)
            rejects.add(remainder)
            reduced_rows.append({"residual": list(labels(remainder)), "reason": err})
        else:
            conditioned[remainder] = rest, need, columns, forced

    def grade_patterns():
        good, bad, unknown = {}, [], []
        for pattern, mapping in compatible.items():
            support = min((original for original in mapping if original in source_positives),
                          default=None)
            if support is not None:
                good[pattern] = support
            elif rejects.issuperset(mapping):
                bad.append(pattern)
            else:
                unknown.append(pattern)
        return good, bad, unknown

    todo = set(conditioned) - source_positives.keys()
    while todo and time.process_time() < deadline - 8:
        _, _, unknown = grade_patterns()
        choices = Counter()
        for pattern in unknown:
            for remainder in compatible[pattern]:
                if remainder in todo:
                    choices[remainder] += patterns[pattern]["count"]
        if not choices:
            break
        original = min(choices, key=lambda a: (-choices[a], len(conditioned[a][2]), a))
        todo.remove(original)
        rest, need, columns, initial = conditioned[original]
        bound, _ = integer_bound(rest, need, columns)
        record = {"residual": list(labels(original)), "core_columns": len(columns)}
        if bound is not None:
            w = dict(zip(labels(rest), bound["weights"], strict=True))
            assert max(1, max(sum(w[a] for a in bag) for _, bag in columns)) == bound["capacity"]
            assert sum(w.values()) > need * bound["capacity"]
            rejects.add(original)
            record.update(grade="REFUTED", reason="integer_weight", core=list(labels(rest)),
                          slots=need, weights=bound)
        else:
            proof = BULK / f"{arm}_{len(reduced_rows):03d}.drup"
            decision, selected = solve_residual(rest, need, columns, conflicts, proof, deadline)
            record.update(decision)
            if decision["grade"] == "UNKNOWN" and time.process_time() < deadline - 30:
                core, left, shrunk, extra, anchor, trace, error = reduce_case(rest, need, columns)
                # Revalidate reductions before any solver result makes use of them.
                premise = replay_reduction(rest, need, columns, trace)
                record["trace"] = trace
                if error in ("weight", "clique") and premise[-1] == error:
                    decision = {"grade": "REFUTED", "reason": error}
                elif error in ("size", "unsupported", "column_count"):
                    checked = condition(premise[0], premise[1], premise[2])
                    if checked[-1] is not None and checked[-1][0] != "empty":
                        decision = {"grade": "REFUTED", "reason": checked[-1]}
                    elif len(checked[2]) < checked[1]:
                        decision = {"grade": "REFUTED", "reason": "column_count"}
                elif error == "empty" and not core and not left:
                    decision, selected = {"grade": "SAT"}, []
                    initial = [*initial, *extra]
                elif error is None:
                    assert premise == (core, left, shrunk, anchor, None)
                    decision, selected = solve_residual(core, left, shrunk, conflicts, proof,
                                                        deadline, anchor)
                    rest, need, columns = core, left, shrunk
                    initial = [*initial, *extra]
                else:
                    assert decision["grade"] == "UNKNOWN"
                record.update(decision)
            else:
                anchor = 0
            if decision["grade"] == "SAT":
                chosen = [*(bag for _, bag in initial), *selected]
                assert sorted(a for bag in chosen for a in bag) == list(labels(original))
                assert len(chosen) == counts["residual_slots"]
                source_positives[original] = chosen
            elif decision["grade"] == "REFUTED":
                if "rup_steps" in decision:
                    clauses = clause_menu(rest, need, columns, anchor)
                    assert proof_check(clauses, proof.read_text().splitlines()) == decision["rup_steps"]
                rejects.add(original)
        reduced_rows.append(record)
        print(arm, record.get("grade"), len(reduced_rows), len(columns), choices[original], flush=True)

    good, bad, unknown = grade_patterns()
    results, roster_counts = [], Counter()
    for pattern, row in patterns.items():
        if pattern in good:
            original = good[pattern]
            bridges = compatible[pattern][original]
            exceptions = row["bags"]
            occupied = {a for bag in [*bridges, *exceptions] for a in bag}
            singletons = [(a,) for a in sorted(set(optional) - occupied)]
            selected = [*bridges, *source_positives[original], *singletons]
            assert set(selected) <= set(strict)
            grade = "FEASIBLE"
            row = dict(row, witness=witness(selected, exceptions, physical, csv, groups))
        else:
            grade = "REFUTED" if pattern in bad else "UNKNOWN"
        results.append(dict(row, grade=grade, compatible_residuals=len(compatible[pattern])))
        roster_counts[grade] += row["count"]
    assert sum(roster_counts.values()) == joined["exceptional_pass"]
    snapshot.update(patterns=results, rosters=roster_counts, residual_counts=counts,
                    residual_proofs=reduced_rows, cpu_seconds=time.process_time() - start)
    write_json(OUT / f"cover_{arm}.json", snapshot)
    print(arm, dict(roster_counts), snapshot["cpu_seconds"], flush=True)


def main():
    parser = ArgumentParser()
    parser.add_argument("arm", choices=ARMS)
    parser.add_argument("--utc", required=True)
    parser.add_argument("--cpu", default=300, type=float)
    parser.add_argument("--conflicts", default=18000, type=int)
    args = parser.parse_args()
    classify(args.arm, args.utc, args.cpu, args.conflicts)


if __name__ == "__main__":
    main()
