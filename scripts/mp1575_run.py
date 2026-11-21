"""Pin the opened practice packets, run the oracle ladder, and grade its witnesses."""

from pathlib import Path
import shutil
import sys

from mp1575_runtime import OUT, PYTHON, WORK, checkpoint, child, remaining, require_success, setup
from sc1409_replay_io import pin, read, verify, write

REF43 = Path("results/rowdom43_1572_20261121/STAGE0.json")
REF83 = Path("results/decktext83_1568_20261121/STAGE0.json")
REF_COMPACT = Path("results/compact83_1571_20261121/FREEZE.json")
LANE1 = Path.home() / "code/NoitaEyePuzzle"
LANE3 = Path.home() / "code/NoitaEyePuzzle-lane3"
WORKER = Path("scripts/mp1575_worker.py")


def copied(spec, source, destination):
    assert not destination.exists() or not destination.is_symlink()
    shutil.copyfile(source, destination)
    return dict(verify(dict(spec, path=str(destination))), source=str(source))


def packet(n, null=False):
    return WORK / "inputs" / f"{n}-en-{'null' if null else 'full'}.json"


def root_for(path):
    return path.with_suffix(".root.json")


def answer(n):
    return WORK / "answers" / f"{n}-en.json"


def search(n, label, budget, path=None):
    path = path or packet(n)
    dest = WORK / "runs" / f"{label}.json"
    assert not dest.exists(), dest
    spec_path = WORK / "arms" / f"{label}.json"
    result = child(label, budget, lambda t: [
        PYTHON, "-B", WORKER, "stock" if n == 43 else "compact", path, root_for(path),
        spec_path, dest, t, t + budget - .8,
    ])
    raw = read(dest) if dest.exists() else {}
    seal = pin(dest) if raw else None
    witness = raw.pop("witness", None)
    if result["watchdog"] == "memory":
        status = f"MEMORY-{n}"
    elif witness is not None:
        assert result["returncode"] == 0 or result["watchdog"] == "time"
        assert raw["first_certificate_awake_seconds"] <= budget
        status = "CERTIFIED"
    elif result["watchdog"] == "time" or raw.get("status") == "CAPPED":
        status = "CAPPED"
    elif result["returncode"] or not raw:
        status = "ERROR"
    else:
        status = raw["status"]
    grade = None
    if witness is not None:
        from cl1466_engine import load_case
        from ds1484_packets import replay
        from nm1399_run import physical

        key = witness["key"]
        case = load_case(path)
        replayed = replay(case.packet(), key)
        physical(case.packet(), key, key["plaintext"], case.names, case.moves)
        truth = read(answer(n))
        grade = dict(exact_messages=len(case.ciphertext), characters=len(replayed),
                     correct_text_characters=sum(x == y for a, b in zip(key["plaintext"],
                         truth["plaintext"], strict=True) for x, y in zip(a, b, strict=True)),
                     exact_reset_slots=sum(x == y for x, y in zip(key["q"], truth["q"], strict=True)),
                     exact_move_rows=sum(x == y for x, y in zip(key["T"], truth["T"], strict=True)))
        if label == "43-PIN":
            assert key == truth
        else:
            cert = OUT / f"CERT_{label}.json"
            write(cert, dict(witness, **grade))
            grade["certificate"] = pin(cert)
    receipt = dict(status=status, label=label, formula=raw, grade=grade, timing=result,
                   input=pin(path), root=pin(root_for(path)), oracle=pin(spec_path), snapshot=seal)
    checkpoint(f"RUN_{label}", **receipt)
    return receipt


def stage0():
    checkpoint("STAGE0_START", status="RUNNING")
    first, other, compact = read(REF43), read(REF83), read(REF_COMPACT)
    dependencies = [verify(s) for s in first["frozen"]]
    paths = []
    own = first["inputs"]
    plant = own["packets"]["43-en"]
    for spec in (plant["answer"], *plant["modes"]["full"].values(),
                 plant["modes"]["7_8"]["packet"],
                 own["assets"]["S_en.bin"], own["assets"]["lm_en.bin"], own["exporter"]):
        source = Path(spec["path"])
        paths.append(copied(spec, source, WORK / source.relative_to("generated/rd1572")))
    (WORK / "root_export").chmod(0o700)

    plant = other["plants"]["83-en"]
    for spec in (plant["answer"], *plant["modes"]["full"]["files"].values()):
        source = Path(spec["path"])
        paths.append(copied(spec, LANE3 / source, WORK / source.relative_to("generated/dt1568")))
    # Lane 1's generated directory carries the data. The frozen Python
    # encoder itself is at its tracked path, as identified by the freeze.
    compact_pin = next(s for s in compact["code"] if s["path"] == "scripts/ck1571_transport.py")
    paths.append(copied(compact_pin, LANE1 / compact_pin["path"], WORK / "frozen/ck1571_transport.py"))
    floor = pin(Path("scripts/dt1568_paths.py"))
    paths.append(copied(floor, Path(floor["path"]), WORK / "frozen/dt1568_paths.py"))

    truth = read(answer(43))
    write(WORK / "arms/43-PIN.json", dict(kind="keyed", names=list(enumerate(truth["q"])),
                                          rows=list(enumerate(truth["T"]))))
    timing = search(43, "43-PIN", 180)
    expected = read("results/decktext83_1568_20261121/STAGE1.json")["formula_rows"]["43"]["full"]["cells"]["en"]["cnf"]
    passed = (timing["status"] == "CERTIFIED" and timing["grade"]["exact_messages"] == 9
              and timing["formula"]["initial_cnf"] == expected and expected["clauses"] == 5612333
              and timing["grade"]["characters"] == 1027)
    checkpoint("STAGE0", status="PASS" if passed else "FAIL_STOP", copied=paths,
               historical_receipts=[pin(p) for p in (REF43, REF83, REF_COMPACT)],
               dependencies=dependencies, expected_cnf=expected, keyed=pin(OUT / "RUN_43-PIN.json"))
    assert passed, timing


