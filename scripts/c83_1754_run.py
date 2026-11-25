"""Run COPY83's opened 83-card practice comparisons."""

from pathlib import Path
import sys

from c83_1754_runtime import WORK, OUT, checkpoint, check_footprint, deadline, run_worker, sync_write
from ft1578_runtime import awake, environment, interruptible, pin, read


def opened(tag):
    row = read(OUT / "OPENED_INTAKE.json")[tag]
    assert row["copy_audit"]["windows"] == 18
    return {field: item["copy"]["path"] for field, item in row["files"].items()}


def joint(label, files, windows, cpu=1800, **options):
    output = WORK / "joint" / label
    spec = {field: files[field] for field in ("packet", "root", "proposal") if field in files}
    spec.update(windows=windows, **options)
    request = output / "REQUEST.json"
    sync_write(request, spec)
    end = deadline()
    timing = run_worker(label, ("joint", request, output, cpu, end), cpu, end)
    state = read(output / "PROGRESS.json") or {}
    fields = ("status", "reason", "cpu_seconds", "build_cpu_seconds", "formula", "topology", "clauses",
              "initial_fixed_rows", "fixed_rows", "counters", "closed_mass", "completed_queries")
    result = {key: state[key] for key in fields if key in state}
    if timing["status"] != "FINISHED":
        result["worker_phase"] = state.get("status")
        result["status"] = timing["status"]
    samples = [line.split() for line in Path(timing["log"]["path"]).read_text().splitlines()
               if line.startswith("FORMULA ")]
    result["last_clause_checkpoint"] = dict(clauses=int(samples[-1][1]), variables=int(samples[-1][2]),
                                            family=samples[-1][3]) if samples else None
    result["timing"] = timing
    result["surviving_branches"] = len(state.get("surviving_branches", []))
    witness = output / "witness_0.json"
    result["witness"] = pin(witness) if witness.exists() else None
    if witness.exists():
        from nj1606_common import grade

        packet, answer = map(read, (files["packet"], files["answer"]))
        key = read(witness)["key"]
        if label.startswith(("near-", "far-")):
            from nj1606_common import replay

            result["replay"] = replay(packet, key, "L1249")
        else:
            scored = grade(packet, answer.get("key", answer), key, "L1249")
            grade_fields = ("correct", "total", "hidden_correct", "hidden", "residuals",
                            "ciphertext_equivalent", "messages", "forward", "decoded", "reverse", "text_sha256")
            result["grade"] = {field: scored[field] for field in grade_fields}
            result["grade"]["qualifies"] = scored["correct"] >= 1007 and scored["messages"] == 9
    return checkpoint(f"CASE_{label}", **result)


def stage0(*, replayed_proposal=False):
    deadline()
    checkpoint("STAGE0_START", status="RUNNING", footprint_limit_bytes=5 << 30)
    end = deadline()
    exact_path = OUT / "COMPACT_EXACTNESS.json"
    if not exact_path.exists():
        exact = run_worker("exactness", ("exactness",), 90, end)
        assert exact["status"] == "FINISHED", exact
    assert read(exact_path)["status"] == "PASS"
    label = "en720-proposal-check" if replayed_proposal else "en720-windows"
    regression = joint(label, opened("open-en720"), True, 300 if replayed_proposal else 1800,
                       check_proposal=replayed_proposal)
    ok = bool(regression["witness"])
    return checkpoint("STAGE0", status="PASS" if ok else "REGRESSION_MISS", exactness=pin(exact_path),
                      regression=regression, regression_proposal_membership=replayed_proposal)


def oracle(files, paired):
    """Open-case diagnostics use the answer after the two paired searches."""
    packet, guess, answer = (read(files[name]) for name in ("packet", "proposal", "answer"))
    answer = answer.get("key", answer)
    used = sorted({x for body in answer["plaintext"] for x in body[:-1] if x})
    wrong_reset = [i for i, (a, b) in enumerate(zip(guess["q"], answer["q"], strict=True)) if a != b]
    wrong_rows = [x for x in used if guess["T"][x] != answer["T"][x]]
    absent = [x for x in used if answer["T"][x] not in guess["rankings"][x]]
    assert set(absent) <= set(wrong_rows)
    by_arm = {}
    for arm, result in paired.items():
        fixed = result.get("initial_fixed_rows")
        rows = {}
        for x in absent:
            if fixed is None:
                rows[x] = "root-unavailable"
            elif str(x) not in fixed:
                rows[x] = "not-fixed-by-root-propagation"
            else:
                assert fixed[str(x)] == answer["T"][x]
                rows[x] = "planted-row-fixed"
        by_arm[arm] = rows
    return dict(supplied_letters=sum(x is not None for body in packet["crib"] for x in body),
                wrong_reset_slots=wrong_reset, wrong_used_rows=wrong_rows, used_rows=used,
                absent_rows=absent, root_propagation=by_arm)


