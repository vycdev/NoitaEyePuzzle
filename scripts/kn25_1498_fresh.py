"""Execute and grade the published 1493 synthetic Noita puzzle handoff."""
from contextlib import contextmanager
from pathlib import Path
import shutil
import signal
import subprocess
import sys

import kn25_1493_fresh as frozen
import kn25_1493_inputs as inputs
import kn25_1493_run as run
import kn25_1493_watch as watch
from ds1484_packets import replay
from lb1394_common import LENGTHS, READERS, awake
from sc1409_replay_io import parse, pin, read, text_hash, verify, write

HISTORY = frozen.OUT
WORK = Path("generated/kn25_1498")
OUT = Path("results/fresh25_1498_20261120")
SOLVER = (WORK / "fresh_solver").resolve()
PLAN, PACKETS = frozen.PLAN, frozen.PACKETS
ORDER = frozen.ORDER


def start():
    return read(OUT / "START.json")


def remaining():
    record = start()
    return record["awake_clock"] + record["hard_seconds"] - awake()


def kill_child(process):
    # The frozen engines and root exporter launch no descendants.
    try:
        process.kill()
    except ProcessLookupError:
        pass


def setup_run():
    watch.WORK, watch.OUT = WORK, OUT
    watch.remaining, watch.terminate = remaining, kill_child
    run.WORK, run.OUT = WORK, OUT
    inputs.WORK = WORK
    run.environment()


@contextmanager
def deadline(seconds):
    if seconds <= 0:
        raise TimeoutError("Awake-time allowance expired")
    previous = signal.getsignal(signal.SIGALRM)

    def expired(signum, frame):
        raise TimeoutError("Awake-time allowance expired")

    signal.signal(signal.SIGALRM, expired)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)


def git_pin(revision, path):
    assert run.git("show", f"{revision}:{path}") == path.read_bytes(), path
    return dict(commit=run.git("rev-parse", revision).decode().strip(), **pin(path))


