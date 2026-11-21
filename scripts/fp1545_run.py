"""Stages and receipts for the trace-preserving E+P puzzle experiment."""
from contextlib import contextmanager
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys

from fp1545_watch import OUT, PYTHON, ROOT, WORK, awake, checkpoint, configure, start_clock, supervise
from sc1409_replay_io import parse, pin, read, text_hash, verify, write

SOURCE = ROOT / "generated/sd1540"
SOLVER = SOURCE / "solver"
PINS = ROOT / "results/randdec29_1543_20261121/INPUTS.json"
KEY_PINS = ROOT / "results/seedport29_1540_20261121/INPUTS.json"
RESULT400 = ROOT / "results/budget29_1535_20261120/400-EN1.json"
BG_LANE = ROOT.with_name("NoitaEyePuzzle-lane3")
EN400, EN391, P1, P3, P4 = "400-en1", "1528-en1", "360-p1", "360-p3", "360-p4"
PANEL = (EN400, EN391, P1, P3, P4)


def stage_start(stage, limit=None):
    now = awake()
    deadline = start_clock() + read(OUT / "START.json")["cap_seconds"] - 180
    if (OUT / "RESUME.json").exists():
        deadline = read(OUT / "RESUME.json")["awake_deadline"] - 180
    if limit is not None:
        anchor = start_clock() if stage == "STAGE0" else now
        deadline = min(deadline, anchor + limit)
    checkpoint(stage + "_START", status="RUNNING", deadline_awake=deadline,
               seconds_available=round(deadline - now, 3))
    assert deadline > now, stage
    return deadline


