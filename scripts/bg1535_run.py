"""Reproduce the frozen E+P arm on the archived 29-card practice puzzle roots."""
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path
from random import Random
import ctypes
import os
import platform
import shutil
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "generated/bg1535"
OUT = ROOT / "results/budget29_1535_20261120"
LANE2 = ROOT.with_name("NoitaEyePuzzle-lane2")
P391 = ROOT / "results/known391_1525_20261120"
P400 = ROOT / "results/known718_1520_20261120"
FREEZE = ROOT / "results/known25_1493_20261120"
PYTHON = Path.home() / "eyeloop/venv/bin/python"
SOLVER = WORK / "solver"
GIB = 1 << 30
MISS391, MISS400, PILOT, NULL = "391-en0", "400-en1", "391-open-fi0", "391-shuffle"
TEXTS, MINIMUM, CLOSEOUT = 400, 1007, 240

from cn1420_run import resident
from sc1409_replay_io import Case, native_input, parse, pin, read, text_hash, verify, write


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def utc():
    return datetime.now(timezone.utc).isoformat()


def configure():
    os.chdir(ROOT)
    for directory in (OUT, WORK / "outputs", WORK / "archive", WORK / "answers", WORK / "assets",
                      WORK / "tmp", WORK / "cache", SOLVER / "scripts", SOLVER / "inputs"):
        directory.mkdir(parents=True, exist_ok=True)
    for key in ("TMPDIR", "TMP", "TEMP"):
        os.environ[key] = str(WORK / "tmp")
    for key in ("PYTHONPYCACHEPREFIX", "XDG_CACHE_HOME", "CLANG_MODULE_CACHE_PATH"):
        os.environ[key] = str(WORK / "cache")
    for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS",
                "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS", "RAYON_NUM_THREADS"):
        os.environ[key] = "1"
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)


def checkpoint(name, **fields):
    start = read(OUT / "START.json")["awake_clock"]
    row = dict(utc=utc(), awake_seconds=round(awake() - start, 3),
               remaining_seconds=round(start + 12600 - awake(), 3), free_bytes=shutil.disk_usage(WORK).free,
               **fields)
    write(OUT / f"{name}.json", row)
    print(name, row["awake_seconds"], fields.get("status", ""), flush=True)


def copy(spec, dest, source=None):
    origin = Path(spec["path"]) if source is None else source
    original = verify(dict(spec, path=str(origin)))
    shutil.copy2(origin, dest)
    return dict(source=original, copied=verify(dict(spec, path=str(dest))))


def case_from(packet, assets):
    lang = packet["language"]
    case = Case(29, 27, {}, {0: list(range(29))}, packet["ciphertext"], packet["crib"],
                str(assets / f"lm_{lang}.bin"), str(assets / f"S_{lang}.bin"))
    assert list(case.readers) == packet["readers"]
    return case


def run_child(name, cap, command, observer=None, cwd=ROOT):
    free, begun, stamp = shutil.disk_usage(WORK).free, awake(), utc()
    assert free >= 6 * GIB, f"{name}: launch disk floor, {free} bytes"
    argv = [str(arg) for arg in command(begun)]
    checkpoint(f"{name.upper()}_LAUNCH", status="RUNNING", command=argv, cap_seconds=cap,
               free_bytes_before=free)
    log = WORK / "outputs" / f"{name}.log"
    with log.open("w") as stream:
        process = subprocess.Popen(argv, cwd=cwd, stdout=stream, stderr=subprocess.STDOUT)
    peak = 0
    reason = None
    try:
        while True:
            peak = max(peak, resident(process.pid))
            pid, status, usage = os.wait4(process.pid, os.WNOHANG)
            elapsed = awake() - begun
            if pid:
                process.returncode = os.waitstatus_to_exitcode(status)
                peak = max(peak, usage.ru_maxrss)
            cutoff = observer(elapsed, peak, bool(pid)) if observer else None
            if pid:
                if peak >= 4 * GIB:
                    reason = "memory"
                break
            if peak >= 4 * GIB or elapsed >= cap or cutoff:
                reason = ("memory" if peak >= 4 * GIB else cutoff or "time")
                process.kill()
                _, status, usage = os.wait4(process.pid, 0)
                process.returncode = os.waitstatus_to_exitcode(status)
                peak = max(peak, usage.ru_maxrss)
                if observer:
                    observer(awake() - begun, peak, True)
                break
            time.sleep(.2 if observer else .15)
    finally:
        if process.returncode is None:
            process.kill()
            process.wait()
    return dict(command=argv, launched_utc=stamp, free_bytes_before=free, budget_seconds=cap,
                awake_seconds=round(awake() - begun, 6), watchdog=reason, peak_rss_bytes=peak,
                returncode=process.returncode, reaped=True, cpu_seconds=usage.ru_utime + usage.ru_stime,
                log=pin(log))