def stage1():
    from mp1575_oracles import arm_specs, shuffle_text, NULL_SEED, WRONG_SEED

    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_START", status="RUNNING")
    panel = WORK / "runs/toys.json"
    toy_timing = child("toys", 180, [PYTHON, "-B", "scripts/mp1575_oracles.py", panel])
    require_success(toy_timing)
    arms = {n: arm_specs(n) for n in (43, 83)}
    null = shuffle_text()
    root = root_for(packet(43, null=True))
    root_timing = child("null-root", 90, [WORK / "root_export", null["prefix"]["path"], root, "root"])
    require_success(root_timing)
    root_data = read(root)
    assert root_data["status"] in {"ROOT_COMPLETE", "UNSAT"}
    files = [pin(OUT / "PLAN.md"), *[pin(p) for p in sorted(Path("scripts").glob("mp1575_*.py"))],
             *[pin(p) for p in sorted((WORK / "frozen").glob("*.py"))]]
    checkpoint("STAGE1", status="FROZEN", wrong_seed=WRONG_SEED, null_seed=NULL_SEED,
               arms=arms, files=files, toy_timing=toy_timing, toy_checks=read(panel),
               null=dict(null, root=pin(root), root_status=root_data["status"],
                         root_consistent=root_data["root_consistent"], timing=root_timing))


def frozen():
    freeze = read(OUT / "STAGE1.json")
    assert freeze["status"] == "FROZEN"
    for spec in freeze["files"]:
        verify(spec)
    for size in freeze["arms"].values():
        for spec in size["arms"].values():
            verify(spec)
    for key in ("packet", "root"):
        verify(freeze["null"][key])
    pins = read(OUT / "STAGE0.json")
    for spec in pins["copied"]:
        verify(spec)


def check_formula(row, expected):
    if row["formula"]:
        assert row["formula"]["initial_cnf"] == expected, row
    elif row["status"] not in {"MEMORY-43", "MEMORY-83", "CAPPED"}:
        require_success(row["timing"])


def stage2():
    from mp1575_runtime import RESERVE

    frozen()
    checkpoint("STAGE2_START", status="RUNNING")
    expected = read(OUT / "STAGE0.json")["expected_cnf"]
    results, skips = {}, {}
    smallest = None

    def run(arm, null=False):
        label = f"43-A-{arm}"
        row = search(43, label, 600, packet(43, null))
        if not null:
            check_formula(row, expected)
        results[arm] = row["status"]
        return row["status"]

    available = remaining() - RESERVE
    # Worst-case 8 arms at 43 and 3 at 83. The extra A-2 only appears
    # when both larger remaining frequent rungs are skipped.
    full = 8 * 600 + 3 * 900
    drop_rare = available < full
    drop_names83 = available < full - 600
    drop_15 = available < full - 600 - 900
    run("names")
    for k in (5, 10, 15):
        if smallest is not None:
            skips[str(k)] = "EARLIER_RUNG_CERTIFIED"
        elif k == 15 and drop_15:
            skips[str(k)] = "OVERALL_AWAKE_LIMIT_DROP_ORDER"
        elif run(str(k)) == "CERTIFIED":
            smallest = k
            if k == 5 and run("2") == "CERTIFIED":
                smallest = 2
    run("all")
    if drop_rare:
        skips["rare10"] = "OVERALL_AWAKE_LIMIT_DROP_ORDER"
    else:
        run("rare10")
    run("wrong10")
    run("null", null=True)
    checkpoint("STAGE2", status="COMPLETE", outcomes=results, skipped=skips,
               smallest_certified_frequent_k=smallest, drop_83_names=drop_names83,
               sanity_all_passed=results["all"] == "CERTIFIED",
               wrong_control_passed=results["wrong10"] == "UNSAT",
               null_control_passed=results["null"] == "UNSAT",
               prior_unsupplied_cpu_seconds=1610.35,
               prior_receipt=pin(Path("results/decktext83_1568_20261121/RUN_43-en-full.json")))


def stage3():
    frozen()
    stage43 = read(OUT / "STAGE2.json")
    assert stage43["status"] == "COMPLETE"
    checkpoint("STAGE3_START", status="RUNNING")
    expected = read("results/compact83_1571_20261121/STAGE2.json")["rows"]["83"]["full"]["cells"]["en"]["compact"]["cnf"]
    results, skips = {}, {}

    def run(arm):
        row = search(83, f"83-A-{arm}", 900)
        check_formula(row, expected)
        results[arm] = row["status"]
        return row

    first = run("all")
    smallest = stage43["smallest_certified_frequent_k"] or 15
    if first["status"] == "MEMORY-83" or not first["formula"]:
        skips = {str(smallest): first["status"], "names": first["status"]}
        status = first["status"]
    else:
        run(str(smallest))
        if stage43["drop_83_names"]:
            skips["names"] = "OVERALL_AWAKE_LIMIT_DROP_ORDER"
        else:
            run("names")
        status = "COMPLETE"
    checkpoint("STAGE3", status=status, outcomes=results, skipped=skips,
               probe_frequent_k=smallest, expected_cnf=expected)


if __name__ == "__main__":
    setup()
    commands = {"stage0": stage0, "stage1": stage1, "stage2": stage2, "stage3": stage3}
    for name in sys.argv[1:]:
        try:
            commands[name]()
        except Exception as exc:
            if not (OUT / f"{name.upper()}.json").exists():
                checkpoint(name.upper(), status="FAILED", reason=str(exc)[-4000:])
            raise
