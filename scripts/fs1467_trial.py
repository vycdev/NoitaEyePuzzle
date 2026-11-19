"""Validate one frontier change and compare it against the pinned opened cases."""
import sys

import fs1467_build as build
import fs1467_run as run
import fs1467_toys as toys
import fs1467_trace as trace

OUT, WORK, guard = run.OUT, run.WORK, run.guard
CAP = trace.CAP


def case_results(completed, *, grade=True, verifier=None):
    cases = {}
    for label, child, readers in completed:
        result = run.summarize(label, CAP, child, readers, grade=grade)
        if verifier is not None:
            result["trace"] = trace.reconstruct(label, child[1], verifier, readers)
        cases[label] = result
    return cases


def stage2():
    # Import only after the verdict selects a single change.
    from fs1467_fix import VERDICT, apply_fix, description

    verdict = run.load(OUT / "STAGE1.json")
    assert verdict["status"] == "COMPLETE"
    verdicts = verdict["verdicts"]
    eligible = [case for case in run.STRIDE if verdicts[case] in ("COST", "ORDER")]

    def unread(case):
        evidence = verdict["cases"][case]["trace"]
        return 578 - evidence["suffix_letters"], evidence["first_failure"]["fate"] == "ranked out"

    chosen = max(eligible, key=unread)
    selected = verdicts[chosen]
    assert selected == VERDICT
    guard.checkpoint("STAGE2_START", verdict=selected, chosen_case=chosen,
                     unread_by_case={case: unread(case)[0] for case in eligible},
                     split_rule=run.pin(OUT / "SPLIT_RULE.json"))
    root = WORK / "build"
    fixed_source = root / "fixed.cpp"
    fixed_source.write_text(apply_fix(build.adapter_source().read_text()))
    fixed = root / "fixed"
    production = build.compile_cpp(fixed_source, fixed, root / "fixed_build")
    observed_source = root / "fixed_observer.cpp"
    observed_source.write_text(apply_fix(build.instrument(build.adapter_source().read_text())))
    observed = root / "fixed_observer"
    observer = build.compile_cpp(observed_source, observed, root / "fixed_observer_build")
    toy_rows = toys.check(fixed)
    guard.checkpoint("TOYS", cases=toy_rows, distinct_certificates=sum(r["distinct_certificates"] for r in toy_rows),
                     keys=sum(r["keys"] for r in toy_rows), floor=12, stride=12,
                     semantics="All distinct legal text certificates, retaining the production deduplication across keys.")

    completed = trace.trace_jobs([(case, WORK / "stage2" / case) for case in run.FLOOR],
                                 fixed, decisions=False)
    cases = case_results(completed)
    baseline = run.load(OUT / "STAGE0.json")["cases"]
    for case in run.FLOOR:
        old, new = baseline[case], cases[case]
        new["old_native_seconds"] = old["native"]["elapsed_seconds"]
        new["ratio"] = new["native"]["elapsed_seconds"] / new["old_native_seconds"]
        new["certificate_sets_match"] = new["certificate_text_set_sha256"] == old["certificate_text_set_sha256"]
        new["selected_text_matches"] = (new["grade"]["selected"] or {}).get("text_sha256") == old["grade"]["selected"]["text_sha256"]
    parity = all(row["certificate_sets_match"] and row["selected_text_matches"]
                 and row["grade"]["correct"] == 1027 and row["grade"]["equivalent"] for row in cases.values())
    guard.checkpoint("STAGE2", status="PASS" if parity else "STOP", method=description,
                     cases=cases, production=production, observer=observer, toys=run.pin(OUT / "TOYS.json"))
    if not parity:
        return

    guard.checkpoint("FIX_FREEZE", method=description, selected_verdict=selected,
                     pins=[production["source"], production["binary"], observer["source"], observer["binary"],
                           *[run.pin(run.ROOT / f"scripts/{name}") for name in
                             ("fs1467_fix.py", "fs1467_build.py", "fs1467_trial.py", "fs1467_trace.py",
                              "fs1467_trace.h", "fs1467_keypath.cpp", "fs1467_run.py", "fs1467_wide.h")]],
                     old_observer=verdict["observer"]["binary"],
                     evaluator=verdict["offline_verifier"]["binary"],
                     stage2=run.pin(OUT / "STAGE2.json"), protocol=run.pin(trace.PROTOCOL),
                     pilot_cases=run.STRIDE, native_cap=CAP, floor_max_ratio=1.25,
                     suffix_depth_gain=10, C1_floor=-2.46, blind_fix=True)


def stage3():
    freeze = run.load(OUT / "FIX_FREEZE.json")
    for row in [*freeze["pins"], freeze["old_observer"], freeze["evaluator"],
                freeze["stage2"], freeze["protocol"]]:
        run.verify_pin(row)
    guard.checkpoint("STAGE3_START", freeze=run.pin(OUT / "FIX_FREEZE.json"))
    old = run.ROOT / freeze["old_observer"]["path"]
    new = WORK / "build/fixed_observer"
    verifier = run.ROOT / freeze["evaluator"]["path"]
    cases = {}
    for case in run.STRIDE:
        jobs = [(case, WORK / "stage3" / case / arm, binary)
                for arm, binary in (("old", old), ("new", new))]
        arms = {}
        for label, child, readers in trace.trace_jobs(jobs, old):
            assert label == case
            arm = child[1].name
            result = run.summarize(label, CAP, child, readers)
            result["trace"] = trace.reconstruct(label, child[1], verifier, readers)
            arms[arm] = result
        cases[case] = arms
        run.write(WORK / "stage3_progress.json", cases)
    for arms in cases.values():
        old_row, new_row = arms["old"], arms["new"]
        arms["suffix_gain"] = new_row["trace"]["suffix_letters"] - old_row["trace"]["suffix_letters"]
        arms["exact_gain"] = (new_row["grade"]["correct"] == 1027 and new_row["grade"]["equivalent"]
                              and old_row["grade"]["correct"] != 1027)
    floor = run.load(OUT / "STAGE2.json")["cases"]
    speed = all(row["ratio"] <= 1.25 for row in floor.values())
    exact = any(row["exact_gain"] for row in cases.values())
    deeper = all(row["suffix_gain"] >= 10 for row in cases.values())
    any_prune = any("pruned" in row[arm]["trace"]["first_failure"]["fate"]
                    for row in cases.values() for arm in ("old", "new"))
    proceed = not any_prune and speed and (exact or deeper)
    guard.checkpoint("STAGE3", status="GO" if proceed else "PRUNE" if any_prune else "STOP",
                     cases=cases, floor_speed_pass=speed, exact_gain=exact, suffix_gain_both=deeper)


if __name__ == "__main__":
    run.setup()
    if sys.argv[1:] == ["stage2"]:
        stage2()
    elif sys.argv[1:] == ["stage3"]:
        stage3()
    else:
        raise SystemExit("usage: fs1467_trial.py stage2|stage3")