def stage0():
    from pf1474_common import verify_key

    record = start()
    watch.checkpoint("STAGE0_START", status="VERIFYING")
    with deadline(record["awake_clock"] + record["stage0_seconds"] - awake()):
        commitments = [git_pin(rev, path) for rev, path in (
            ("67c0e5b66", HISTORY / "FREEZE.json"),
            ("cde0b3b78", PLAN),
            ("cde0b3b78", HISTORY / "SOURCE_RESERVATION.json"),
            ("eb6d35b75", PACKETS),
            ("ab7e89ce1", HISTORY / "STAGE3.json"),
            ("04b1d7fb6", HISTORY / "FRESH_SEAL_AUDIT.json"),
            ("04b1d7fb6", HISTORY / "FRESH_HANDOFF.md"),
            ("04b1d7fb6", HISTORY / "REPRODUCE.md"),
            ("04b1d7fb6", Path("notes/KNOWN25_20261120.md")),
            ("4c1bde962", HISTORY / "DEV_DECISIONS.json"),
        )]
        assert read(HISTORY / "STAGE3.json")["status"] == "SEALED_HANDOFF"
        run.OUT = HISTORY
        try:
            control = frozen.verify_freeze()
        finally:
            run.OUT = OUT
        spec = read(HISTORY / "FREEZE.json")
        engine_blobs = {}
        for item in spec["copies"]:
            path = Path(verify(item["copy"])["path"])
            original = f"{item['revision']}:{item['path']}"
            assert run.git("rev-parse", original).decode().strip() == item["git_blob"]
            assert run.git("hash-object", path).decode().strip() == item["git_blob"]
            engine_blobs[str(path)] = item["git_blob"]

        exporter_pins = {key: verify(value) for key, value in control["root_exporter"].items()}
        binary, exporter = inputs.root_exporter()
        for key, value in exporter.items():
            assert value["sha256"] == exporter_pins[key]["sha256"], key
        assert binary.is_file()

        audit, sealed, plan = map(read, (HISTORY / "FRESH_SEAL_AUDIT.json", PACKETS, PLAN))
        assert audit["status"] == "PASS" and audit["fresh_solver_children"] == 0
        assert audit["packets"] == pin(PACKETS) and audit["plan"] == sealed["plan"] == pin(PLAN)
        verify(plan["source_reservation"])
        verify(plan["generator"])
        assert plan["freeze"] == pin(HISTORY / "FREEZE.json")
        assert {tag: item["id"] for tag, item in plan["cases"].items()} == dict(zip(
            frozen.PLANTS, audit["public_source_ids"], strict=True))
        assert set(sealed["answer_sha256"]) == set(frozen.PLANTS)
        assert len(sealed["cases"]) == len(ORDER) and set(sealed["cases"]) == set(ORDER)
        assert tuple(spec["prefixes"]) == inputs.PREFIXES and sum(inputs.PREFIXES) == 410
        assert spec["stage_seconds_per_child"]["fresh"] == plan["rule"]["seconds_per_engine"] == 1200
        assert spec["pool_limit_per_engine"] == plan["rule"]["texts_per_engine"] == run.TEXT_CAP == 400
        assert spec["c1"]["min_correct"] == plan["rule"]["minimum"] == inputs.MINIMUM == 1007
        assert spec["c1"]["min_passes"] == plan["rule"]["minimum_passes"] == 3
        for packet in sealed["cases"].values():
            assert (packet["n"], packet["a"], tuple(packet["readers"])) == (29, 27, READERS)
            assert tuple(map(len, packet["ciphertext"])) == tuple(map(len, packet["crib"])) == LENGTHS
            for cipher, crib, known in zip(packet["ciphertext"], packet["crib"], inputs.PREFIXES, strict=True):
                assert all(0 <= x < 29 for x in cipher)
                assert all(a != b for a, b in zip(cipher, cipher[1:]))
                assert all(0 <= x < 27 for x in crib[:known]) and crib[known:] == [None] * (len(crib) - known)
        parent, null = (sealed["cases"][tag] for tag in (plan["null_parent"], frozen.NULL))
        assert parent["crib"] == null["crib"]
        for a, b, known in zip(parent["ciphertext"], null["ciphertext"], inputs.PREFIXES, strict=True):
            assert a[:known] == b[:known] and a[known:] != b[known:] and sorted(a[known:]) == sorted(b[known:])

        tag = "dev_EN_c"
        packet_pin = verify(control["cases"][tag]["packet"])
        case = parse(packet_pin["path"])
        certificate = read(HISTORY / "DEV_DECISIONS.json")["cases"][tag]["C1"]
        witness = read(verify(certificate["witness"])["path"])
        assert len(replay(case.packet(), witness)) == inputs.TOTAL
        assert verify_key(case, witness) == replay(case.packet(), witness)
        assert text_hash(witness["plaintext"]) == certificate["text_sha256"]
        watch.checkpoint("STAGE0", status="PASS", commitments=commitments, engine_blobs=engine_blobs,
                         frozen_source_count=len(spec["sources"]), frozen_dependency_count=len(spec["deps"]),
                         score_tables=control["assets"], root_exporter=exporter, frozen_order=ORDER,
                         development_replay=dict(case=tag, packet=packet_pin, witness=certificate["witness"],
                                                 exact_messages=9, letters=inputs.TOTAL))
    return control, binary


def prepare_roots(control, binary):
    frozen.SOLVER = SOLVER
    cases, entries = frozen.open_cases(read(PACKETS))
    (SOLVER / "assets").mkdir(parents=True, exist_ok=True)
    for asset in control["assets"]:
        source = Path(verify(asset)["path"])
        shutil.copyfile(source, SOLVER / "assets" / source.name)
    asset_link = WORK / "assets"
    if not asset_link.exists():
        asset_link.symlink_to(SOLVER / "assets", target_is_directory=True)
    assert asset_link.resolve() == SOLVER / "assets"

    timing = run.prepare_roots(cases, entries, binary)
    exported = frozen.export_solver(entries, control)
    actual = {p for p in SOLVER.rglob("*") if p.is_file()}
    assert actual == {Path(item["path"]) for item in exported}
    watch.checkpoint("FRESH_ROOTS", status="PASS", cases=entries, timing=timing,
                     root_exporter=pin(binary), answer_free_solver_export=exported)
    return entries


