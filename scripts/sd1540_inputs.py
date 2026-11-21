"""Pin the six named synthetic practice roots and reproduce the preflight checks."""
from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import shutil
import subprocess

from sc1409_replay_io import parse, pin, read, verify, write
from sd1540_watch import OUT, PYTHON, ROOT, SEEDS, SOLVER, WORK
from sd1540_watch import awake, check_stage, checkpoint, local_environment, seed_job, supervise

LANE3 = ROOT.with_name("NoitaEyePuzzle-lane3")
BG = ROOT / "results/budget29_1535_20261120"
RA = ROOT / "results/rowagree29_1538_20261121"
FI = ROOT / "results/findesc29_1530_20261120"
EN = ROOT / "results/known391_1525_20261120"
PLAN_COMMIT = "1f2d48244"
EN400, EN391, P3, P4, SHUFFLE, P1 = "400-en1", "1528-en1", "360-p3", "360-p4", "360-shuffle", "360-p1"


def frozen_plan():
    path = OUT / "PLAN.md"
    original = subprocess.check_output(["git", "show", f"{PLAN_COMMIT}:{path.relative_to(ROOT)}"], timeout=30)
    assert original == path.read_bytes()
    subprocess.run(["git", "merge-base", "--is-ancestor", PLAN_COMMIT, "origin/main"],
                   check=True, timeout=30)
    commit = subprocess.check_output(["git", "rev-parse", PLAN_COMMIT], text=True, timeout=30).strip()
    return dict(commit=commit, **pin(path))


def checked_copy(spec, dest):
    source = verify(spec)
    shutil.copy2(source["path"], dest)
    return dict(source=source, copied=verify(dict(spec, path=str(dest))))


