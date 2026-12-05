"""Consolidate checked sources and replay physical upper witnesses by event order."""

from collections import Counter

from common import (
    ANCHOR, LABELS, OLD_RESULTS, RESULTS, check_witness, clause_set, cpu, encode, independent_base,
    load, prefix_check, reference, replay, save, sha, sha_formula, tapes,
)
from onehot import decode
from pysat.solvers import Minisat22
from search import CUTS, PHASES, archived, bounds, geometry, suffix


def optional(name):
    target = RESULTS / f"{name}.json"
    return load(target) if target.is_file() else {}


def witness_from(record):
    if record.get("origin") == "archive witness":
        path = OLD_RESULTS / "upper_witness.json"
        expected = load(OLD_RESULTS / "frontier.json")["compact_witness_sha256"]
    else:
        path = RESULTS / record["witness"]
        expected = record["witness_sha256"]
    assert sha(path) == expected
    witness = load(path)
    assert (witness["cutoff"], witness["phase"]) == (record["cutoff"], record["phase"])
    witness["chart"] = {int(g): c for g, c in witness["chart"].items()}
    assert set(witness["chart"]) == set(LABELS) and witness["chart"][ANCHOR] == 0
    return witness, expected


def event_scan(rows, witness):
    chart = witness["chart"]
    altered = unchanged = links = 0
    for key, row in rows.items():
        path = witness["states"][key]
        previous_missing = None
        for (_, triple), before, after in zip(row, path[:-1], path[1:], strict=True):
            counts = Counter(chart[g] for g in triple)
            if len(counts) == 3:
                assert before == after
                unchanged += 1
            else:
                assert sorted(counts.values()) == [1, 2]
                doubled = next(c for c, n in counts.items() if n == 2)
                missing = next(c for c in range(3) if c not in counts)
                assert [before, after] == [doubled, missing]
                if previous_missing is not None:
                    assert previous_missing == doubled
                    links += 1
                previous_missing = missing
                altered += 1
    return {"perfect": unchanged, "imperfect": altered, "imperfect_event_links": links}


def recheck_omissions(packet, physical_rows, receipt):
    for record in receipt.get("records", []):
        if record["status"] != "SAT":
            continue
        path = RESULTS / record["witness"]
        assert sha(path) == record["witness_sha256"]
        witness = load(path)
        omitted = set(witness["omitted_rows"])
        assert omitted == set(record["omitted_rows"])
        assert len(omitted) <= record["omissions_at_most"]
        assert not omitted.intersection(record["forced_included"])
        from_ledger = tapes(packet, 0, 61)
        assert from_ledger == physical_rows
        verified = {}
        for key, row in physical_rows.items():
            kept = tuple((start, triple) for start, triple in row if start != 61 or key not in omitted)
            if kept:
                verified[key] = kept
        witness["chart"] = {int(g): c for g, c in witness["chart"].items()}
        checked = replay(verified, witness["chart"], witness["states"])
        checked.update(prefix_check(verified, witness))
        assert checked == record["replay"]
        yield {"omitted_rows": sorted(omitted), "replay": checked, "witness": record["witness"]}


