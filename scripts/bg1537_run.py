"""Replay the two opened 391-letter English puzzle misses with the 1535 controller."""
from dataclasses import replace
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import platform
import signal
import sys

from sc1409_replay_io import native_input, parse, pin, read, verify, write

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "generated/bg1537"
OUT = ROOT / "results/budget391_1537_20261121"
PRIOR = ROOT / "results/budget29_1535_20261120"
SEALED = ROOT / "results/known391_1525_20261120"
HANDOFF = ROOT / "results/known391f_1528_20261120"
LANE2 = ROOT.with_name("NoitaEyePuzzle-lane2")
EXPORT = LANE2 / "generated/k391_1525"
CONTROLLER = dict(path="scripts/bg1535_run.py", bytes=24256,
                  sha256="537465bc18d216dc91dfa2db1e004b1652ff38f8f04b01e8cff50cab347764ba")
EN1, EN0, FI0, SHUFFLE = "391-en1", "391-en0", "391-open-fi0", "391-en1-shuffle"
PREFIXES = [37, 39, 45, 38, 52, 47, 45, 45, 43]
SHUFFLE_SEED = 1537002


def load_controller():
    import shutil

    source = verify(dict(CONTROLLER, path=str(ROOT / CONTROLLER["path"])))
    dest = WORK / Path(source["path"]).name
    if not dest.exists():
        shutil.copy2(source["path"], dest)
    verify(dict(source, path=str(dest)))
    spec = spec_from_file_location("bg1535_frozen", dest)
    controller = module_from_spec(spec)
    spec.loader.exec_module(controller)
    controller.ROOT, controller.WORK, controller.OUT = ROOT, WORK, OUT
    controller.SOLVER = WORK / "solver"
    controller.FREEZE = ROOT / "results/known25_1493_20261120"
    controller.LANE2 = LANE2
    controller.MISS391 = EN1
    controller.configure()
    return controller