def generate_answer(plan, seal, seeds, tag, case, label):
    from fg1389_run import model_source
    from kn25_1493_fresh import digest
    from lf1458_family import make_context
    from ds1484_packets import replay

    assert digest(seeds) == plan["seeds_sha256"]
    body = plan["cases"][tag]["body"]
    body_record = copy(body, WORK / "archive" / f"{label}.body.txt", LANE2 / body["path"])
    configure()
    model, ring = model_source(plan["framing"]), make_context(plan["readers"])
    text, _ = model["source"](Path(body_record["copied"]["path"]).read_text(), seeds[tag]["source_seed"])
    key, _ = ring["keygen"](seeds[tag]["key_seed"], 29)
    key = dict(key, plaintext=text)
    assert digest(key) == seal["answer_sha256"][tag]
    assert len(replay(case.packet(), key)) == 1027
    return key, body_record


def prepare(stage_deadline):
    import numpy
    import pysat
    import pysolvers
    import kn25_1493_eager as eager
    import kn25_1493_grade as grades
    from kn25_1493_fresh import digest
    from fg1389_run import match_null
    from lb1394_common import LENGTHS, READERS

    configure()
    freeze = read(FREEZE / "FREEZE.json")
    expected = {item["path"]: item for item in (*freeze["sources"], *freeze["deps"], *freeze["receipts"])}
    plans = {num: read(folder / "FRESH_PLAN.json") for num, folder in ((391, P391), (400, P400))}
    old391 = LANE2 / "generated/k391_1525"
    old400 = LANE2 / "generated/k718_1520"
    archives = {391: read(P391 / "FRESH_ROOTS.json"), 400: read(P400 / "FRESH_ROOTS.json")}
    opened = read(P391 / "OPENED_ROOTS.json")
    assert freeze["versions"] == dict(python=platform.python_version(), pysat=pysat.__version__,
                                      numpy=numpy.__version__)
    runtime_pins = {Path(row["path"]).resolve(): row for row in plans[391]["dependencies"]}
    runtime = [verify(runtime_pins[path]) for path in (Path(pysolvers.__file__).resolve(), PYTHON.resolve())]
    assert eager.SEED == 1409 and freeze["settings"]["eager"] == "E+P"
    assert freeze["pool_limit_per_engine"] == 400
    scripts = []
    for spec in archives[391]["answer_free_solver_export"]:
        path = Path(spec["path"])
        if path.parent.name != "scripts":
            continue
        rel = f"scripts/{path.name}"
        assert spec["sha256"] == expected[rel]["sha256"]
        verify(expected[rel])
        other = next(row for row in archives[400]["answer_free_solver_export"]
                     if Path(row["path"]).parent.name == "scripts" and Path(row["path"]).name == path.name)
        assert verify(other)["sha256"] == spec["sha256"]
        scripts.append(dict(copy(spec, SOLVER / rel), also_verified=other))
    selector = [verify(expected[path]) for path in (
        "scripts/kn25_1493_grade.py", "scripts/pf1474_select.py", "scripts/pf1474_common.py",
        "scripts/lr1434_score.py", "scripts/lf1458_grade.py", "scripts/rv1454_grade.py",
        str(grades.c1.GUARDS.relative_to(ROOT)))]
    assets = []
    for spec in read(FREEZE / "CONTROL_INPUTS.json")["assets"]:
        name = Path(spec["path"]).name
        other = verify(dict(spec, path=str(old400 / "fresh_run/fresh_solver/assets" / name)))
        assets.append(dict(copy(spec, WORK / "assets" / name, old391 / "fresh/solver/assets" / name),
                           also_verified=other))
    exporter = copy(opened["root_exporter"], WORK / "root_export", old391 / "root_export")
    (WORK / "root_export").chmod(0o700)
    sealed = {391: read(P391 / "FRESH_PACKETS.json"), 400: read(P400 / "FRESH_PACKETS.json")}
    vault = old391 / "evaluator/fresh_seeds.json"
    seeds_record = copy(pin(vault), WORK / "answers/391-seeds.json", vault)
    seeds = {391: read(seeds_record["copied"]["path"]),
             400: read(P400 / "FRESH_GRADE.json")["revealed_seeds"]}
    assert digest(seeds[400]) == digest(read(old400 / "answers/fresh_vault/seeds.json"))
    assert match_null(sealed[391]["cases"]["fresh_en0"], seeds[391]["fresh_null_en"]) == (
        sealed[391]["cases"]["fresh_null_en"], sealed[391]["null_attempts"])

    manifest = {}
    for label, num, tag in ((MISS391, 391, "fresh_en0"), (MISS400, 400, "fresh_en1"),
                            (NULL, 391, "fresh_null_en"), (PILOT, 391, "fresh_fi0"),
                            ("391-archived-fi0", 391, "fresh_fi0")):
        is_pilot = label == PILOT
        case = case_from((read(P391 / "OPENED_PACKETS.json") if is_pilot else sealed[num])["cases"][tag],
                         WORK / "assets")
        sizes = [row.index(None) for row in case.crib]
        assert tuple(map(len, case.crib)) == LENGTHS and tuple(case.readers) == READERS
        assert sum(sizes) == num and all(all(x is None for x in row[n:]) for row, n in zip(case.crib, sizes))
        refs = opened if is_pilot else archives[num]
        export = refs.get("solver_export", refs.get("answer_free_solver_export"))
        prior = refs["cases"][tag]
        launched = next(item for item in export if Path(item["path"]).name == f"{tag}.txt")
        archive_packet = WORK / "archive" / f"{label}.txt"
        packet = SOLVER / "inputs" / f"{label}.txt"
        root = SOLVER / "inputs" / f"{label}.root.json"
        if is_pilot:
            old_assets = old391 / "fresh_solver/assets"
            original = replace(case, lm=str(old_assets / "lm_fi.bin"), source_model=str(old_assets / "S_fi.bin"))
            native_input(original, archive_packet, 1200)
            archive_pin = verify(dict(launched, path=str(archive_packet)))
            trimmed = replace(original, ciphertext=[row[:n] for row, n in zip(case.ciphertext, sizes)],
                              crib=[row[:n] for row, n in zip(case.crib, sizes)])
            root_input = WORK / "archive" / f"{label}.root.txt"
            native_input(trimmed, root_input, 90)
            prefix_pin = verify(dict(prior["root_input"], path=str(root_input)))
            assert awake() + 90 < stage_deadline
            timing = run_child("pilot-export", 90, lambda _: [WORK / "root_export", root_input, root, "root"])
            assert timing["returncode"] == 0 and not timing["watchdog"]
            root_spec = dict(rebuilt=pin(root), original_receipt=prior["root"], prefix=prefix_pin, timing=timing)
        else:
            archive_pin = copy(launched, archive_packet)
            source_root = next(item for item in export if Path(item["path"]).name == f"{tag}.root.json")
            assert prior["root"]["sha256"] == source_root["sha256"]
            root_spec = copy(source_root, root)
        assert replace(parse(archive_packet), lm=case.lm, source_model=case.source_model) == case
        native_input(case, packet, 1200)
        # Only two score-table paths differ from the exact archived launcher packet.
        packed = packet.read_text().replace(case.lm, parse(archive_packet).lm)
        packed = packed.replace(case.source_model, parse(archive_packet).source_model)
        assert packed == archive_packet.read_text()
        root_data = read(root)
        assert root_data["status"] == "ROOT_COMPLETE" and root_data["root_consistent"]
        spec = dict(packet=pin(packet), archived_packet=archive_pin, root=pin(root), root_provenance=root_spec,
                    prefixes=sizes)
        if label in (MISS391, MISS400, PILOT):
            if is_pilot:
                key_path = old400 / f"answers/{tag}.json"
                key = read(key_path)
                assert digest(key) == read(P391 / "OPENED_PACKETS.json")["opened_answer_commitments"][tag]
                provenance = pin(key_path)
            else:
                key, provenance = generate_answer(plans[num], sealed[num], seeds[num], tag, case, label)
            dest = WORK / "answers" / f"{label}.json"
            write(dest, key)
            dest.chmod(0o600)
            spec.update(answer=pin(dest), answer_provenance=provenance)
        if label == "391-archived-fi0":
            old = read(P391 / "FRESH_fresh_fi0_SEAL.json")["engines"]["eager"]["output"]
            spec["certificate_archive"] = copy(old, WORK / "archive/1528-fi0-eager.json", LANE2 / old["path"])
        manifest[label] = spec

    receipts = {
        MISS391: (P391, "FRESH_fresh_en0_SEAL", old391),
        MISS400: (P400, "FRESH_fresh_en1_SEAL", old400 / "fresh_run"),
        NULL: (P391, "FRESH_fresh_null_en_SEAL", old391),
        PILOT: (P391, "PILOT_fresh_fi0_SEAL", None),
    }
    archived_commands = {}
    for name, (folder, receipt, origin) in receipts.items():
        timing = read(folder / f"{receipt}.json")["engines"]["eager"]["timing"]
        command = timing["command"]
        if origin:
            disk_timing = read(origin / "outputs" / Path(command[5]).with_suffix(".timing.json").name)
            assert timing == disk_timing
        assert command[0:2] == [str(PYTHON), "-B"]
        assert Path(command[2]).name == "kn25_1493_eager.py" and command[7] == "400" and command[9] == "E+P"
        assert abs(float(command[6]) - float(command[8]) - 1199.2) < 1e-6
        archived_commands[name] = command

    write(WORK / "manifest.json", manifest)
    checkpoint("INPUTS", status="VERIFIED", cases=manifest, solver_scripts=scripts, runtime=runtime,
               selector=selector, assets=assets, seed_file=seeds_record, exporter=exporter,
               archived_commands=archived_commands, solver_seed=eager.SEED)