def main():
    start = cpu()
    packet, physical, hashes = reference()
    grid = geometry(packet, physical)
    stages = ("controls", "archive", "primary", "projection", "boundary", "native_replay",
              "replay_controls", "boundary_replay", "continuation", "fallback", "sensitivity",
              "witness_orbit", "fixed_chart", "nearby_charts")
    receipts = {name: optional(name) for name in stages}
    newest = [r for source in ("primary", "projection", "native_replay", "continuation", "fallback")
              for r in receipts[source].get("records", [])]
    records = archived(False) + newest
    interval, matrix = bounds(grid, records)
    qualified_interval = bounds(grid, archived() + newest)[0]
    lo, hi = interval
    assert hi is not None
    checked_positives = []
    for r in records:
        if r["status"] != "SAT":
            continue
        witness, digest = witness_from(r)
        phase, cutoff = r["phase"], r["cutoff"]
        assert suffix(grid[cutoff, phase], grid[58, phase])
        checks = check_witness(packet, physical, phase, cutoff, witness)
        events = event_scan(grid[cutoff, phase], witness)
        assert events["perfect"] == checks["unchanged"] and events["imperfect"] == checks["changed"]
        checked_positives.append({"phase": phase, "cutoff": cutoff, "witness_sha256": digest,
                                  **checks, **events,
                                  "class_sizes": [list(witness["chart"].values()).count(c)
                                                  for c in range(3)]})
    cases = {}
    for c in CUTS:
        cases[c] = {}
        for p in PHASES:
            source = matrix[c][p]
            cases[c][p] = {"triplets": sum(map(len, grid[c, p].values())),
                           "status": source["status"] if source else "UNKNOWN",
                           "source": source}
    possible_first = [
        c for c in range((lo if lo is not None else 57) + 1, hi + 1)
        if any(grid[c, p] != grid[c - 1, p]
               and (matrix[c][p] is None or matrix[c][p]["status"] == "SAT") for p in PHASES)
    ]
    assert hi in possible_first
    exact = lo is not None and hi == lo + 1
    upper_source = next(r for r in matrix[hi].values() if r and r["status"] == "SAT")
    phase = upper_source["phase"]
    upper, _ = witness_from(upper_source)
    kept = grid[hi, phase]
    assert suffix(kept, grid[upper["cutoff"], phase])
    upper["states"] = {key: upper["states"][key][-(len(row) + 1):] for key, row in kept.items()}
    upper["cutoff"] = hi
    upper_replay = check_witness(packet, physical, phase, hi, upper)
    upper_replay.update(event_scan(kept, upper))
    original, variables, flags, states = encode(tapes(packet, phase, hi))
    second_formula, second_variables = independent_base(kept)
    assert variables == second_variables and clause_set(original) == clause_set(second_formula)
    with Minisat22(bootstrap_with=second_formula) as kernel:
        fixed_chart = [flags[g][c] for g, c in upper["chart"].items()]
        assert kernel.solve(assumptions=fixed_chart)
        matched = decode(kernel.get_model(), flags, states)
        assert matched["chart"] == upper["chart"]
    old_model_replay = check_witness(packet, physical, phase, hi, matched)
    assert old_model_replay == {k: upper_replay[k] for k in old_model_replay}
    upper_target = RESULTS / "accepted_upper.json"
    save(upper_target, upper)
    if exact:
        assert all(matrix[lo][p]["status"] == "UNSAT" for p in PHASES)
    outcomes = {"inputs": hashes, "rechecked_bounds": interval,
                "with_w374_certificates": qualified_interval, "exact_cutoff": hi if exact else None,
                "possible_first_cutoffs": possible_first,
                "cases": cases, "positive_rechecks": checked_positives,
                "sensitivity_replayed": list(recheck_omissions(packet, grid[61, 0], receipts["sensitivity"])),
                "accepted_upper": {"path": upper_target.name, "sha256": sha(upper_target),
                                   "source": upper_source, "replay": upper_replay,
                                   "unguarded_replay": old_model_replay,
                                   "unguarded_formula_sha256": sha_formula(original)},
                "stage_cpu_seconds": {name: r.get("cpu_seconds", 0) for name, r in receipts.items()}}
    incomplete = optional("uncredited_attempts")
    omissions = receipts["sensitivity"].get("omitted_bounds")
    if omissions:
        lower, upper = omissions
        fixed = receipts["fixed_chart"].get("fixed_chart_minimum_omissions", upper)
        near = receipts["nearby_charts"].get("minimum_omissions_found", upper)
        outcomes["possible_minimum_omissions"] = [lower + 1, min(upper, fixed, near)]
        assert outcomes["possible_minimum_omissions"][0] <= outcomes["possible_minimum_omissions"][1]
    outcomes["stage_cpu_seconds"].update(incomplete.get("cpu_seconds_by_attempt", {}))
    outcomes["stage_cpu_seconds"]["final_audit"] = cpu() - start
    outcomes["recorded_cpu_seconds"] = sum(outcomes["stage_cpu_seconds"].values())
    assert outcomes["recorded_cpu_seconds"] < 4200
    save(RESULTS / "frontier.json", outcomes)
    print("checked bounds", interval, "possible first cutoffs", possible_first,
          "exact", outcomes["exact_cutoff"], flush=True)


if __name__ == "__main__":
    main()