def run_null_inputs(parent):
    from c83_1754_packets import NULL_SEEDS, null_case, roots

    results = {}
    for kind in ("near", "far"):
        deadline()
        label = f"{kind}-630"
        paths, audit = null_case(label, parent["packet"], parent["answer"], kind, NULL_SEEDS[label])
        results[label] = audit | roots(paths, planted=False)
    return checkpoint("NULL_INPUTS", status="PASS", controls=results)["controls"]


def experiment():
    deadline()
    stage0_result = read(OUT / "STAGE0.json")
    assert stage0_result["status"] == "PASS", stage0_result["status"]
    checkpoint("STAGE1_START", status="RUNNING", budget_cpu_seconds_per_arm=1800, workers=1,
               order=["en630-windows", "en630-no-windows", "fi630-windows", "fi630-no-windows"])
    reduced = False
    cases = {}
    for lang in ("en", "fi"):
        files = opened(f"open-{lang}630")
        paired = {}
        for arm in ("windows", "no-windows"):
            label = f"{lang}630-{arm}"
            result = joint(label, files, arm == "windows", reduce_links=reduced)
            if result["status"] == "FOOTPRINT_CAP" and "clauses" not in result and not reduced:
                end = deadline()
                exact = run_worker("exactness-reduced", ("exactness", "reduced"), 90, end)
                assert exact["status"] == "FINISHED", exact
                reduced = True
                result = joint(f"{label}-reduced", files, arm == "windows", reduce_links=True)
            paired[arm] = result
            checkpoint("STAGE1_PROGRESS", status="RUNNING", cases=cases | {lang: paired})
            if result["status"] in {"FOOTPRINT_CAP", "ERROR", "AWAKE_CAP", "DISK_FLOOR"} and "clauses" not in result:
                checkpoint("STAGE1", status="BUILD_STOP", cases=cases | {lang: paired})
                return
        cases[lang] = paired | {"oracle": oracle(files, paired)}
        checkpoint("STAGE1_PROGRESS", status="RUNNING", cases=cases)
    checkpoint("STAGE1", status="COMPLETE", cases=cases, reduced=reduced)
    deadline()
    checkpoint("STAGE2_START", status="RUNNING", budget_cpu_seconds_per_null=1800, workers=1, proposal=None)
    controls = run_null_inputs(opened("open-en630"))
    results = {}
    for label in ("near-630", "far-630"):
        control = controls[label]
        files = {kind: control[kind]["path"] for kind in ("packet", "root", "answer")}
        result = joint(label, files, True, reduce_links=reduced)
        if result["status"] == "FOOTPRINT_CAP" and "clauses" not in result and not reduced:
            exact = run_worker("exactness-reduced", ("exactness", "reduced"), 90, deadline())
            assert exact["status"] == "FINISHED", exact
            reduced = True
            result = joint(f"{label}-reduced", files, True, reduce_links=True)
        results[label] = result
        checkpoint("STAGE2_PROGRESS", status="RUNNING", cases=results)
        if result["witness"]:
            checkpoint("STAGE2", status="LEGAL_NULL_KEY", cases=results)
            return
        if result["status"] in {"FOOTPRINT_CAP", "ERROR", "DISK_FLOOR", "AWAKE_CAP"} and "clauses" not in result:
            checkpoint("STAGE2", status="BUILD_STOP", cases=results)
            return
    acceptable = {"PROVED_KEYLESS", "CAPPED", "CPU_CAP", "FOOTPRINT_CAP"}
    qualifies = any(arm.get("grade", {}).get("qualifies", False)
                    for case in cases.values() for arm in (case["windows"], case["no-windows"]))
    nulls_clear = all(result["status"] in acceptable for result in results.values())
    checkpoint("STAGE2", status="COMPLETE" if nulls_clear else "RESOURCE_OR_WORKER_STOP", cases=results)
    if qualifies and nulls_clear:
        from c83_1754_v4w import stage3

        stage3(reduced)
    else:
        checkpoint("STAGE3", status="NOT_ADMITTED", qualified_630_read=qualifies,
                   both_nulls_keyless_or_search_capped=nulls_clear)


def worker(memory, mode, *args):
    check_footprint(int(memory))
    if mode == "exactness":
        from c83_1754_exactness import check

        check(reduce_links=bool(args))
    elif mode == "joint":
        from c83_1754_solver import solve_case
        from jp1746_checks import geometry

        request, output, cpu, end = args
        solve_case(read(request), Path(output), geometry(), cpu_budget=float(cpu) - 1, wall=float(end))
    elif mode in {"v4w-proposal", "v4w-reader"}:
        from c83_1754_v4w import work

        work(mode, *args)
    else:
        raise ValueError(mode)


if __name__ == "__main__":
    mode, *args = sys.argv[1:]
    if mode == "worker":
        worker(*args)
    else:
        environment((WORK / "tmp").resolve())
        interruptible()
        if mode == "stage0":
            stage0(replayed_proposal=bool(args))
        elif mode == "experiment":
            experiment()
        else:
            raise ValueError(mode)