def check_root(label):
    from ds1484_packets import decrypt, legal_row
    from kn25_1493_checks import assumptions, build, check_key, load
    from pysat.solvers import Cadical300
    from sc1409_sat import FALSE, SEED

    spec = read(WORK / "manifest.json")[label]
    case, root = load(spec)
    key = read(verify(spec["answer"])["path"])
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = build(solver, case, root, "eager")
        check_key(model, solver, key, "eager")
        result = dict(status="SAT", cnf=model.formula.counts(), supplied_key_exact_messages=9)
        if label == MISS391:
            sizes = [row.index(None) for row in case.crib]
            prefix = [row[:n] for row, n in zip(case.crib, sizes)]
            cipher = [row[:n] for row, n in zip(case.ciphertext, sizes)]
            rng = Random(1493_7030)
            for attempt in range(6000):
                letter = 1 + attempt % (case.a - 1)
                row = list(range(case.n))
                a, b, c, d = rng.sample(row, 4)
                if attempt % 2:
                    c = b
                row[a], row[b] = row[b], row[a]
                row[c], row[d] = row[d], row[c]
                if row == key["T"][letter] or not legal_row(row, letter, case.readers, case.n):
                    continue
                moves = key["T"].copy()
                moves[letter] = row
                given = assumptions(model, dict(q=key["q"], T=moves))
                if FALSE in given or decrypt(cipher, key["q"], moves, case.readers, prefix) != prefix:
                    continue
                if decrypt(case.ciphertext, key["q"], moves, case.readers, case.crib) is not None:
                    continue
                assert solver.solve(assumptions=given) is False
                result["wrong_row"] = dict(status="UNSAT", letter=letter, row=row, attempt=attempt,
                                           keeps_all_known_reads=True, all_other_rows_and_names_supplied=True)
                break
            assert "wrong_row" in result
    write(WORK / "outputs" / f"check-{label}.json", result)