def prepare(bg):
    import numpy
    import pysat
    import pysolvers

    from fg1389_run import match_null
    from kn25_1493_fresh import digest
    from k391_1525_run import check_shuffle

    old = read(PRIOR / "INPUTS.json")
    roots = read(SEALED / "FRESH_ROOTS.json")
    plan = read(SEALED / "FRESH_PLAN.json")
    packets = read(SEALED / "FRESH_PACKETS.json")
    freeze = read(bg.FREEZE / "FREEZE.json")
    assert freeze["versions"] == dict(python=platform.python_version(), pysat=pysat.__version__,
                                      numpy=numpy.__version__)
    assert old["solver_seed"] == 1409 and freeze["pool_limit_per_engine"] == 400
    assert freeze["settings"]["eager"] == "E+P"
    runtime = [verify(item) for item in old["runtime"]]
    assert {Path(item["path"]).resolve() for item in runtime} == {
        Path(pysolvers.__file__).resolve(), bg.PYTHON.resolve()}
    frozen = {item["path"]: item for item in (*freeze["sources"], *freeze["deps"], *freeze["receipts"])}
    selector = [verify(frozen[item["path"]]) for item in old["selector"]]
    assert selector == old["selector"]

    scripts = {}
    for row in old["solver_scripts"]:
        spec = row["copied"]
        name = Path(spec["path"]).name
        rel = f"scripts/{name}"
        assert verify(frozen[rel])["sha256"] == spec["sha256"]
        assert verify(row["source"])["sha256"] == spec["sha256"]
        scripts[name] = bg.copy(spec, bg.SOLVER / rel)
    assets = {}
    for row in old["assets"]:
        spec = row["copied"]
        name = Path(spec["path"]).name
        assert verify(row["source"])["sha256"] == spec["sha256"]
        assets[name] = bg.copy(spec, WORK / "assets" / name)
    exporter = bg.copy(old["exporter"]["copied"], WORK / "root_export")

    prior_grade = read(HANDOFF / "GRADE.json")
    prior_en1 = prior_grade["cases"]["fresh_en1"]
    seal_path = SEALED / "FRESH_fresh_en1_SEAL.json"
    seal = read(seal_path)
    assert set(prior_en1["arms"]) == set(seal["engines"]) == {"lazy", "eager"}
    historical_arms = {}
    for arm, result in prior_en1["arms"].items():
        assert result["status"] == "CAPPED" and result["certificates"] == 0
        output = seal["engines"][arm]["output"]
        archived = bg.copy(output, WORK / "archive" / f"1528-en1-{arm}.json", LANE2 / output["path"])
        assert read(archived["copied"]["path"])["certificates"] == []
        historical_arms[arm] = archived
    archived_cmd = seal["engines"]["eager"]["timing"]["command"]
    assert archived_cmd[7] == "400" and archived_cmd[9] == "E+P"
    assert Path(archived_cmd[2]).name == "kn25_1493_eager.py"

    manifest, source_copies = {}, {}
    for label, tag in ((EN1, "fresh_en1"), (EN0, "fresh_en0"), (FI0, None)):
        packet_path = bg.SOLVER / "inputs" / f"{label}.txt"
        root_path = packet_path.with_suffix(".root.json")
        if label == EN1:
            prior = roots["cases"][tag]
            for kind, dest in (("root", root_path), ("packet", WORK / "archive" / f"{label}.txt")):
                spec = prior[kind]
                origin = Path(archived_cmd[4 if kind == "root" else 3])
                assert origin == EXPORT / "fresh/solver/inputs" / Path(spec["path"]).name
                assert verify(dict(spec, path=str(LANE2 / spec["path"])))["sha256"] == spec["sha256"]
                exported = next(item for item in roots["answer_free_solver_export"]
                                if item["path"] == str(origin))
                assert exported["sha256"] == spec["sha256"]
                source_copies[f"{label}-{kind}"] = bg.copy(spec, dest, origin)
            archived_packet = WORK / "archive" / f"{label}.txt"
            old_case = parse(archived_packet)
            case = replace(old_case, lm=str(WORK / "assets/lm_en.bin"),
                           source_model=str(WORK / "assets/S_en.bin"))
            native_input(case, packet_path, 1200)
            assert packet_path.read_text().replace(case.lm, old_case.lm).replace(
                case.source_model, old_case.source_model) == archived_packet.read_text()
            dev = read(ROOT / "results/movecube29_1533_20261120/STAGE0.json")["inputs"]["391-open-en1"]
            assert prior["root"]["sha256"] not in {dev["root"]["sha256"], dev["archived_root_sha256"]}
            seed_spec = old["seed_file"]["copied"]
            seeds_path = WORK / "answers/1528-seeds.json"
            source_copies["1528-seeds"] = bg.copy(seed_spec, seeds_path)
            seeds = read(seeds_path)
            assert digest(seeds) == plan["seeds_sha256"]
            key, body = bg.generate_answer(plan, packets, seeds, tag, case, label)
            source_copies["1528-en1-body"] = body
            answer = WORK / "answers" / f"{label}.json"
            write(answer, key)
            answer.chmod(0o600)
        else:
            prior = old["cases"][label]
            original = parse(verify(prior["packet"])["path"])
            for kind, dest in (("root", root_path), ("packet", WORK / "archive" / f"{label}.txt"),
                               ("answer", WORK / "answers" / f"{label}.json")):
                source_copies[f"{label}-{kind}"] = bg.copy(prior[kind], dest)
            answer = WORK / "answers" / f"{label}.json"
            case = replace(original, lm=str(WORK / "assets" / Path(original.lm).name),
                           source_model=str(WORK / "assets" / Path(original.source_model).name))
            native_input(case, packet_path, 1200)
            assert packet_path.read_text().replace(case.lm, original.lm).replace(
                case.source_model, original.source_model) == Path(prior["packet"]["path"]).read_text()
        if tag:
            assert case.packet() == {k: v for k, v in packets["cases"][tag].items() if k != "language"}
        assert [row.index(None) for row in case.crib] == PREFIXES
        assert sum(map(len, case.crib)) == 1027 and len(case.crib) == 9
        root = read(root_path)
        assert root["status"] == "ROOT_COMPLETE" and root["root_consistent"]
        manifest[label] = dict(packet=pin(packet_path), root=pin(root_path), answer=pin(answer))

    pilot_spec = read(PRIOR / "391-OPEN-FI0.json")["raw"]
    saved = bg.copy(pilot_spec, WORK / "archive/1535-pilot-pool.json")
    earlier = read(saved["copied"]["path"])["certificates"][0]
    bg.verify_certificate(parse(manifest[FI0]["packet"]["path"]), earlier)

    en1 = parse(manifest[EN1]["packet"]["path"])
    parent = packets["cases"]["fresh_en1"]
    assert plan["null_parent"] == "fresh_en0"
    assert match_null(packets["cases"][plan["null_parent"]], seeds["fresh_null_en"]) == (
        packets["cases"]["fresh_null_en"], packets["null_attempts"])
    control, attempts = match_null(parent, SHUFFLE_SEED)
    check_shuffle(parent, control)
    shuffle = replace(en1, ciphertext=control["ciphertext"])
    shuffle_packet = bg.SOLVER / "inputs" / f"{SHUFFLE}.txt"
    native_input(shuffle, shuffle_packet, 1200)
    prefix_case = replace(en1, ciphertext=[ct[:n] for ct, n in zip(en1.ciphertext, PREFIXES)],
                          crib=[crib[:n] for crib, n in zip(en1.crib, PREFIXES)])
    prefix_input = WORK / "archive" / f"{SHUFFLE}.root.txt"
    native_input(prefix_case, prefix_input, 90)
    archived = parse(WORK / "archive" / f"{EN1}.txt")
    archived_prefix = prefix_input.read_text().replace(en1.lm, archived.lm).replace(
        en1.source_model, archived.source_model)
    reference = verify(dict(roots["cases"]["fresh_en1"]["root_input"],
                            path=str(LANE2 / roots["cases"]["fresh_en1"]["root_input"]["path"])))
    assert archived_prefix == Path(reference["path"]).read_text()
    # The frozen exporter consumes only the byte-identical EN1 prefix input.
    shuffle_root = shuffle_packet.with_suffix(".root.json")
    root_copy = bg.copy(manifest[EN1]["root"], shuffle_root)
    manifest[SHUFFLE] = dict(packet=pin(shuffle_packet), root=pin(shuffle_root))
    write(WORK / "manifest.json", manifest)
    bg.checkpoint("INPUTS", status="VERIFIED", cases=manifest, source_copies=source_copies,
                  controller=pin(WORK / "bg1535_run.py"), scripts=scripts, selector=selector,
                  runtime=runtime, assets=assets, exporter=exporter, step1528_grade=pin(HANDOFF / "GRADE.json"),
                  step1528_arm_seal=pin(seal_path), step1528_eager_command=archived_cmd,
                  step1528_en1_arms=historical_arms, step1533_other_root=dev["root"],
                  retained_1535_pool=saved, retained_1535_replay=dict(messages=9,
                      hash=earlier["text_sha256"]),
                  shuffle=dict(seed=SHUFFLE_SEED, attempts=attempts, packet_digest=digest(control),
                               reference_prefix=reference, relocated_prefix=pin(prefix_input),
                               root_copy=root_copy))