def controller(bg, agreement):
    known = agreement["controller"]["copy"]
    path = WORK / "archive/bg1535_run.py"
    archive = checked_copy(known, path)
    for other in (ROOT / "scripts/bg1535_run.py", LANE3 / "scripts/bg1535_run.py"):
        verify(dict(known, path=str(other)))
    ref = agreement["controller_commit"]
    old = subprocess.check_output(["git", "show", f"{ref}:scripts/bg1535_run.py"], timeout=30)
    assert old == path.read_bytes() and bg["solver_seed"] == 1409
    spec = spec_from_file_location("sd1540_frozen_controller", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    module.ROOT = module.LANE2 = ROOT
    module.WORK, module.OUT, module.SOLVER = WORK, OUT, SOLVER
    module.configure()
    return module, archive


def archive_case(label, packet, root, known, answer=None):
    packet_archive = checked_copy(packet, WORK / "archive" / f"{label}.txt")
    path = SOLVER / "inputs" / f"{label}.txt"
    original = Path(packet_archive["copied"]["path"]).read_text()
    old = parse(packet_archive["copied"]["path"])
    updated = original
    for field in (old.lm, old.source_model):
        assert updated.splitlines().count(field) == 1
        updated = updated.replace(field + "\n", str(WORK / "assets" / Path(field).name) + "\n")
    path.write_text(updated)
    case = parse(path)
    assert case.packet() == old.packet() and not case.names and case.moves == {0: list(range(29))}
    assert case.n == 29 and case.a == 27 and len(case.ciphertext) == 9
    assert sum(map(len, case.ciphertext)) == 1027
    assert sum(map(lambda line: line.index(None), case.crib)) == known
    root_archive = checked_copy(root, path.with_suffix(".root.json"))
    root_data = read(root_archive["copied"]["path"])
    assert root_data["status"] == "ROOT_COMPLETE" and root_data["root_consistent"]
    details = dict(known=known, packet=pin(path), packet_archive=packet_archive,
                   root=root_archive["copied"], root_source=root_archive["source"])
    if answer:
        details["answer_archive"] = checked_copy(answer, WORK / "answers" / f"{label}.json")
        details["answer"] = details["answer_archive"]["copied"]
        Path(details["answer"]["path"]).chmod(0o600)
    return details


def prepare(plan):
    import pysolvers

    bg, agreement = read(BG / "INPUTS.json"), read(RA / "INPUTS.json")
    frozen, controller_copy = controller(bg, agreement)
    runtime = [verify(item) for item in bg["runtime"]]
    assert runtime == agreement["native_solver_and_python"]
    assert {Path(item["path"]).resolve() for item in runtime} == {
        PYTHON.resolve(), Path(pysolvers.__file__).resolve()}
    solver, assets = {}, {}
    for receipts, archived, destination in (
        (bg["solver_scripts"], agreement["solver_scripts"], SOLVER / "scripts"),
        (bg["assets"], agreement["scoring_tables"], WORK / "assets"),
    ):
        group = solver if destination == SOLVER / "scripts" else assets
        for row in receipts:
            other = row["copied"]
            name = Path(other["path"]).name
            copy = archived[name]["copy"]
            assert verify(other)["sha256"] == copy["sha256"]
            group[name] = checked_copy(copy, destination / name)
    selector = [verify(item) for item in bg["selector"]]
    assert selector == agreement["frozen_selection_and_builder"][:len(selector)]
    for item in agreement["frozen_selection_and_builder"]:
        verify(item)

    cases = {}
    src400 = bg["cases"][EN400]
    receipt400 = read(ROOT / "results/known718_1520_20261120/FRESH_ROOTS.json")["cases"]["fresh_en1"]
    assert src400["root"]["sha256"] == receipt400["root"]["sha256"]
    assert src400["archived_packet"]["copied"]["sha256"] == receipt400["packet"]["sha256"]
    cases[EN400] = archive_case(EN400, src400["packet"], src400["root"], 400, src400["answer"])

    roots = read(EN / "FRESH_ROOTS.json")
    old = roots["cases"]["fresh_en1"]
    exported = {Path(item["path"]).name: item for item in roots["answer_free_solver_export"]}
    for kind in ("packet", "root"):
        base = Path(old[kind]["path"]).name
        assert verify(old[kind])["sha256"] == verify(exported[base])["sha256"]
    cases[EN391] = archive_case(EN391, old["packet"], old["root"], 391)
    answer = WORK / "answers" / f"{EN391}.json"
    seeds = checked_copy(bg["seed_file"]["copied"], WORK / "answers/1528-seeds.json")
    key, body = frozen.generate_answer(read(EN / "FRESH_PLAN.json"), read(EN / "FRESH_PACKETS.json"),
                                       read(seeds["copied"]["path"]), "fresh_en1",
                                       parse(cases[EN391]["packet"]["path"]), EN391)
    write(answer, key)
    answer.chmod(0o600)
    cases[EN391].update(answer=pin(answer), regenerated_answer=dict(body=body, seeds=seeds,
                        key_commitment=read(EN / "FRESH_PACKETS.json")["answer_sha256"]["fresh_en1"]))

    finnish = read(FI / "R360_ROOTS.json")["cases"]
    answers = {item["path"]: item for item in read(FI / "BULK_MANIFEST.json")["files"]}
    for label, tag in ((P3, "P3"), (P4, "P4"), (SHUFFLE, "shuffle"), (P1, "P1")):
        src = finnish[f"{tag}_360"]
        cases[label] = archive_case(label, src["packet"], src["root"], 360,
                                    answers.get(f"generated/fd1530/answers/{tag}.json"))
    assert cases[P3]["root"]["sha256"] == agreement["cases"]["360_P3"]["root"]["sha256"]
    assert cases[SHUFFLE]["root"]["sha256"] == agreement["cases"]["360_shuffle"]["root"]["sha256"]
    plant, null = [parse(cases[label]["packet"]["path"]) for label in (P3, SHUFFLE)]
    assert plant.crib == null.crib and plant.ciphertext != null.ciphertext
    for prefix, first, second in zip(plant.crib, plant.ciphertext, null.ciphertext, strict=True):
        k = prefix.index(None)
        assert first[:k] == second[:k] and Counter(first[k:]) == Counter(second[k:])

    raw = read(BG / "400-EN1.json")
    cert = checked_copy(raw["raw"], WORK / "archive/1535-400-en1-certificates.json")
    record = read(cert["copied"]["path"])["certificates"][0]
    assert record["text_sha256"] == raw["certificate_hashes"][0]
    frozen.verify_certificate(parse(cases[EN400]["packet"]["path"]), record)
    local_environment()
    write(WORK / "manifest.json", cases)
    checkpoint("INPUTS", status="HASHES_VERIFIED", plan=plan, cases=cases, solver=solver,
               assets=assets, selector=selector, runtime=runtime, controller=controller_copy,
               archived_certificate=dict(archive=cert, exact_messages=9, text_sha256=record["text_sha256"]),
               matching_shuffle=True)
    return cases


def stage0():
    # The archived 1528 EN1 wrong-row control preserves all 391 supplied reads.
    prior = LANE3 / "results/budget391_1537_20261121/STAGE0_CHECKS.json"
    wrong_row = WORK / "archive/1528-wrong-row.json"
    checks_path = OUT / "KEY_CHECKS.json"
    if not (OUT / "STAGE0_START.json").exists():
        deadline = check_stage("STAGE0", 1500)
        cases = prepare(frozen_plan())
        write(wrong_row, read(prior)["supplied_en1"]["wrong_row"])
        control = {}
    else:
        frozen_plan()
        deadline = read(OUT / "STAGE0_START.json")["deadline_awake"]
        cases = read(WORK / "manifest.json")
        control = read(checks_path)["controls"] if checks_path.exists() else {}
        checkpoint("STAGE0_RESUME", status="RUNNING", deadline_awake=deadline,
                   already_checked=list(control))
    for label in (EN400, EN391, P3, P4, P1):
        if label in control:
            assert control[label]["result"]["supplied_key"] == "SAT"
            continue
        spec = cases[label]
        name = f"check-{label}"
        output = WORK / "outputs" / f"{name}.json"
        cmd = [PYTHON, "-B", ROOT / "scripts/sd1540_worker.py", "check",
               *(spec[field]["path"] for field in ("packet", "root", "answer")), output]
        if label == EN391:
            cmd.append(wrong_row)
        cap = min(190, int(deadline - awake() - 125))
        timing = supervise([(name, cap, lambda _: cmd, SOLVER)], 2, deadline, "STAGE0")[name]
        assert timing["returncode"] == 0 and timing["watchdog"] is None, timing
        control[label] = dict(result=read(output), timing=timing)
        checkpoint("KEY_CHECKS", status="IN_PROGRESS" if label != P1 else "PASS", controls=control)
    def probe_record(name, timing):
        base = WORK / "outputs" / name
        raw_path = base.with_suffix(".json")
        trajectory_path = base.with_suffix(".trace.json")
        raw = read(raw_path) if raw_path.exists() else {}
        trajectory = read(trajectory_path) if trajectory_path.exists() else []
        assert timing["returncode"] == 0 or timing["watchdog"] in ("time", "probe_search_time"), timing
        return dict(stats=raw.get("sat"), trajectory=trajectory, timing=timing,
                    certificates=len(raw.get("certificates", [])), initial_cnf=raw.get("initial_cnf"),
                    raw=pin(raw_path) if raw else None)

    probes = {}
    for seed in SEEDS[:2]:
        name = f"{EN400}-s{seed}-seedcheck"
        receipt = WORK / "outputs" / f"{name}.timing.json"
        if receipt.exists():
            timing = read(receipt)
        else:
            job = seed_job(EN400, seed, 60, trace=True)
            timing = supervise([job], 2, deadline, "STAGE0")[name]
        probes[seed] = probe_record(name, timing)
    prior_attempts = list(probes.values())
    retry = f"{EN400}-s{SEEDS[0]}-seedcheck-retry"
    receipt = WORK / "outputs" / f"{retry}.timing.json"
    if receipt.exists():
        prior_attempts.append(probe_record(retry, read(receipt)))
    seed_checks = probes
    if min(len(row["trajectory"]) for row in probes.values()) < 2:
        # Launch-to-cap probes are recorded above. Host scheduling can leave them
        # without aligned traces, so time a separate 60 seconds after setup.
        checkpoint("SEED_PROBE_FOLLOWUP", status="RUNNING", previous_probes=prior_attempts)
        seed_checks = {}
        for idx, seed in enumerate(SEEDS[:2]):
            cap = min(220, int((deadline - awake() - 8) / (2 - idx)))
            job = seed_job(EN400, seed, cap, timed_search_probe=True)
            name = job[0]
            timing = supervise([job], 2, deadline, "STAGE0", probe_search_cap=60)[name]
            seed_checks[seed] = probe_record(name, timing)
        for row in seed_checks.values():
            assert len(row["trajectory"]) >= 2 and row["initial_cnf"], row
            actual = row["timing"]["awake_seconds"] - (
                row["timing"]["search_awake"] - row["timing"]["launch_awake"])
            assert actual >= 59, row["timing"]
    a, b = seed_checks.values()
    assert a["initial_cnf"] == b["initial_cnf"] == control[EN400]["result"]["cnf"]
    divergence = next((i for i, (left, right) in enumerate(zip(a["trajectory"], b["trajectory"]), 1)
                       if left != right), None)
    threads = max(row["timing"]["max_threads"] for row in seed_checks.values())
    assert 1 <= threads <= 2 and all(row["timing"]["samples"] for row in seed_checks.values())
    passed = divergence is not None
    checkpoint("STAGE0", status="PASS" if passed else "SEED_CHECK_FAILED", controls=control,
               seed_checks=seed_checks, first_divergent_call=divergence, solver_threads=threads,
               launch_to_cap_seed_probes=prior_attempts,
               wrong_row_source=pin(prior), inputs=pin(OUT / "INPUTS.json"))