def verify_certificate(case, record):
    from ds1484_packets import replay
    from nm1399_run import physical

    key = record["witness"]
    physical(case.packet(), key, key["plaintext"], case.names, case.moves)
    assert len(replay(case.packet(), key)) == 1027
    assert text_hash(key["plaintext"]) == record["text_sha256"]


def search(label, cap, tail=False):
    import kn25_1493_grade as grades
    from ds1484_packets import replay

    configure()
    spec = read(WORK / "manifest.json")[label]
    packet = Path(verify(spec["packet"])["path"])
    root = Path(verify(spec["root"])["path"])
    case = parse(packet)
    result_path = WORK / "outputs" / f"{label}.json"
    engine = SOLVER / "scripts/kn25_1493_eager.py"
    verify(dict(pin(ROOT / "scripts" / engine.name), path=str(engine)))
    trace, checked = [], []
    raw = {}
    mtime = first_cert = first_seen = None
    sample_at = 0

    def observe(elapsed, peak, final):
        nonlocal raw, mtime, first_cert, first_seen, sample_at
        if result_path.exists():
            changed = result_path.stat().st_mtime_ns
            if changed != mtime:
                raw = read(result_path)
                mtime = changed
                rows = raw["certificates"]
                assert len(checked) <= len(rows) <= TEXTS
                for record in rows[len(checked):]:
                    verify_certificate(case, record)
                    checked.append(record["text_sha256"])
                    if first_cert is None:
                        first_cert = raw["solver_startup_seconds"] + record["seconds"]
                        first_seen = elapsed
                        print(label, "FIRST CERT", round(first_cert, 3), flush=True)
        if elapsed >= sample_at or final:
            counts = raw.get("sat", {})
            sample = dict(elapsed=round(elapsed, 3), utc=utc(), conflicts=counts.get("conflicts"),
                          restarts=counts.get("restarts"), peak_rss_bytes=max(peak, raw.get("peak_rss_bytes", 0)),
                          snapshot_elapsed=raw.get("elapsed"), certificates=len(checked),
                          first_model_seconds=raw.get("first_model_seconds"), first_certificate_seconds=first_cert,
                          final=final)
            trace.append(sample)
            write(OUT / f"{label}-progress.json", trace)
            print(label, sample, flush=True)
            while sample_at <= elapsed:
                sample_at += 300
        if tail and first_cert is not None and elapsed >= first_cert + 1200:
            return "certificate_tail"

    timing = run_child(label, cap, lambda start: [PYTHON, "-B", engine, packet, root, result_path,
                                                 start + cap - .8, TEXTS, start, "E+P"],
                       observe, cwd=SOLVER)
    assert raw and raw["arm"] == "E+P" and not raw["replay_rejections"]
    assert timing["returncode"] == 0 or timing["watchdog"] in {"time", "certificate_tail", "memory"}, timing
    assert checked == [row["text_sha256"] for row in raw["certificates"]]
    grades.WORK = WORK
    seal = dict(output=pin(result_path), timing=timing)
    pool, arms = grades.solution_pool(spec, {"eager": seal})
    choice, rule = grades.c1.choose_c1(pool, grades.c1.ranked(pool))
    exists = bool(choice)
    eligible = choice is not None and timing["watchdog"] in {None, "time", "certificate_tail", "memory"}
    reference = replay(case.packet(), read(verify(spec["answer"])["path"])) if "answer" in spec else None
    scores = [sum(a == b for a, b in zip(row["flat"], reference, strict=True))
              for row in pool.entries] if reference else []
    picked = None
    if eligible:
        witness = WORK / "outputs" / f"{label}-C1.json"
        write(witness, choice["witness"])
        residual = [idx for idx, (a, b) in enumerate(zip(choice["flat"], reference, strict=True))
                    if a != b] if reference else None
        picked = dict(correct=len(reference) - len(residual) if reference else None, exact_messages=9,
                      certified_residual_positions=residual, rule=rule, rank=choice["rank"],
                      text_sha256=choice["text_sha256"], witness=pin(witness))
    passed = bool(picked and reference and picked["correct"] >= MINIMUM)
    wrong = bool(exists and (not reference or not passed))
    complete = timing["watchdog"] != "memory"
    checkpoint(label.upper(), status="DONE" if complete else "MEMORY_WATCHDOG",
               timing=timing, solver_status=raw["status"], solver_counts=raw["sat"], initial_cnf=raw["initial_cnf"],
               first_model_seconds=raw["first_model_seconds"], first_certificate_seconds=first_cert,
               first_certificate_observed_seconds=first_seen, legal_certificates_replayed=len(checked),
               admitted_certificates=len(pool.entries), certificate_hashes=checked,
               readable=sum(row["old4"] >= grades.FLOOR for row in pool.entries),
               best_correct=max(scores, default=None), C1=picked, C1_rule=rule, passed=passed, wrong_pick=wrong,
               complete=complete, raw=seal["output"], arm=arms["eager"])
    return passed, complete


