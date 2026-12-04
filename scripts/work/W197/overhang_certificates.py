"""Complete every primary W197 overhang and exact-width rival and replay its chart."""

import argparse
import signal
from collections import Counter
from time import perf_counter, process_time

import endpoint_screen as model
from audit import literal_source, mismatch_counts
from witnesses import changed_equalities, complete, rows_from_jsonl

w177 = model.w177
CHALLENGES = model.WORK / "overhang_challenges.json"
GRADE = model.WORK / "overhang_grade.json"
SOLVED = model.WORK / "overhang_solved.jsonl"
REPORT = model.RESULTS / "overhang_certificates.json"


def prepare(stem="primary", restricted_mode=None):
    files = model.paths(stem)
    public, truths, sealed = (w177.read(files[k]) for k in ("public", "truth", "seal"))
    scored = w177.read(model.RESULTS / f"{stem}.json")
    assert scored["pins"] == {name: w177.digest(path) for name, path in files.items()}
    tasks, metadata = [], []
    for packet, predicted, truth, record in zip(public, sealed["packets"], truths["packets"], scored["packets"]):
        assert packet["id"] == predicted["id"] == truth["id"] == record["id"]
        if truth["arm"] != "two":
            continue
        periods = w177.PERIODS[truth["tuple_index"]]
        source = literal_source(packet["rows"], periods, truth["chart"])
        tracts = truth["tracts"]
        overhangs = {(i, j): (leg_mask, fixed_other) for i, j, leg_mask, fixed_other in record["overhangs"]}
        for i, j in predicted["table"][truth["tuple_index"]]:
            windows = [predicted["menus"][0][i], predicted["menus"][1][j]]
            strict = (i, j) in overhangs
            exact_width = all(proposed[2] == planted[2] for proposed, planted in zip(windows, tracts))
            if not (strict or exact_width and windows != tracts):
                continue
            mismatches = mismatch_counts(source, windows)
            if not any(mismatches):
                assert not strict
                continue
            masks = [mode for mode, choice in predicted["modes"].items()
                     if i in choice["admitted"][0] and j in choice["admitted"][1]]
            if restricted_mode is not None and (not strict or restricted_mode not in masks):
                continue
            leg_mask, fixed_other = overhangs.get((i, j), (0, False))
            case = {"id": len(tasks), "rows": packet["rows"], "periods": periods, "windows": windows}
            tasks.append(case)
            metadata.append({"id": case["id"], "packet": packet["id"], "indices": [i, j],
                             "tracts": tracts, "mask": leg_mask, "fixed_other": fixed_other,
                             "exact_width": exact_width, "mismatches": mismatches, "modes": masks})
    w177.write(CHALLENGES, tasks)
    w177.write(GRADE, {"challenges": w177.digest(CHALLENGES), "metadata": metadata})
    return {"declarations": len(tasks), "strict": sum(bool(r["mask"]) for r in metadata),
            "exact_width": sum(r["exact_width"] for r in metadata)}


def solve(chart_seed=202612032205000, bank_seed=202612032207000):
    tasks = w177.read(CHALLENGES)
    pin = w177.digest(CHALLENGES)
    assert not SOLVED.exists()
    started = process_time()

    def cap(_sig, _frame):
        raise SystemExit("900-second cumulative completion cap reached")

    signal.signal(signal.SIGPROF, cap)
    signal.setitimer(signal.ITIMER_PROF, 899.5)
    completed = 0
    try:
        for i, case in enumerate(tasks):
            assert case["id"] == i
            witness = complete(case, chart_seed + i, bank_seed + i)
            w177.append(SOLVED, {"pin": pin, **witness})
            completed += 1
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        print(w177.json.dumps({"completed": completed, "total": len(tasks),
                               "cpu_seconds": process_time() - started}))


def verify(stem="primary"):
    public = w177.read(CHALLENGES)
    grading = w177.read(GRADE)
    pin = w177.digest(CHALLENGES)
    assert grading["challenges"] == pin and len(grading["metadata"]) == len(public)
    truth_by_id = {r["id"]: r for r in w177.read(model.paths(stem)["truth"])["packets"]}
    outcomes = rows_from_jsonl(SOLVED)
    groups = {name: Counter() for name in (*model.MODES, "exact_width")}
    covered = {name: set() for name in groups}
    fixed_other = {name: set() for name in groups}
    rows = []
    for i, (case, expected) in enumerate(zip(public, grading["metadata"])):
        assert i == case["id"] == expected["id"]
        truth = truth_by_id[expected["packet"]]
        plant = literal_source(case["rows"], case["periods"], truth["chart"])
        assert mismatch_counts(plant, case["windows"]) == expected["mismatches"]
        assert not any(mismatch_counts(plant, truth["tracts"]))
        assert any(expected["mismatches"])
        strict = 0
        for leg, ((a, b, w), (pa, pb, pw)) in enumerate(zip(case["windows"], truth["tracts"])):
            if (a, b) == (pa, pb) and w > pw and expected["mismatches"][leg]:
                strict |= 1 << leg
        assert strict == expected["mask"]
        assert expected["fixed_other"] == bool(
            strict and any(proposed == tract for proposed, tract in zip(case["windows"], truth["tracts"])))
        assert expected["exact_width"] == all(proposed[2] == tract[2]
                                              for proposed, tract in zip(case["windows"], truth["tracts"]))
        found = outcomes[i] if i < len(outcomes) else {"status": "unrun"}
        if i < len(outcomes):
            assert found["pin"] == pin and found["id"] == case["id"]
        record = {"case": case, **expected, **found}
        if found["status"] == "witness":
            alternate = literal_source(case["rows"], case["periods"], found["chart"])
            assert not any(mismatch_counts(alternate, case["windows"]))
            support = set().union(*map(set, alternate))
            assert len(support) == found["support"] <= 27
            bank = sorted(support)
            bank.extend([cell for cell in w177.CUBE if cell not in support][:27 - len(bank)])
            assert len(bank) == len(set(bank)) == 27 and support <= set(bank)
            record["bank"] = bank
            record["changed_equalities"] = changed_equalities(plant, alternate)
            assert record["changed_equalities"] > 0
        row_groups = expected["modes"] if strict else ["exact_width"]
        for name in row_groups:
            groups[name][found["status"]] += 1
            if found["status"] == "witness":
                covered[name].add(expected["packet"])
                if expected["fixed_other"]:
                    fixed_other[name].add(expected["packet"])
        rows.append(record)
    summary = {"declarations": len(public), "statuses": dict(Counter(r["status"] for r in rows)),
               "by_mode": groups, "packets": {k: len(v) for k, v in covered.items()},
               "packets_other_leg_fixed": {k: len(v) for k, v in fixed_other.items()},
               "proposals": sum(record.get("proposals", 0) for record in rows)}
    w177.write(REPORT, {"challenge_sha256": pin, **summary, "witnesses": rows})
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "solve", "verify"))
    args = parser.parse_args()
    task = {"prepare": prepare, "solve": solve, "verify": verify}[args.stage]
    start = perf_counter()
    print(w177.json.dumps({"result": task(), "wall_seconds": perf_counter() - start}, indent=2))