def inputs():
    import numpy
    import pysolvers

    prior = read(PINS)
    manifest = read(verify(prior["manifest"])["path"])
    for label, row in prior["cases"].items():
        assert all(row[key] == manifest[label][key] for key in ("packet", "root", "known"))
        packet = parse(verify(row["packet"])["path"])
        assert packet.packet() == parse(verify(row["source_packet"])["path"]).packet()
        assert packet.n == 29 and packet.a == 27
        assert packet.readers == [i * 29 // 27 for i in range(27)]
        assert list(map(len, packet.crib)) == list(map(len, packet.ciphertext))
        assert len(packet.crib) == 9 and sum(map(len, packet.crib)) == 1027
        assert sum(line.index(None) for line in packet.crib) == row["known"]
        assert packet.moves == {0: list(range(29))} and not packet.names
        root = read(verify(row["root"])["path"])
        assert root["root_consistent"] and root["status"] == "ROOT_COMPLETE"
        assert all(path == prior["tables"][Path(path).name]["path"]
                   for path in (packet.lm, packet.source_model))
    for item in (*prior["solver"].values(), *prior["tables"].values(), *prior["C1"],
                 *prior["runtime"], prior["controller"], prior["step1541"]):
        verify(item)
    verify(dict(prior["controller"], path=str(BG_LANE / "scripts/bg1535_run.py")))
    assert numpy.__version__ == prior["numpy_version"]
    assert all(any(Path(row["path"]).resolve() == Path(path).resolve() for row in prior["runtime"])
               for path in (pysolvers.__file__, sys.executable))
    archived = read(RESULT400)["raw"]
    local = dict(archived, path=str(SOURCE / "archive/1535-400-en1-certificates.json"))
    for item in (archived, local):
        verify(item)
    checkpoint("INPUTS", status="PASS", parent=pin(PINS), cases=prior["cases"],
               archive_certificate=archived, local_archive=local,
               runtime=prior["runtime"], engine=prior["solver"]["kn25_1493_eager.py"])
    return manifest


def job(name, cap, action, *args):
    output = WORK / "outputs" / f"{name}.json"

    def command(begun):
        prefix = [PYTHON, "-B", ROOT / "scripts/fp1545_worker.py", action]
        if action == "search":
            spec, calls, mode = args
            return [*prefix, spec["packet"]["path"], spec["root"]["path"], output,
                    begun + cap - (3 if mode == "profile" else 2), begun, calls, mode]
        if action == "raw":
            spec, *formula = args
            return [*prefix, spec["packet"]["path"], spec["root"]["path"], output, begun + cap - 8,
                    *formula]
        if action == "check":
            spec, *wrong = args
            return [*prefix, *(spec[field]["path"] for field in ("packet", "root", "answer")), output, *wrong]
        assert action == "toys"
        return [*prefix, output]

    return name, cap, command, SOLVER


def outcome(name, suffix=".json"):
    return read(WORK / "outputs" / (name + suffix))


def trace(name):
    path = WORK / "outputs" / f"{name}.trace.jsonl"
    return [json.loads(line) for line in path.read_text().splitlines()]


def successful(timing):
    return timing["returncode"] == 0 and timing["watchdog"] is None


def stage0():
    deadline = stage_start("STAGE0", 1800)
    cases = inputs()
    from ds1484_packets import replay
    from nm1399_run import physical

    first = read(verify(read(RESULT400)["raw"])["path"])["certificates"][0]
    packet = parse(cases[EN400]["packet"]["path"])
    witness = first["witness"]
    physical(packet.packet(), witness, witness["plaintext"], packet.names, packet.moves)
    assert len(replay(packet.packet(), witness)) == 1027
    assert first["text_sha256"] == read(RESULT400)["certificate_hashes"][0] == text_hash(witness["plaintext"])
    checkpoint("ARCHIVE_REPLAY", status="PASS", messages=9, characters=1027,
               first_text_sha256=first["text_sha256"])
    prior = read(KEY_PINS)["cases"]
    wrong = verify(read(PINS.parent / "KEY_CHECKS.json")["wrong_row"])["path"]
    checks = {}
    jobs = [job("probe16", 360, "search", cases[EN400], 16, "probe")]
    for label in PANEL:
        assert verify(cases[label]["answer"]) == prior[label]["answer"]
        jobs.append(job("key-" + label, 240, "check", cases[label], *([wrong] if label == EN391 else [])))
    for i in range(0, len(jobs), 2):
        batch = supervise(jobs[i:i + 2], deadline, "STAGE0")
        for name, timing in batch.items():
            assert successful(timing), timing
            checks[name] = dict(timing=timing, result=outcome(name) if name != "probe16" else None)
        checkpoint("KEY_CHECKS", status="PASS" if i + 2 >= len(jobs) else "IN_PROGRESS",
                   checks=checks)
    assert all(checks["key-" + label]["result"]["supplied_key"] == "SAT" for label in PANEL)
    assert checks["key-" + EN391]["result"]["wrong_row"]["status"] == "UNSAT"
    rows = trace("probe16")
    calls = [row for row in rows if "counters" in row]
    old = read(KEY_PINS.parent / "STAGE0.json")["seed_checks"]["15401"]
    assert len(calls) == 16 and all(row["result"] is None for row in calls)
    assert [row["counters"] for row in calls] == old["trajectory"][:16]
    assert outcome("probe16")["initial_cnf"] == old["initial_cnf"]
    checkpoint("STAGE0", status="PASS", historical_matches=16, initial=outcome("probe16")["initial_cnf"],
               first_16=calls, input_formula_sha256=rows[0]["input_clause_sha256"],
               hints=len(rows[0]["setup_hints"]))



def grade(label, name, timing, *, profile=False):
    from ds1484_packets import replay
    import kn25_1493_grade as grades
    from nm1399_run import physical

    started = awake()
    spec = read(SOURCE / "manifest.json")[label]
    path = WORK / "outputs" / f"{name}.json"
    raw = read(path)
    grades.WORK = SOURCE
    pools, arms = grades.solution_pool(spec, {"eager": dict(
        output=pin(path), timing=dict(timing, budget_seconds=timing["cap_seconds"]))})
    choice, rule = grades.c1.choose_c1(pools, grades.c1.ranked(pools))
    first = raw["certificates"][0] if raw["certificates"] else None
    if first:
        physical(pools.case.packet(), first["witness"], first["witness"]["plaintext"],
                 pools.case.names, pools.case.moves)
    selected = None
    if choice:
        chosen_path = path.with_suffix(".C1.json")
        write(chosen_path, choice["witness"])
        selected = pin(chosen_path)
    seal = dict(pool=pin(path), distinct=len(pools.entries), rule=rule, choice=selected,
                choice_sha256=choice["text_sha256"] if choice else None)
    write(path.with_suffix(".seal.json"), seal)
    seconds = awake() - started
    correct, residual = None, None
    if choice and not profile:
        reference = replay(pools.case.packet(), read(verify(spec["answer"])["path"]))
        witness = choice["witness"]
        physical(pools.case.packet(), witness, witness["plaintext"], pools.case.names, pools.case.moves)
        actual = replay(pools.case.packet(), witness)
        residual = [idx for idx, (x, y) in enumerate(zip(reference, actual, strict=True)) if x != y]
        correct = len(reference) - len(residual)
    wrong = bool(choice and correct is not None and correct < 1007)
    return dict(timing=timing, first_seconds=arms["eager"]["first_certificate_seconds"],
                first_text_sha256=first["text_sha256"] if first else None,
                first_witness_sha256=witness_hash(first) if first else None,
                setup_seconds=raw["solver_startup_seconds"] + raw["build_and_root_seconds"],
                counters=raw["sat"], solver_status=raw["status"], profile=maybe_outcome(name, ".profile.json"),
                C1=dict(pick=seal["choice_sha256"], rule=rule, correct=correct, residual=residual),
                wrong_picks=int(wrong), certificate_count=len(pools.entries),
                collection_C1_seconds=seconds, seal=pin(path.with_suffix(".seal.json")))


def witness_hash(record):
    from hashlib import sha256
    return sha256(json.dumps(record["witness"], sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    deadline = stage_start("STAGE1", 2400)
    spec = read(PINS)["cases"][EN400]
    timing = supervise([job("profile", 600, "search", spec, 0, "profile")], deadline, "STAGE1")["profile"]
    assert successful(timing), timing
    assert not outcome("profile")["replay_rejections"]
    graded = grade(EN400, "profile", timing, profile=True)
    p = graded["profile"]
    inside = p["in_engine"]
    transfer = (p["input_read_seconds"] + p["startup_seconds"] + inside.get("snapshot_write", 0)
                + inside.get("solver_delete", 0) + max(0, timing["awake_seconds"] - p["child_seconds"]))
    build = p["build_and_root_inclusive"] - p["input_read_seconds"]
    search = inside["search"]
    wall = timing["awake_seconds"] + graded["collection_C1_seconds"]
    controller = wall - transfer - build - search
    split = dict(formula_build_and_root_seconds=build, native_search_seconds=search,
                 controller_and_C1_seconds=controller, process_and_transfer_seconds=transfer)
    search_fraction = search / wall
    checkpoint("PROFILE", status="COMPLETE", wall_seconds=wall, split=split,
               search_fraction=search_fraction, controller_changes_allowed=search_fraction < .90,
               native_conflicts_per_search_second=graded["counters"]["conflicts"] / search,
               grade=graded)
    raw = supervise([job("raw", 750, "raw", spec)], deadline, "STAGE1")["raw"]
    assert successful(raw), raw
    ceiling = outcome("raw")
    assert ceiling["formula"]["sha256"] == read(OUT / "STAGE0.json")["input_formula_sha256"]
    checkpoint("STAGE1", status="PASS", profile=pin(OUT / "PROFILE.json"), raw_search=ceiling,
               raw_timing=raw, search_fraction=search_fraction,
               controller_changes_allowed=search_fraction < .90)


def matched_raw():
    # Reuse the completed profile and exported formula. Preserve the original Stage 1 deadline.
    stage = read(OUT / "STAGE1.json")
    spec = read(PINS)["cases"][EN400]
    deadline = read(OUT / "STAGE1_START.json")["deadline_awake"]
    assert awake() + 300 <= deadline
    formula = verify(stage["raw_search"]["formula"])["path"]
    checkpoint("MATCHED_RAW_START", status="RUNNING", deadline_awake=deadline)
    watch = supervise([job("matched-raw", 300, "raw", spec, formula)],
                      deadline, "STAGE1_MATCHED_RAW")["matched-raw"]
    assert successful(watch), watch
    raw = outcome("matched-raw")
    assert raw["formula"] == stage["raw_search"]["formula"]
    expected = [row for row in trace("profile") if "counters" in row][:200]
    assert len(expected) == 200 and raw.pop("trace") == expected
    checkpoint("MATCHED_RAW", status="PASS", calls_matching_native=200, raw_search=raw, timing=watch)


def maybe_outcome(name, suffix):
    path = WORK / "outputs" / (name + suffix)
    return read(path) if path.exists() else None


@contextmanager
def module_env(candidate=None):
    original = os.environ["PYTHONPATH"]
    if candidate:
        module = Path(verify(candidate["module"])["path"])
        os.environ["PYTHONPATH"] = str(module.parent) + os.pathsep + original
    try:
        yield
    finally:
        os.environ["PYTHONPATH"] = original


def difference(left, right):
    for index, (a, b) in enumerate(zip(left, right), 1):
        if a != b:
            return dict(row=index, call=a.get("call"), native=a, candidate=b)
    if len(left) != len(right):
        return dict(row=min(len(left), len(right)) + 1, native_rows=len(left), candidate_rows=len(right))
    return None


def check_probe(name, expected_count, timing):
    assert successful(timing), timing
    rows = trace(name)
    assert len(rows) == expected_count * 2 + 1
    assert all(row["call"] == i for i, pair in enumerate(zip(rows[1::2], rows[2::2]), 1)
               for row in pair)
    assert rows[0]["input_clause_sha256"] and rows[0]["setup_hints"]
    return rows


def validate_candidate(candidate, base, base_names, deadline):
    kind = candidate["kind"]
    labels = tuple(base)
    specs = read(PINS)["cases"]
    labels_and_names = {label: f"trace-{kind}-{label}" for label in labels}
    checks = {}
    with module_env(candidate):
        timings = supervise([job(labels_and_names[label], 420, "search", specs[label], 64, "probe")
                             for label in labels], deadline, "STAGE2_CANDIDATE")
        for label, name in labels_and_names.items():
            run_clock = timings[name]
            row = dict(timing=run_clock, matches=False)
            if successful(run_clock):
                profile = outcome(name, ".profile.json")
                assert profile["module"] == candidate["module"]
                result = check_probe(name, 64, run_clock)
                first_difference = difference(base[label], result)
                assert first_difference or result == base[label]
                native_trace = pin(WORK / "outputs" / (base_names[label] + ".trace.jsonl"))
                candidate_trace = pin(WORK / "outputs" / (name + ".trace.jsonl"))
                identical = native_trace["sha256"] == candidate_trace["sha256"]
                assert identical == (first_difference is None)
                row.update(matches=identical, difference=first_difference, calls=64,
                           trace=candidate_trace, native_trace=native_trace)
            checks[label] = row
        toys = None
        if all(row["matches"] for row in checks.values()):
            name = f"toys-{kind}"
            toy_clock = supervise([job(name, 180, "toys")], deadline, "STAGE2_TOYS")[name]
            toy_data = outcome(name) if successful(toy_clock) else {}
            toys = dict(timing=toy_clock, cases=toy_data.get("cases", []))
    passed = bool(toys and len(toys["cases"]) == 10)
    return dict(build=candidate, probes=checks, toys=toys, accepted=passed)


def stage2():
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    deadline = stage_start("STAGE2")
    from fp1545_build import candidates

    specs = read(PINS)["cases"]
    labels = (EN400, P1)
    base_names = {label: f"trace-native-{label}" for label in labels}
    native = supervise([job(base_names[label], 420, "search", specs[label], 64, "probe")
                        for label in labels], deadline, "STAGE2_NATIVE")
    base = {label: check_probe(base_names[label], 64, native[base_names[label]]) for label in labels}
    assert base[EN400][0]["input_clause_sha256"] == read(OUT / "STAGE0.json")["input_formula_sha256"]
    for label, rows in base.items():
        write(OUT / f"TRACE64-{label}.json", rows)
    candidate_runs = []
    for kind in ("pgo-lto", "lto"):
        # Keep a full Stage 3 budget available. Stage 4 can be dropped.
        if deadline - awake() < 4100 + (900 if kind == "pgo-lto" else 450):
            break
        try:
            candidate = candidates(deadline - 4100, kind)
        except (RuntimeError, TimeoutError, AssertionError, FileNotFoundError) as error:
            candidate_runs.append(dict(kind=kind, accepted=False, build_error=str(error)))
            checkpoint("STAGE2_PROGRESS", status="BUILD_REJECTED", candidates=candidate_runs)
            continue
        row = validate_candidate(candidate, base, base_names, deadline - 4100)
        candidate_runs.append(row)
        passed = row["accepted"]
        checkpoint("STAGE2_PROGRESS", status="PASS" if passed else "REJECTED", candidates=candidate_runs)
        if passed:
            checkpoint("STAGE2", status="ACCEPTED", candidate=candidate, candidates=candidate_runs,
                       native=native, calls_per_root=64, roots=list(labels), brute_force_toys=10)
            return
    checkpoint("STAGE2", status="NO_ACCEPTED_CANDIDATE", candidates=candidate_runs, native=native)


def retry_pgo():
    """Give the original PGO build a clean fixed-call training exit."""
    from fp1545_build import candidates

    stage = read(OUT / "STAGE2.json")
    if stage.get("candidate", {}).get("kind") == "pgo-lto":
        return
    deadline = stage_start("STAGE2_PGO_RETRY") - 4100
    assert awake() + 840 <= deadline
    labels = (EN400, P1)
    base_names = {label: f"trace-native-{label}" for label in labels}
    base = {label: read(OUT / f"TRACE64-{label}.json") for label in labels}
    attempted = list(stage["candidates"])
    original = maybe_outcome("pgo-p3", ".timing.json")
    if original:
        checkpoint("TRAINING_INITIAL", status="TIMEOUT", timing=original,
                   last_saved_counters=outcome("pgo-p3")["sat"])
    try:
        candidate = candidates(deadline, "pgo-lto")
        row = validate_candidate(candidate, base, base_names, deadline)
    except (RuntimeError, TimeoutError, AssertionError, FileNotFoundError) as error:
        row = dict(kind="pgo-lto", accepted=False, build_error=str(error))
    attempted.append(dict(row, training_retry=True))
    selected = row["build"] if row["accepted"] else stage.get("candidate")
    checkpoint("STAGE2_PGO_RETRY", status="PASS" if row["accepted"] else "FAILED", result=row)
    checkpoint("STAGE2", status="ACCEPTED" if selected else "NO_ACCEPTED_CANDIDATE",
               candidate=selected, candidates=attempted, native=stage["native"],
               calls_per_root=64, roots=list(labels), brute_force_toys=10 if selected else 0)


def archives():
    p1_seal = ROOT / "results/findesc29_1530_20261120/R360_P1_P1_360_SEAL.json"
    en391_receipt = ROOT / "results/budget391_1537_20261121/391-EN1.json"
    pins = {P1: read(p1_seal)["engines"]["eager"]["output"],
            EN400: read(RESULT400)["raw"], EN391: read(en391_receipt)["raw"]}
    references = {}
    for label, fp in pins.items():
        raw = read(verify(fp)["path"])
        first = raw["certificates"][0]
        start = raw["solver_startup_seconds"]
        references[label] = dict(raw=fp, first_seconds=start + first["seconds"],
                                 setup_seconds=start + raw["build_and_root_seconds"],
                                 first_text_sha256=first["text_sha256"],
                                 first_witness_sha256=witness_hash(first),
                                 certificate_hashes=[row["text_sha256"] for row in raw["certificates"]])
    return references


def git(*args):
    assert shutil.disk_usage(WORK).free >= 6 << 30
    return subprocess.check_output(["git", *map(str, args)], cwd=ROOT, text=True, timeout=35).strip()


def plan():
    stage_start("FREEZE")
    stage = read(OUT / "STAGE2.json")
    assert stage["status"] == "ACCEPTED"
    candidate = stage["candidate"]
    baseline = archives()
    checkpoint("BASELINE", status="FROZEN", cases=baseline)
    plan_path = OUT / "PLAN.md"
    profile = read(OUT / "PROFILE.json")
    path = Path(candidate["module"]["path"]).relative_to(ROOT)
    flags = " ".join(candidate["native_flags"]).replace(str(ROOT) + "/", "")
    plan_path.write_text(f"""# FASTEP29 benchmark freeze

Use the same L1249 puzzle, 29 cards, supplied floor readers, roots, ordered clauses,
phase hints, seed 1409, 240-conflict calls, certificate blockers and C1 as in the
step 1543 pins. Each run starts a single solver from scratch and keeps it alive
between calls. The 400 EN1 profile spent {profile['search_fraction']:.2%} of wall time
inside CaDiCaL. The only candidate change is the build of that library.

The accepted build is `{candidate['kind']}` from the pinned PySAT 1.9.dev17 archive
with its bundled CaDiCaL 3.0 patch. Core flags are `{flags}`.
The local module `{path}` has SHA-256 `{candidate['module']['sha256']}`.
Stage 2 gives the source pin, compiler, native and candidate call comparisons and
all ten exact seven-card enumerations. If used, profile-guided training ran only
on opened 360 P3 and is pinned in TRAINING.json.

| Run order | Root | Arm | Awake cap |
| --- | --- | --- | --- |
| 1 | 360 P1 | Installed native load control | 600 s |
| 2 | 360 P1 | Accepted build | 600 s |
| 3 | 400 EN1 | Accepted build | 2,900 s |
| 4 | 1528 EN1 | Accepted build, if the full cap fits | 3,700 s |

All caps start at child launch. Every run allows up to 400 distinct certificates
and uses the same frozen C1 selection rule at close. For both English walls
retain the controller's 1,200-second post-certificate collection limit. Seal the pool and choice
before grading. A valid read needs a legal key replaying all nine messages and
at least 1,007 of 1,027 correct characters. P1 needs all 1,027. Any C1 pick below
1,007 is wrong. Compare the first certificate's full key and nine plaintexts
to the archived witness and require the same certificate order where the
archived pool overlaps. Compare all overlapping native and candidate P1
trace calls through the earlier stop. Require the native P1 load control to
reproduce the archived first witness and pass C1 before launching the candidate.
Require candidate P1 parity before launching the English benchmark. Stage 4 uses
the same first-witness and C1 checks as 400 EN1.

Use the launch-to-first-certificate times. Subtract process startup and formula
setup from both current and archived native P1 times and divide current by archived
to estimate the load factor. Multiply the archived native 400 EN1 post-setup
time by that factor and add the measured Stage 1 native 400 EN1 setup. Divide
that estimated native time by the current candidate 400 EN1 time. Success requires
at least 2.00 on this ratio, first-witness identity and a valid C1 read with zero
wrong picks. Also report unadjusted ratios and the P1 load factor. P1 is a load
proxy for a historical English run.

Use the 4 GiB watchdog, at least 6 GiB free disk, and one thread in each sequential
benchmark child. All cases were opened synthetic practice puzzles. No new gate
credit accrues. [Input pins](../randdec29_1543_20261121/INPUTS.json)
· [Archived benchmark references](BASELINE.json) · [Stage 2](STAGE2.json)
""")
    return plan_path


def frozen_plan():
    path = OUT / "PLAN.md"
    commit = git("log", "-1", "--format=%H", "--", path.relative_to(ROOT))
    assert commit
    git("merge-base", "--is-ancestor", commit, "origin/main")
    pinned = [path, OUT / "STAGE2.json", OUT / "BASELINE.json", OUT / "PROFILE.json",
              *(ROOT / "scripts" / f"fp1545_{name}.py" for name in ("run", "watch", "worker", "build"))]
    for part in pinned:
        remote = git("show", f"{commit}:{part.relative_to(ROOT)}")
        assert remote == part.read_text().strip(), part
    return dict(commit=commit, plan=pin(path))


def benchmark(label, cap, name, deadline, baseline, candidate=None):
    from ds1484_packets import replay
    from nm1399_run import physical

    spec = read(PINS)["cases"][label]
    case = parse(spec["packet"]["path"])
    path = WORK / "outputs" / f"{name}.json"
    seen = []
    first = None
    modified = None
    sample = 0
    progress = []

    def observe(elapsed, finished):
        nonlocal modified, first, sample
        if path.exists() and (stamp := path.stat().st_mtime_ns) != modified:
            modified = stamp
            raw = read(path)
            for record in raw["certificates"][len(seen):]:
                key = record["witness"]
                physical(case.packet(), key, key["plaintext"], case.names, case.moves)
                assert len(replay(case.packet(), key)) == 1027
                assert record["text_sha256"] == text_hash(key["plaintext"])
                seen.append(record["text_sha256"])
                if first is None:
                    first = record["seconds"] + raw["solver_startup_seconds"]
                    print(name, f"first certificate at {first:.3f} s", flush=True)
        if finished or elapsed >= sample:
            progress.append(dict(seconds=elapsed, certificates=len(seen), first_seconds=first, final=finished))
            write(path.with_suffix(".progress.json"), progress)
            while sample <= elapsed:
                sample += 300
        if label != P1 and first is not None and elapsed >= first + 1200:
            return "certificate_tail"
        return None

    with module_env(candidate):
        timing = supervise([job(name, cap, "search", spec, 0, "benchmark")], deadline,
                           "BENCHMARK", observe=observe)[name]
    assert timing["reaped"], timing
    if not path.exists():
        return dict(timing=timing, status="BEFORE_SNAPSHOT", passed=False)
    grade_row = grade(label, name, timing)
    module = outcome(name, ".module.json")
    expected_module = candidate["module"] if candidate else read(PINS)["runtime"][0]
    assert Path(module["path"]).resolve() == Path(expected_module["path"]).resolve()
    assert module["sha256"] == expected_module["sha256"]
    grade_row["module"] = module
    old = baseline[label]
    grade_row.update(first_witness_matches=grade_row["first_witness_sha256"] == old["first_witness_sha256"],
                     first_text_matches=grade_row["first_text_sha256"] == old["first_text_sha256"],
                     historical_seconds=old["first_seconds"])
    gold = old["certificate_hashes"]
    hashes = [record["text_sha256"] for record in outcome(name)["certificates"]]
    assert hashes == seen[:len(hashes)] or hashes[:len(seen)] == seen
    grade_row["progress"] = pin(path.with_suffix(".progress.json"))
    grade_row["ordered_certificate_prefix"] = bool(hashes) and all(a == b for a, b in zip(hashes, gold))
    grade_row["passed"] = bool((successful(timing) or timing["watchdog"] in ("time", "certificate_tail"))
                               and grade_row["first_witness_matches"] and grade_row["first_text_matches"]
                               and grade_row["ordered_certificate_prefix"]
                               and (grade_row["C1"]["correct"] or 0) >= (1027 if label == P1 else 1007)
                               and not grade_row["wrong_picks"])
    return grade_row


def stage3():
    deadline = stage_start("STAGE3")
    stage = read(OUT / "STAGE2.json")
    assert stage["status"] == "ACCEPTED"
    accepted = stage["candidate"]
    baseline = read(OUT / "BASELINE.json")["cases"]
    plan_pin = frozen_plan()
    checkpoint("PLAN_PUSHED", status="PASS", **plan_pin)
    native_tag, candidate_tag = "benchmark-native-p1", "benchmark-candidate-p1"
    native = benchmark(P1, 600, native_tag, deadline, baseline)
    checkpoint("NATIVE_P1", status="PASS" if native["passed"] else "FAILED", benchmark=native)
    if not native["passed"]:
        checkpoint("STAGE3", status="NATIVE_LOAD_CONTROL_FAILED", native_p1=native)
        return
    p1 = benchmark(P1, 600, candidate_tag, deadline, baseline, accepted)
    left, right = trace(native_tag), trace(candidate_tag)
    # A watchdog may leave a partial final row on disk. Only aligned complete calls count.
    common_rows = (min(len(left), len(right)) - 1) // 2 * 2 + 1
    mismatch = difference(left[:common_rows], right[:common_rows])
    p1["common_trace_calls"] = (common_rows - 1) // 2
    p1["common_trace_difference"] = mismatch
    p1["passed"] = p1["passed"] and p1["common_trace_calls"] >= 64 and mismatch is None
    checkpoint("CANDIDATE_P1", status="PASS" if p1["passed"] else "FAILED", benchmark=p1)
    if not p1["passed"]:
        checkpoint("STAGE3", status="CANDIDATE_P1_FAILED", native_p1=native, candidate_p1=p1)
        return
    wall = benchmark(EN400, 2900, "benchmark-candidate-400", deadline, baseline, accepted)
    profile = read(OUT / "PROFILE.json")["grade"]
    hist_p1 = baseline[P1]
    hist_400 = baseline[EN400]
    factor = ((native["first_seconds"] - native["setup_seconds"])
              / (hist_p1["first_seconds"] - hist_p1["setup_seconds"]))
    estimate = profile["setup_seconds"] + factor * (hist_400["first_seconds"] - hist_400["setup_seconds"])
    time = wall.get("first_seconds")
    corrected = estimate / time if time else None
    raw = hist_400["first_seconds"] / time if time else None
    passed = bool(wall["passed"] and corrected and corrected >= 2)
    checkpoint("STAGE3", status="SPEED_TARGET_MET" if passed else "SPEED_TARGET_UNMET",
               native_p1=native, candidate_p1=p1, candidate_400=wall,
               speedup_p1=native["first_seconds"] / p1["first_seconds"],
               p1_post_setup_load_factor=factor, estimated_native_400_seconds=estimate,
               raw_speedup_400=raw, corrected_speedup_400=corrected, reached_2x=passed)


def stage4():
    deadline = stage_start("STAGE4")
    stage = read(OUT / "STAGE3.json")
    if not stage.get("candidate_400"):
        checkpoint("STAGE4", status="HELD_BY_P1")
    elif deadline - awake() <= 3720:
        checkpoint("STAGE4", status="DROPPED_FOR_TIME", seconds_available=deadline - awake(),
                   requested_cap=3700)
    else:
        frozen_plan()
        baseline = read(OUT / "BASELINE.json")["cases"]
        candidate = read(OUT / "STAGE2.json")["candidate"]
        wall = benchmark(EN391, 3700, "benchmark-candidate-1528", deadline, baseline, candidate)
        first = wall.get("first_seconds")
        checkpoint("STAGE4", status="PASS" if wall["passed"] else "FAILED", benchmark=wall,
                   raw_speedup=baseline[EN391]["first_seconds"] / first if first else None)


if __name__ == "__main__":
    configure()
    actions = dict(stage0=stage0, stage1=stage1, matched_raw=matched_raw, stage2=stage2,
                   retry_pgo=retry_pgo, plan=plan, stage3=stage3, stage4=stage4)
    actions[sys.argv[1] if len(sys.argv) > 1 else "stage0"]()