def campaign():
    start = read(OUT / "START.json")["awake_clock"]
    hard = start + 12600
    stage0 = start + 2100
    checkpoint("STAGE0_START", status="RUNNING", deadline_seconds=2100)
    try:
        prepare(stage0)
        manifest = read(WORK / "manifest.json")
        spec = manifest["391-archived-fi0"]
        old = read(verify(spec["certificate_archive"]["copied"])["path"])
        archived = old["certificates"][0]
        verify_certificate(parse(spec["packet"]["path"]), archived)
        checks = {"1528_fi0_certificate": dict(exact_messages=9, text_sha256=archived["text_sha256"])}
        for label in (MISS391, MISS400):
            cap = min(240, stage0 - awake() - 1205)
            assert cap > 0, "Stage 0 time left for checks and full pilot"
            timing = run_child(f"check-{label}", cap, lambda _: [PYTHON, "-B", __file__, "check", label])
            assert timing["returncode"] == 0 and not timing["watchdog"], timing
            checks[label] = dict(result=read(WORK / "outputs" / f"check-{label}.json"), timing=timing)
        checkpoint("STAGE0_CHECKS", status="PASS", checks=checks)
        assert awake() + 1200 < stage0, "Stage 0 time left for full pilot"
        passed, complete = search(PILOT, 1200)
        if not (passed and complete):
            checkpoint("STAGE0", status="FAIL", reason="Opened FI0 pilot did not qualify")
            return
        checkpoint("STAGE0", status="PASS")
    except Exception as exc:
        checkpoint("STAGE0", status="ERROR", reason=str(exc))
        raise

    checkpoint("STAGE1_START", status="RUNNING", order=[MISS391, MISS400], planned_caps=[4200, 4200])
    search(MISS391, 4200, tail=True)
    available = hard - awake() - CLOSEOUT - 10
    shuffle_cap = 1500 if available >= 4200 + 1500 else 900
    second = min(4200, int(available - shuffle_cap))
    if second > 0:
        search(MISS400, second, tail=True)
    checkpoint("STAGE1", status="DONE" if second > 0 else "TIME_LIMIT", second_cap=max(0, second))
    checkpoint("STAGE2_START", status="RUNNING", time_cap=shuffle_cap)
    if awake() + shuffle_cap + CLOSEOUT <= hard:
        search(NULL, shuffle_cap)
        checkpoint("STAGE2", status="DONE")
    else:
        checkpoint("STAGE2", status="TIME_LIMIT")


if __name__ == "__main__":
    def interrupt(signum, frame):
        raise KeyboardInterrupt(f"Received signal {signum}")

    for sig in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
        signal.signal(sig, interrupt)
    configure()
    if len(sys.argv) == 3 and sys.argv[1] == "check":
        check_root(sys.argv[2])
    else:
        assert len(sys.argv) == 1
        campaign()