def stages(bg):
    start = read(OUT / "START.json")
    clock = start["awake_clock"]
    deadline = clock + start["hard_seconds"]
    stage0_deadline = deadline - (12600 - 1800)
    bg.checkpoint("STAGE0_START", status="RUNNING", cap_seconds=1800)
    try:
        prepare(bg)
        check_cap = min(240, stage0_deadline - bg.awake() - 605)
        assert check_cap > 0, "Stage 0 has insufficient time for the mandatory check and pilot"
        check = bg.run_child(f"check-{EN1}", check_cap,
                             lambda _: [bg.PYTHON, "-B", __file__, "check"], cwd=ROOT)
        assert check["returncode"] == 0 and not check["watchdog"], check
        result = read(WORK / "outputs" / f"check-{EN1}.json")
        bg.checkpoint("STAGE0_CHECKS", status="PASS", supplied_en1=result, timing=check)
        assert bg.awake() + 600 <= stage0_deadline, "Stage 0 cannot fit the 600-second pilot"
        passed, complete = bg.search(FI0, 600)
        bg.checkpoint("STAGE0", status="PASS" if passed and complete else "FAIL")
    except Exception as exc:
        bg.checkpoint("STAGE0", status="ERROR", reason=str(exc))
        raise
    if not (passed and complete):
        return

    bg.checkpoint("STAGE1_START", status="RUNNING", seed=1409, cap_seconds=4200)
    en1_passed, en1_complete = bg.search(EN1, 4200, tail=True)
    bg.checkpoint("STAGE1", status="DONE" if en1_complete else "WATCHDOG", passed=en1_passed)

    shuffle_cap = 1500 if bg.awake() + 1500 + bg.CLOSEOUT + 10 <= deadline else 900
    bg.checkpoint("STAGE2_START", status="RUNNING", seed=1409, cap_seconds=shuffle_cap)
    _, shuffle_complete = bg.search(SHUFFLE, shuffle_cap)
    shuffle = read(OUT / f"{SHUFFLE.upper()}.json")
    no_pick = shuffle["C1"] is None
    silent = shuffle_complete and no_pick and shuffle["readable"] == 0
    bg.checkpoint("STAGE2", status="DONE" if shuffle_complete else "WATCHDOG", no_pick=no_pick, silent=silent)

    seed_cap = min(4200, int(deadline - bg.awake() - bg.CLOSEOUT - 10))
    if seed_cap <= 0:
        bg.checkpoint("STAGE3", status="TIME_LIMIT", cap_seconds=0)
        return
    bg.checkpoint("STAGE3_START", status="RUNNING", seed=1537, cap_seconds=seed_cap)
    original_run_child = bg.run_child

    def alternate(name, cap, command, observer=None, cwd=ROOT):
        def changed(started):
            argv = command(started)
            assert name == EN0 and argv[2].name == "kn25_1493_eager.py"
            argv[2] = ROOT / "scripts/bg1537_seed.py"
            return argv
        return original_run_child(name, cap, changed, observer, cwd)

    bg.run_child = alternate
    en0_passed, en0_complete = bg.search(EN0, seed_cap, tail=True)
    bg.checkpoint("STAGE3", status="DONE" if en0_complete else "WATCHDOG", passed=en0_passed,
                  cap_seconds=seed_cap)


def interrupt(signum, _frame):
    raise KeyboardInterrupt(f"Received signal {signum}")


if __name__ == "__main__":
    for sig in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
        signal.signal(sig, interrupt)
    bg = load_controller()
    if sys.argv[1:] == ["check"]:
        bg.check_root(EN1)
    else:
        assert not sys.argv[1:]
        stages(bg)
