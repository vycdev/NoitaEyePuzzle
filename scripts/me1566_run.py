"""Bound and checkpoint the MUDDLEESCAPE synthetic comparisons."""
from pathlib import Path
from me1566_runtime import OUT, WORK, checkpoint, checked, pin, read, worker, write
from me1566_inputs import DEVELOPMENT, prepare_development


def stage0():
    checkpoint("STAGE0_START", status="RUNNING")
    try:
        inputs = read(OUT / "INPUTS.json") if (OUT / "INPUTS.json").exists() else prepare_development()
        jobs = []
        for label in DEVELOPMENT:
            spec = inputs["cases"][label]
            output = WORK / "outputs" / f"{label}-preflight.json"
            jobs.append(worker(f"{label}-preflight", 240, "keyed",
                               *(spec[key]["path"] for key in ("packet", "root", "answer", "archived", "keyed")),
                               output))
        timings = checked(jobs)
        toy = WORK / "outputs" / "toy.json"
        timings.update(checked([worker("toy", 120, "toys", toy)]))
        checkpoint("STAGE0", status="PASS", cases={label: read(WORK / "outputs" / f"{label}-preflight.json")
                                                  for label in DEVELOPMENT}, toys=read(toy), timings=timings)
    except Exception as error:
        checkpoint("STAGE0_ERROR", status="STOP", error=repr(error))
        raise



POLICIES = ("consensus", "phase")


def run_pair(tag, label, spec, policies):
    from me1566_grade import grade, selection
    from me1566_runtime import CAP, batch, configure, verify

    configure()
    configs = []
    for policy in policies:
        name = f"{tag}-{label}-{policy}"
        paths = [WORK / "outputs" / f"{name}.json",
                 Path(verify(spec["packet"])["path"]), Path(verify(spec["root"])["path"])]
        output, packet, root = (path.resolve() for path in paths)
        assert not output.exists()
        tie_path = Path(verify(spec["ties"])["path"]).resolve() if "ties" in spec else "-"
        job = worker(name, CAP, "solve", packet, root, output, 0, 0, tie_path, policy, snapshot=output)
        configs.append((policy, name, job))
    timings = batch([item[2] for item in configs])
    common_cpu = min(timing["cpu_seconds"] for timing in timings.values())
    selected = {policy: selection(label, name, timings[name], spec, common_cpu)
                for policy, name, _ in configs}
    paths = {}
    for policy, (full, matched) in selected.items():
        paths[policy] = dict(full=full[0], common_cpu=matched[0])
    seal = OUT / f"{tag.upper()}_{label.upper()}_SEAL.json"
    write(seal, paths)
    verify(pin(seal))
    for views in paths.values():
        for stats in views.values():
            for field in ("certificate_file", "C1_pick", "solver_snapshot"):
                if stats[field]:
                    verify(stats[field])
    rows = {policy: dict(full=grade(full, spec), common_cpu=grade(matched, spec))
            for policy, (full, matched) in selected.items()}
    if len(rows) == 2 and all(views["full"]["initial_cnf"] is not None for views in rows.values()):
        assert len({tuple(views["full"]["initial_cnf"].items()) for views in rows.values()}) == 1
    checkpoint(f"{tag.upper()}_{label.upper()}", status="GRADED", seal=pin(seal), rows=rows)
    return rows


def is_rescue(rows, policy, *, truth_absent=False):
    for view in ("full", "common_cpu"):
        candidate, baseline = rows[policy][view], rows["baseline"][view]
        if not (candidate["hit"] and baseline["evaluable"] and baseline["certificates"]
                and baseline["C1_pick"] is None):
            return False
        if truth_absent and baseline["exact_planted_text_in_pool"]:
            return False
    return True


def final_toys():
    toy = WORK / "outputs" / "toy-final.json"
    checkpoint("STAGE0_FINAL_TOYS_START", status="RUNNING")
    timing = checked([worker("toy-final", 120, "toys", toy)])
    checkpoint("STAGE0_FINAL_TOYS", status="PASS", toys=read(toy), timing=timing,
               change="First consensus pulse focuses on alternating hidden offsets.")


def stage2():
    from me1566_runtime import CAP, HARD, RESERVE, awake, start

    assert read(OUT / "STAGE0.json")["status"] == read(OUT / "STAGE0_FINAL_TOYS.json")["status"] == "PASS"
    assert read(OUT / "STAGE1.json")["status"] == "COMPLETE"
    inputs = read(OUT / "INPUTS.json")
    assert awake() + (len(DEVELOPMENT) * len(POLICIES)) * (CAP + 10) < start() + HARD - RESERVE
    files = [Path(name) for name in ("scripts/me1566_escape.py", "scripts/me1566_grade.py",
                                    "scripts/me1566_worker.py", "scripts/me1566_runtime.py",
                                    "scripts/me1566_run.py", "scripts/me1566_inputs.py")]
    checkpoint("STAGE2_START", status="RUNNING", policies=POLICIES, budget_seconds=CAP, text_limit=400,
               frozen=[pin(path) for path in [OUT / "DEVELOPMENT.md", OUT / "INPUTS.json", *files]])
    rows, ranking = {}, []
    for policy in POLICIES:
        rows[policy] = {}
        for label in DEVELOPMENT:
            rows[policy][label] = run_pair(f"dev-{policy}", label, inputs["cases"][label], ("baseline", policy))

        rescues = [label for label, pair in rows[policy].items() if is_rescue(pair, policy)]
        wrong = sum(pair[policy][view]["wrong_pick"] for pair in rows[policy].values()
                    for view in ("full", "common_cpu"))
        cpu = sum(pair[policy]["full"]["timing"]["cpu_seconds"] for pair in rows[policy].values())
        ranking.append(dict(policy=policy, rescues=rescues, wrong_pick_views=wrong, cpu_seconds=cpu))
    ranked = sorted(ranking, key=lambda row: (-len(row["rescues"]), row["cpu_seconds"]))
    best = next((row for row in ranked if row["rescues"] and not row["wrong_pick_views"]), None)
    checkpoint("STAGE2", status="DEV_RESCUE" if best else "MUDDLE-NONE", ranking=ranked,
               selected=best["policy"] if best else None,
               pair_receipts=[pin(OUT / f"DEV-{policy.upper()}_{label.upper()}.json")
                              for policy in POLICIES for label in DEVELOPMENT])


if __name__ == "__main__":
    import sys

    {"stage0": stage0, "final-toys": final_toys, "stage2": stage2}[sys.argv[1]]()