def grade_module():
    import kn25_1493_grade as grades

    grades.WORK = WORK
    return grades


def arm_admission(grades, entry, raw):
    admitted, checks = {}, {}
    for arm, seal in raw.items():
        admitted[arm] = seal
        if seal["timing"]["watchdog"] is None:
            continue
        pool, _ = grades.solution_pool(entry, {arm: seal})
        choice, rule = grades.c1.choose_c1(pool, grades.c1.ranked(pool))
        keep = choice is not None
        checks[arm] = dict(rule=rule, eligible_certificates=len(pool.entries), admitted=keep)
        if not keep:
            admitted[arm] = dict(seal, output=None)
    return admitted, checks


def seal_case(entries, tag, timings):
    raw = {}
    for arm in run.ENGINES:
        name = f"fresh_{tag}_{arm}"
        path = run.output(name)
        if name in timings:
            raw[arm] = dict(output=pin(path) if path.is_file() else None, timing=timings[name])
    admitted, checks = arm_admission(grade_module(), entries[tag], raw)
    watch.checkpoint(f"FRESH_{tag}_SEAL", status="SEALED", engines=raw, admitted=admitted, watchdog_checks=checks)
    return raw, admitted, checks


def stage1(control, binary):
    watch.checkpoint("FRESH_RUN_START", status="RUNNING", order=ORDER, arms=run.ENGINES)
    receipts = [OUT / name for name in ("START.json", "STAGE0_START.json", "STAGE0.json", "FRESH_RUN_START.json")]
    results, union_inputs, watchdog_checks = {}, {}, {}
    blocker = None
    try:
        entries = prepare_roots(control, binary)
        receipts.append(OUT / "FRESH_ROOTS.json")
        run.environment()
        for tag in ORDER:
            case_receipt = OUT / f"FRESH_{tag}_SEAL.json"
            if case_receipt.is_file():
                prior = read(case_receipt)
                raw, admitted, checks = (prior[key] for key in ("engines", "admitted", "watchdog_checks"))
                for seal in raw.values():
                    if seal["output"]:
                        verify(seal["output"])
            else:
                jobs = [run.run_job("fresh", tag, 1200, entries[tag], arm, SOLVER) for arm in run.ENGINES]
                if not all(run.output(job.name + ".timing").is_file() for job in jobs):
                    if any(run.output(job.name).exists() or run.output(job.name + ".timing").exists() for job in jobs):
                        raise RuntimeError(f"{tag}: existing unsealed run evidence, refusing to repeat any job")
                    try:
                        run.batch(jobs)
                    finally:
                        timings = {}
                        for job in jobs:
                            path = run.output(job.name + ".timing")
                            if path.is_file():
                                timing = read(path)
                                if timing.get("reaped") and (timing["returncode"] == 0 or timing["watchdog"]):
                                    timings[job.name] = timing
                        if timings:
                            results[tag], union_inputs[tag], watchdog_checks[tag] = seal_case(entries, tag, timings)
                            receipts.append(case_receipt)
                if tag not in results:
                    timings = {job.name: read(run.output(job.name + ".timing")) for job in jobs}
                    assert all(row["reaped"] and (row["returncode"] == 0 or row["watchdog"]) for row in timings.values())
                    raw, admitted, checks = seal_case(entries, tag, timings)
            if tag not in results:
                results[tag], union_inputs[tag], watchdog_checks[tag] = raw, admitted, checks
                receipts.append(case_receipt)
    except (Exception, KeyboardInterrupt) as error:
        blocker = repr(error)
        print(blocker, flush=True)

    omitted = [[tag, arm] for tag in ORDER for arm in run.ENGINES if arm not in results.get(tag, {})]
    status = "PARTIAL" if omitted or blocker else "SEALED"
    watch.checkpoint("FRESH_SEAL", status=status, cases=results, union_inputs=union_inputs,
                     watchdog_checks=watchdog_checks, omitted=omitted, blocker=blocker)
    if results:
        grade_module().select_all("fresh", entries, union_inputs)
    else:
        watch.checkpoint("FRESH_DECISIONS", status=status, cases={}, files={})
    run.publish([Path(__file__), *receipts, OUT / "FRESH_SEAL.json", OUT / "FRESH_DECISIONS.json"],
                "Seal step 1498 fresh puzzle outputs and C1 decisions")
    return status


