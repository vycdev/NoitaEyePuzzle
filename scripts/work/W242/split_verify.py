"""Independently verify the mask closures behind selected split forecasts."""

import argparse
import itertools
import json
import resource
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter, process_time

import work as w
import independent as ind
import replicate
import shared as s
import verify
from pysat.card import CardEnc, EncType

CAP = 48


def projected_formula(sizes, training, phase):
    """Literal membership count transitions with independent cardinality encoding."""
    n = sum(sizes)
    top = n
    clauses = []
    for body in training:
        top += 1
        incoming = top
        for start in range(phase, len(body) - 2, 3):
            triple = body[start:start+3]
            glyphs = sorted(set(triple))
            top += 1
            outgoing = top
            for values in itertools.product((0, 1), repeat=len(glyphs)):
                assignment = dict(zip(glyphs, values))
                count = sum(assignment[g] for g in triple)
                prefix = [-g-1 if assignment[g] else g+1 for g in glyphs]
                for before, after in itertools.product((0, 1), repeat=2):
                    if count != 1 + before - after:
                        clauses.append([*prefix, -incoming if before else incoming, -outgoing if after else outgoing])
            incoming = outgoing
    return clauses + CardEnc.equals(list(range(1, n+1)), bound=sizes[2], top_id=top,
                                    encoding=EncType.totalizer).clauses


def projection_check(training, phase, masks, deadline):
    clauses = projected_formula(s.SIZES, training, phase)
    clauses.extend([-g-1 for g in members] for members in masks)
    with ind.Glucose42(bootstrap_with=clauses) as solver:
        guard = solver.nof_vars() + 1
        solver.add_clause([guard])
        result = ind.query(solver, guard, deadline)
        if result == "sat":
            mask = [g-1 for g in solver.get_model() if 1 <= g <= sum(s.SIZES)]
            return {"status": result, "members": mask}
        return {"status": result}


def mask_check(training, phase, windows, ruled_out, masks, end):
    labels, formula, _ = ind.deterministic_model(s.SIZES, training, phase)
    with ind.Glucose42(bootstrap_with=formula) as solver:
        encoding = ind.EqualityLinks(labels, solver.nof_vars(), solver)
        conditions = [encoding.link(windows[i]) * (1 if v else -1) for i, v in ruled_out]
        assumption = -encoding.conjunction([-value for value in conditions]) if conditions else None
        rows = []
        for i, members in enumerate(masks or [None]):
            pins = [] if members is None else [labels[g][2] for g in members]
            if assumption is not None:
                pins.append(assumption)
            guard = encoding.conjunction(pins)
            now = process_time()
            share = max(0, end-now) / (max(1, len(masks))-i)
            result = ind.query(solver, guard, now+share)
            assert result != "sat", (phase, members, ruled_out)
            rows.append(result)
    return rows


def worker():
    resource.setrlimit(resource.RLIMIT_CPU, (CAP, CAP))
    task = json.load(sys.stdin)
    training, arms, phases = task["training"], task["arms"], task["phases"]
    result = []
    for j, phase in enumerate(phases):
        p = phase["p"]
        now = process_time()
        end = now + max(0, CAP-0.4-now) / (len(phases)-j)
        item = {"p": p, "mask_checks": []}
        if phase["projected"]:
            projected_end = min(end, process_time()+(end-now)*(0.65 if phase["masks"] else 1))
            proof = projection_check(training, p, phase["masks"], projected_end)
            assert proof["status"] != "sat", (task["serial"], p, proof)
            item["projection"] = proof["status"]
        if phase["masks"] or not phase["projected"]:
            item["mask_checks"] = mask_check(training, p, verify.direct_windows(arms, p),
                                              phase["polarity"], phase["masks"], end)
        result.append(item)
    json.dump({"cpu_seconds": process_time(), "phases": result}, sys.stdout, separators=(",", ":"))


def run_job(pair):
    key, payload = pair
    result = w.launch("worker", payload, CAP, script=w.HERE / "split_verify.py")
    print(f"Mask replay {key}: {result['cpu_seconds']:.2f} CPU s", flush=True)
    return key, result


def direct_projected(training, phase, members):
    for body in training:
        drift = [0]
        for i in range(phase, len(body) - 2, 3):
            drift.append(drift[-1] + sum(g in members for g in body[i:i+3]) - 1)
        if max(drift) - min(drift) > 1:
            return False
    return True


def tiny():
    from experiment import tiny_cases
    count = 0
    for sizes, training in tiny_cases():
        for phase in range(3):
            clauses = projected_formula(sizes, training, phase)
            with ind.Glucose42(bootstrap_with=clauses) as solver:
                for members in itertools.combinations(range(sum(sizes)), sizes[2]):
                    assert solver.solve(assumptions=[g+1 for g in members]) == direct_projected(training, phase, members)
                    count += 1
    return count


def run(which):
    start, wall = s.utc(), perf_counter()
    if which == "original":
        tasks = s.checked(w.bulk("tasks"), w.inputs()["tasks"])
        results = s.checked(w.bulk("split"), s.load(w.receipt("split_seal"))["forecasts"])
        predictor = results["packets"]
    else:
        tasks = s.checked(replicate.bulk("tasks"), replicate.inputs()["tasks"])
        predictor = {key: pair["split"] for key, pair in replicate.forecasts()["packets"].items()}
    suffix = f"split_mask_{which}"
    protocol = w.GENERATED / f"{suffix}_protocol.md"
    with protocol.open("xb") as dst:
        dst.write(w.NOTE.read_bytes())
    s.save(w.receipt(f"{suffix}_freeze"), {"utc": start, "note": s.record(protocol),
                                            "source": s.record(w.HERE / "split_verify.py"), "cap": CAP})
    tinier = tiny()
    jobs = {}
    for key, solved in predictor.items():
        predictions = solved.get("predictions", verify.UNKNOWN)
        if predictions[:12].count("forced_true") < 8:
            continue
        phases = []
        for p, row in enumerate(solved["phases"]):
            batch = row["individual"]["ruled_out"]
            polarity = [(int(i), val) for i, val in batch.items() if predictions[int(i)] in ("forced_true", "forced_false")]
            if row["status"] == "unsat" or polarity:
                phases.append({"p": p, "projected": row["projected_end"] == "unsat",
                               "masks": [m["members"] for m in row["mask_checks"]], "polarity": polarity})
        assert len(phases) == 3, (key, phases)
        jobs[key] = {**tasks[key], "serial": key, "phases": phases}
    with ThreadPoolExecutor(max_workers=2) as pool:
        replayed = dict(pool.map(run_job, jobs.items()))
    totals = Counter()
    for result in replayed.values():
        phases = result.get("phases", [])
        all_closed = bool(phases)
        for row in phases:
            if "projection" in row:
                totals[f"projection_{row['projection']}"] += 1
            all_closed &= row.get("projection", "unsat") == "unsat"
            for status in row["mask_checks"]:
                totals[f"exact_slice_{status}"] += 1
                all_closed &= status == "unsat"
        totals["all_phase_replays"] += all_closed
        totals["hard_caps"] += result.get("hard_cap", False)
    s.save(w.receipt(suffix), {"start": start, "ended": s.utc(), "wall_seconds": perf_counter()-wall,
                                "tiny_single_class_masks": tinier, "totals": dict(totals), "packets": replayed})
    print(dict(totals), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("original", "replica", "worker"))
    stage = parser.parse_args().stage
    if stage == "worker":
        worker()
    else:
        run(stage)