def stage2():
    # Observe the remote branch before this process can open any evaluator input.
    run.git("fetch", "origin", "main")
    for name in ("FRESH_ROOTS", "FRESH_SEAL", "FRESH_DECISIONS"):
        run.published(OUT / f"{name}.json")
    published = run.git("log", "-1", "--format=%H", "origin/main", "--", OUT / "FRESH_SEAL.json").decode().strip()
    seal = read(OUT / "FRESH_SEAL.json")
    assert seal["status"] == "SEALED" and not seal["omitted"] and tuple(seal["cases"]) == ORDER
    watch.checkpoint("FRESH_GRADE_START", status="REPLAY", stage1_commit=published)
    with deadline(min(start()["stage2_seconds"], remaining() - watch.RESERVE)):
        grades = grade_module()
        sealed = read(PACKETS)
        plan = read(verify(sealed["plan"])["path"])
        sampler = read(verify(plan["generator"])["path"])
        for item in sampler["source_model_pins"]:
            verify(item)
        for book in plan["cases"].values():
            verify(book["raw"])
        # The frozen generator opens the seed file here, after the remote seal check.
        packets, keys, offsets, attempts = frozen.generate(plan)
        assert packets == sealed["cases"] and attempts == sealed["null_attempts"]
        assert {tag: frozen.digest(key) for tag, key in keys.items()} == sealed["answer_sha256"]
        entries = read(OUT / "FRESH_ROOTS.json")["cases"]
        decisions = read(OUT / "FRESH_DECISIONS.json")["cases"]
        pools = {tag: grades.solution_pool(entries[tag], arms) for tag, arms in seal["union_inputs"].items()}
        verdicts = grades.grade_all(pools, decisions, keys, inputs.MINIMUM)
        for tag, checks in seal["watchdog_checks"].items():
            for arm, check in checks.items():
                if not check["admitted"]:
                    raw = grades.solution_pool(entries[tag], {arm: seal["cases"][tag][arm]})
                    report = grades.grade_all({tag: raw}, {tag: dict(decisions[tag], C1=None)}, keys,
                                              inputs.MINIMUM)[tag]["arms"][arm]
                    verdicts[tag]["arms"][arm].update(report, eligible_for_union=False)
        count = sum(verdicts[tag]["passed"] for tag in frozen.PLANTS)
        null = verdicts[frozen.NULL]
        # A reaped cap that abstained counts as an empty arm under the handoff rule.
        silent = null["C1"] is None and null["readable"] == 0
        null["null_silent"] = silent
        watch.checkpoint("FRESH_GRADE", status="PASS" if count >= 3 and silent else "FAIL", cases=verdicts,
                         c1_passes=count, null_silent=silent, exact_input_regeneration=True,
                         answer_sha256=sealed["answer_sha256"], null_attempts=attempts,
                         answer_replay_offsets=offsets, revealed_seeds=read(frozen.SECRETS))


def main(action):
    setup_run()
    if action == "preflight":
        stage0()
    elif action == "solve":
        assert read(OUT / "STAGE0.json")["status"] == "PASS" and remaining() > watch.RESERVE
        control = read(HISTORY / "CONTROL_INPUTS.json")
        stage1(control, WORK / "root_export")
    elif action == "grade":
        stage2()
    else:
        raise ValueError(action)


if __name__ == "__main__":
    action, = sys.argv[1:]
    try:
        main(action)
    except Exception as error:
        watch.checkpoint(f"{action.upper()}_ERROR", status="ERROR", error=repr(error))
        raise
