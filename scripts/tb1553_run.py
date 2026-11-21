"""Orchestrate the frozen copy-tie and E+P comparisons on opened practice puzzles."""
from collections import Counter
from dataclasses import replace
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from unittest.mock import patch
import base64
import ctypes
import json
import os
import shutil
import subprocess
import sys
import time

WORK = Path("generated/tb1553")
OUT = Path("results/tieblind360_1553_20261121")
OLD = Path("results/tiecore360_1549_20261121")
TK = Path("results/tiecore_1310_20261111")
CT = Path("results/copytie29_1544_20261121")
LOCAL = Path("generated/tc1549")
LANE1 = Path.home() / "code/NoitaEyePuzzle/generated/ct1544"
PYTHON = Path.home() / "eyeloop/venv/bin/python"
SCRIPT = Path(__file__).resolve().relative_to(Path.cwd())
PLANTS = ("en0", "en1", "fi1", "fi0")
GIB = 1 << 30
START = json.loads((OUT / "START.json").read_text())["awake_clock"]
END = START + 10800
RESERVE = 120
NULL_SEED = 155300360

for folder in ("tmp", "cache", "outputs", "inputs", "certificates", "ties"):
    (WORK / folder).mkdir(parents=True, exist_ok=True)
for variable in ("TMPDIR", "TMP", "TEMP"):
    os.environ[variable] = str((WORK / "tmp").resolve())
for variable in ("XDG_CACHE_HOME", "PYTHONPYCACHEPREFIX", "CLANG_MODULE_CACHE_PATH"):
    os.environ[variable] = str((WORK / "cache").resolve())
for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
                 "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS",
                 "RAYON_NUM_THREADS", "UV_THREADPOOL_SIZE"):
    os.environ[variable] = "1"
sys.dont_write_bytecode = True
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)

from cn1420_run import resident
from lb1394_common import awake, utc
from sc1409_replay_io import native_input, pin, read, text_hash, verify, write


def report(name, **fields):
    now = awake()
    row = dict(utc=utc(), awake_seconds=round(now - START, 3),
               remaining_seconds=round(END - now, 3), free_bytes=shutil.disk_usage(WORK).free,
               **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), row["awake_seconds"], flush=True)
    return row


def child(name, cap, command, *, deadline=END - RESERVE):
    launched = awake()
    free = shutil.disk_usage(WORK).free
    if free < 6 * GIB or launched + cap > deadline:
        raise RuntimeError(f"{name}: cannot launch with {free} free bytes and {deadline-launched:.1f}s remaining")
    command = list(map(str, command(launched)))
    log = WORK / "tmp" / f"{name}.log"
    launched_utc = utc()
    peak = 0
    watchdog = None
    with log.open("w") as stream:
        proc = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT)
        try:
            while True:
                peak = max(peak, resident(proc.pid))
                waited, status, metrics = os.wait4(proc.pid, os.WNOHANG)
                if waited:
                    break
                if peak >= 4 * GIB or awake() >= launched + cap:
                    watchdog = "memory" if peak >= 4 * GIB else "time"
                    proc.kill()
                    _, status, metrics = os.wait4(proc.pid, 0)
                    break
                time.sleep(.20)
            proc.returncode = os.waitstatus_to_exitcode(status)
        finally:
            if proc.returncode is None:
                proc.kill()
                proc.wait()
    peak = max(peak, metrics.ru_maxrss)
    if peak >= 4 * GIB:
        watchdog = "memory"
    row = dict(command=command, launched_utc=launched_utc, budget_seconds=cap,
               awake_seconds=round(awake()-launched, 6), cpu_seconds=metrics.ru_utime + metrics.ru_stime,
               free_bytes_before=free, peak_rss_bytes=peak, watchdog=watchdog,
               returncode=proc.returncode, reaped=True, log=pin(log))
    write(WORK / "outputs" / f"{name}.timing.json", row)
    return row


def checked_child(name, cap, args, **kwargs):
    timing = child(name, cap, lambda _: [PYTHON, "-B", SCRIPT, *args], **kwargs)
    if timing["returncode"] != 0 or timing["watchdog"]:
        raise RuntimeError(f"{name} failed. See {timing['log']['path']}")
    return timing


def git_pin(path, revision):
    path = str(path)
    historical = subprocess.check_output(["git", "show", f"{revision}:{path}"], timeout=15)
    observed = pin(path)
    assert observed["sha256"] == sha256(historical).hexdigest(), path
    return dict(observed, revision=revision)


def practice_file(spec):
    local = Path(spec["local"]["path"])
    source = spec["local"] if local.is_file() else spec["source"]
    if not local.is_file():
        assert Path(source["path"]).is_relative_to(LANE1), source["path"]
    return verify(source)


def solver_pins():
    from sc1409_sat import SEED
    import pysolvers

    frozen = read(OLD / "PINS.json")
    git_pin(OLD / "PINS.json", "95beee761")
    assert SEED == 1409
    dependencies = [verify(spec) for spec in frozen["dependencies"]]
    assert Path(pysolvers.__file__).resolve() in {Path(p["path"]).resolve() for p in dependencies}
    archives = [verify(spec) for spec in frozen["archive"].values()]
    historical = [git_pin(p, "95beee761") for p in
                  ("scripts/tc1549_worker.py", "scripts/tc1549_run.py", OLD / "PLAN.md")]
    source = dict(
        pins=pin(OLD / "PINS.json"), dependencies=dependencies, archives=archives,
        historical=historical, native_seed=SEED, actual_python=pin(PYTHON),
        geometry=verify(frozen["geometry"]), oracle_ties=verify(frozen["ties"]),
        original_plants=verify(frozen["inputs"]), comparison=pin(OLD / "STAGE1.json"),
        plants={f"{tag}-360": {k: practice_file(v) for k, v in frozen["files"][f"{tag}-360"].items()}
                for tag in PLANTS},
        answers={tag: practice_file(frozen["files"][f"{tag}-answer"]) for tag in PLANTS},
        assets=[verify(entry["local"] if Path(entry["local"]["path"]).is_file() else entry["source"])
                for entry in frozen["assets"]],
    )
    for spec in source["assets"]:
        # Asset targets are local to this run, with byte-identical archived tables.
        folder = WORK / "assets"
        folder.mkdir(exist_ok=True)
        dest = folder / Path(spec["path"]).name
        if not dest.exists():
            dest.symlink_to(Path(spec["path"]).absolute())
        verify(dict(spec, path=str(dest)))
    return source


def tie_pins():
    protocol = read(TK / "PROTOCOL.json")
    old = read(TK / "PINS.json")
    return dict(protocol=pin(TK / "PROTOCOL.json"),
                source=[verify(p) for p in protocol["code_pins"] if p["path"] != "scripts/tk1310_verify.py"],
                predecessors=[verify(p) for p in old["frozen1279"]
                              if p["path"] in {"scripts/eg1279_priors.py", "results/eyegeom_1279_20261110/EYE_GEOMETRY.json"}])


def tie_runtime(*, eye=False):
    """Import byte-identical 1310 sources with their write paths under this run."""
    sandbox = WORK / "replay"
    files = ("scripts/eg1279_priors.py", "results/eyegeom_1279_20261110/EYE_GEOMETRY.json")
    if eye:
        files += ("data/derived/messages.json",)
    for name in files:
        dest = sandbox / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists():
            dest.symlink_to(Path(name).absolute())
    source = Path("scripts/tk1310_common.py")
    target = sandbox / source
    shutil.copyfile(source, target)
    sys.path.insert(0, str(target.parent.resolve()))
    import tk1310_calibrate as frozen
    return frozen


def eye_replay(output):
    frozen = tie_runtime(eye=True)
    old_pins = read(TK / "PINS.json")["contracts"]
    verify(next(p for p in old_pins if p["path"] == "data/derived/messages.json"))
    proof_path = "results/editcells_1267_20261110/PROOF_S3.json"
    verify(next(p for p in old_pins if p["path"] == proof_path))
    handoff = verify(read(OLD / "PINS.json")["archive"][str(TK / "TIE_CORE.json")])
    ct = frozen.eye()
    branch = frozen.geometry()["S3"]
    found = frozen.discover(ct)
    assert len(found) == 18
    assert sorted(map(window_tuple, found)) == sorted(map(window_tuple, branch["windows"]))
    proof = read(proof_path)
    supports = [[k for k in range(proof["atoms"]) if bits >> k & 1]
                for s in proof["support_bitsets"] for bits in [int.from_bytes(base64.b64decode(s), "little")]]
    windows = branch["windows"]
    base = branch["fixed_background"]
    inst = frozen.Instance(ct, windows, base)
    fitted = inst.solve(cap=900, enumerate_cap=1000, known_upper=2, initial=supports, verify_each=False)
    opts = fitted["optimal_sets"]
    canon = frozen.sha(sorted(sorted(map(list, e)) for e in opts))
    assert fitted["minimum"] == 2 and fitted["enumeration"] == "COMPLETE" and len(opts) == 940
    assert canon == read(TK / "STAGE0.json")["s3_optima_canonical_sha256"]
    groups = intersection(frozen, windows, base, opts)
    payload = read(TK / "TIE_CORE.json")
    payload.update(classes=groups, **frozen.summary(groups), tie_set=frozen.edges_of(groups),
                   free_class_cost_vs1279=len(groups)-651, eye_core_check=frozen.check_core(ct, groups))
    rebuilt = WORK / "outputs" / "REPLAY_TIE_CORE.json"
    frozen.write(rebuilt, payload)
    observed = pin(rebuilt)
    assert observed["sha256"] == handoff["sha256"]
    write(output, dict(windows=18, minimum=2, repairs=940, enumeration="COMPLETE",
                       repair_sha256=canon, regenerated=observed, archive=handoff,
                       classes=len(groups), pairs=len(frozen.allpairs(groups)), seconds=fitted["seconds"],
                       archive_metadata_retained="Calibration metadata copied from archived TIE_CORE; all Eye-derived core fields recomputed."))


def window_tuple(w):
    return w["i"], w["s"], w["j"], w["t"], w["n"]


def intersection(frozen, windows, base, opts):
    core = None
    for edits in opts:
        labels = frozen.labels(frozen.build(windows, base, edits))
        core = labels if core is None else frozen.meet(core, labels)
    return frozen.from_labels(core)


def practice_case(path):
    from tc1549_worker import load_case
    case = load_case(path)
    case.lm, case.source_model = (str(WORK / "assets" / Path(p).name)
                                  for p in (case.lm, case.source_model))
    return case


def stage0():
    limit = START + 1800
    assert awake() < limit
    report("STAGE0_START", status="RUNNING")
    pins = dict(solver=solver_pins(), pipeline=tie_pins())
    write(OUT / "PINS.json", pins)
    native = WORK / "replay" / "generated" / "tk1310"
    native.mkdir(parents=True, exist_ok=True)
    timings = {}
    for tag in ("detect", "oracle"):
        command = ["clang++", "-O3", "-std=c++17", "-dynamiclib", f"scripts/tk1310_{tag}.cpp",
                   "-o", native / f"{tag}.dylib"]
        timing = child(f"build-{tag}", 60, lambda _: command, deadline=limit)
        assert timing["returncode"] == 0 and not timing["watchdog"], timing
        timings[f"build_{tag}"] = timing
    output = WORK / "outputs" / "eye-replay.json"
    timings["eye_replay"] = checked_child("eye-replay", 925, ("eye-replay", output), deadline=limit)
    from ds1484_packets import replay
    from lf1458_family import make_context
    plant = practice_case(pins["solver"]["plants"]["en0-360"]["packet"]["path"])
    key = read(pins["solver"]["answers"]["en0"]["path"])
    assert (plant.n, plant.a, plant.readers) == (29, 27, [29 * x // 27 for x in range(27)])
    assert len(replay(plant.packet(), key)) == 1027
    assert make_context(plant.readers)["encrypt"](key["plaintext"], key, plant.n) == plant.ciphertext
    report("STAGE0", status="PASS", eye_replay=read(output), timings=timings,
           known_key_roundtrip=dict(plant="en0", exact_messages=9, characters=1027,
                                    independent_push_encryption=True),
           binaries=[pin(native / f"{tag}.dylib") for tag in ("detect", "oracle")], pins=pin(OUT / "PINS.json"))


def blind_child(cipher_path, output):
    frozen = tie_runtime()
    ct = read(cipher_path)
    assert list(map(len, ct)) == frozen.L
    original_solve = frozen.Instance.solve
    captured = {}

    def save_repairs(instance, *args, **kwargs):
        result = original_solve(instance, *args, **kwargs)
        captured["optima"] = result["optimal_sets"]
        return result

    # Capture an evaluator diagnostic without changing the frozen repair search.
    with patch.object(frozen.Instance, "solve", save_repairs):
        status, partitions, windows = frozen.blind(ct, 1553000)
    if partitions:
        core = partitions["b_intersection"]
        opts = captured["optima"]
        assert frozen.sha(opts) == status["alternatives_sha256"]
        assert core == intersection(frozen, windows, frozen.geometry()["S3"]["fixed_background"], opts)
        write(output, dict(status=status, windows=windows, groups=core, repairs=opts))
    else:
        write(output, dict(status=status, windows=windows, groups=None))


def coordinate_pairs(groups):
    return {pair for group in groups for pair in combinations(map(tuple, group), 2)}


def groups_for_solver(groups):
    return [group for group in groups if len(group) > 1]


def label_input(pins, label):
    if label.endswith("-shuffle"):
        generic = label.removesuffix("-shuffle")
        return WORK / "inputs" / f"{label}.txt", Path(pins["plants"][generic]["root"]["path"])
    return tuple(Path(pins["plants"][label][kind]["path"]) for kind in ("packet", "root"))


def tie_path(label):
    return WORK / "ties" / f"{label}.json"


def overlap_at_same_shift(w, v):
    if (w["i"], w["j"], w["t"] - w["s"]) != (v["i"], v["j"], v["t"] - v["s"]):
        return 0
    return max(0, min(w["s"] + w["n"], v["s"] + v["n"]) - max(w["s"], v["s"]))


def blind_one(pins, geometry, label, is_null=False):
    inputs, _ = label_input(pins, label)
    case = practice_case(inputs)
    ct = case.ciphertext
    assert (case.n, case.a, case.readers, list(map(len, ct))) == (
        29, 27, [29*x//27 for x in range(27)], geometry["lengths"])
    assert sum(x is not None for row in case.crib for x in row) == 360
    cipher_only = WORK / "inputs" / f"{label}.cipher.json"
    output = WORK / "outputs" / f"{label}.blind.json"
    prior_timing = WORK / "outputs" / f"{label}-blind.timing.json"
    if output.is_file() and prior_timing.is_file():
        timing = read(prior_timing)
        assert timing["reaped"] and not timing["watchdog"] and timing["returncode"] == 0
        assert read(cipher_only) == ct
    else:
        write(cipher_only, ct)
        timing = checked_child(f"{label}-blind", 180, ("blind", cipher_only, output))
    row = read(output)
    status, windows, groups = (row[k] for k in ("status", "windows", "groups"))
    planted = geometry["S3"]["windows"]
    exact = {(window_tuple(w)) for w in windows} & {(window_tuple(v)) for v in planted}
    match = [dict(detected_id=w["id"], nominal_index=i, overlap=overlap_at_same_shift(w, v))
             for w in windows for i, v in enumerate(planted) if overlap_at_same_shift(w, v) >= 24]
    result = dict(pipeline=status, timing=timing, ciphertext_sha256=text_hash(ct), windows=windows,
                  planted_windows=0 if is_null else 18, exact_coordinate_matches=len(exact),
                  aligned_planted_windows=len({m["nominal_index"] for m in match}),
                  aligned_detected_windows=len({m["detected_id"] for m in match}),
                  window_matches=match, blind_raw=pin(output))
    if groups is not None:
        path = tie_path(label)
        write(path, dict(body_order=geometry["body_order"], lengths=geometry["lengths"],
                         ciphertext_sha256=text_hash(ct), enumeration=status["enumeration"],
                         scope="All minimum repairs" if not status["enumeration_capped"]
                         else "Listed minimum repairs only",
                         nonsingleton_classes=groups_for_solver(groups)))
        result["tie_file"] = pin(path)
        result["pairs"] = len(coordinate_pairs(groups))
        result["classes"] = len(groups)
        result["nontrivial_classes"] = len(groups_for_solver(groups))
    return result


def keyed_checks(label, output):
    import kn25_1493_eager as eager
    from kn25_1493_checks import assumptions, extract
    from ct1544_worker import ARM, matches, tied_builder
    from ds1484_packets import replay
    from pysat.solvers import Cadical300
    from sc1409_replay_sat import FALSE
    from sc1409_sat import SEED
    from tk1310_common import partition  # Provided by tie_runtime below.
    pins = read(OUT / "PINS.json")["solver"]
    packet, root_path = label_input(pins, label)
    case, root = practice_case(packet), read(root_path)
    key = read(pins["answers"][label.removesuffix("-360")]["path"])
    assert len(replay(case.packet(), key)) == 1027
    blind = read(tie_path(label))["nonsingleton_classes"]
    oracle = read(pins["oracle_ties"]["path"])["nonsingleton_classes"]
    assert matches(key["plaintext"], oracle)
    edges = [[g[0], c] for g in blind + oracle for c in g[1:]]
    union = groups_for_solver(partition(list(map(len, case.crib)), edges))
    results = {}
    for arm, groups in (("blind", blind), ("blind_plus_oracle", union)):
        with Cadical300() as solver:
            solver.configure({"seed": SEED})
            model = tied_builder(eager.build, groups)(solver, case, root, ARM)
            given = assumptions(model, key)
            assert FALSE not in given
            sat = solver.solve(assumptions=given)
            assert sat == matches(key["plaintext"], groups)
            if sat:
                recovered, _ = extract(model, solver, "eager")
                assert recovered == key
            results[arm] = dict(status="SAT" if sat else "UNSAT", assumptions=len(given),
                                cnf=model.formula.counts(),
                                tie_clauses=model.formula.family_counts().get("copy_ties", {}).get("clauses", 0))
            del model
    write(output, results)


def build_null(pins, tag, geometry):
    from cr1413_prepare import matched_null

    label = f"{tag}-360"
    packet, root = label_input(pins, label)
    case = practice_case(packet)
    base = {tuple(cell) for pair in geometry["S3"]["fixed_background"] for cell in pair}
    known = [[-1 if x is None else x for x in row] for row in case.crib]
    seed = NULL_SEED + PLANTS.index(tag)
    shuffled, rows = matched_null(case.ciphertext, known, base, seed)
    # Preserve nominal letters and the 1310 detector's fixed background only.
    # The original 1544 control also protects all copy windows.
    for b, (before, after, crib) in enumerate(zip(case.ciphertext, shuffled, case.crib, strict=True)):
        assert Counter(before) == Counter(after)
        assert all(before[t] == after[t] for t, x in enumerate(crib) if x is not None or (b, t) in base)
        assert sum(x != y for x, y in zip(before, after, strict=True)) == rows[b]["changed"]
    dest = WORK / "inputs" / f"{label}-shuffle.txt"
    native_input(replace(case, ciphertext=shuffled), dest, 1200)
    assert practice_case(dest).ciphertext == shuffled
    return dict(seed=seed, rows=rows, packet=pin(dest), root=pin(root))


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS" and awake() < END - RESERVE
    if (OUT / "STAGE1_START.json").is_file():
        report("STAGE1_RESUME", status="RUNNING")
    else:
        report("STAGE1_START", status="RUNNING")
    frozen_pins = read(OUT / "PINS.json")["solver"]
    geom = read(frozen_pins["geometry"]["path"])
    pilot = blind_one(frozen_pins, geom, "en0-360")
    p = pilot["pipeline"]
    passed = bool(p["status"] == "EXACT_MINIMUM" and p["alternatives"] > 0 and pilot["aligned_planted_windows"] > 0)
    if not (OUT / "PILOT.json").is_file():
        report("PILOT", status="PASS" if passed else "STOP", **pilot)
    if not passed:
        report("STAGE1", status="PILOT_STOP", reason="No completed minimum with at least one aligned planted window.")
        return
    frozen = tie_runtime()
    base = coordinate_pairs(frozen.partition(geom["lengths"], geom["S3"]["fixed_background"]))
    oracle = read(frozen_pins["oracle_ties"]["path"])["nonsingleton_classes"]
    oracle_pairs = coordinate_pairs(oracle)
    assert len(oracle_pairs) == 641 and len(base) == 257
    rows, nulls = {}, {}
    for tag in PLANTS:
        receipt = OUT / f"TIES_{tag.upper()}.json"
        if receipt.is_file():
            prior = read(receipt)
            rows[tag], nulls[tag] = prior["plant"], prior["shuffle"]
            continue
        label = f"{tag}-360"
        row = pilot.copy() if tag == "en0" else blind_one(frozen_pins, geom, label)
        if "tie_file" in row:
            groups = read(row["tie_file"]["path"])["nonsingleton_classes"]
            pairs = coordinate_pairs(groups)
            assert base <= pairs
            truth = read(frozen_pins["answers"][tag]["path"])["plaintext"]
            wrong = [(a, b) for a, b in sorted(pairs) if truth[a[0]][a[1]] != truth[b[0]][b[1]]]
            write(WORK / "outputs" / f"{label}.wrong.json", wrong)
            check = WORK / "outputs" / f"{label}.keyed.json"
            timing = checked_child(f"{label}-keyed", 330, ("keyed", label, check))
            row.update(wrong_pairs=len(wrong), oracle_pair_overlap=len(pairs & oracle_pairs),
                       false_base_pairs=sum(p in base for p in wrong), key_checks=read(check), keyed_timing=timing)
        shuffle = build_null(frozen_pins, tag, geom)
        control = blind_one(frozen_pins, geom, f"{label}-shuffle", is_null=True)
        if "tie_file" in control:
            pairs = coordinate_pairs(read(control["tie_file"]["path"])["nonsingleton_classes"])
            assert base <= pairs
            control.update(background_pairs=len(base), invented_pairs=len(pairs - base))
        control["shuffle"] = shuffle
        rows[tag], nulls[tag] = row, control
        report(f"TIES_{tag.upper()}", status=row["pipeline"]["status"], plant=row, shuffle=control)
    report("STAGE1", status="COMPLETE", plants=rows, shuffles=nulls, fixed_background_pairs=len(base),
           null_scope="Nominal 360 cribs and fixed background preserved; no full copy windows protected.")


def solve_child(packet, root, output, stop, launched, ties):
    import ct1544_worker as frozen
    with patch.object(frozen, "load_case", practice_case):
        frozen.solve(packet, root, output, float(stop), float(launched), ties)


def stage2_search(pins, label, row, cap=1200):
    import ag1539_grade as grade
    from ct1544_worker import matches
    from ds1484_packets import replay

    grade.WORK = WORK
    grade.OUT = OUT
    grade.SHUFFLE = "en0-360-shuffle"
    inputs, root = label_input(pins, label)
    null = label == grade.SHUFFLE
    verify(row["tie_file"])
    if null:
        verify(row["shuffle"]["packet"])
        verify(row["shuffle"]["root"])
    else:
        verify(pins["plants"][label]["packet"])
        verify(pins["plants"][label]["root"])
    raw_path = WORK / "outputs" / f"{label}.json"
    timing = child(label, cap, lambda t: [PYTHON, "-B", SCRIPT, "solve", inputs, root, raw_path,
                                         t+cap-.8, t, tie_path(label)])
    answer_spec = None if null else pins["answers"][label.removesuffix("-360")]
    inputs_mapping = lambda _: inputs
    with (patch.object(grade, "load_case", practice_case),
          patch.object(grade, "packet", inputs_mapping),
          patch.object(grade, "answer", lambda _: Path(answer_spec["path"]))):
        selected = grade.select(label, label, grade.EAGER, timing)
        stats, pool, chosen = selected
        groups = read(tie_path(label))["nonsingleton_classes"]
        assert all(matches(entry["witness"]["plaintext"], groups) for entry in pool)
        if raw_path.exists():
            raw = read(raw_path)
            stats.update(initial_cnf=raw["initial_cnf"], root_fixed=raw["root_fixed"],
                         tie_clauses=raw["initial_families"].get("copy_ties", {}).get("clauses", 0))
        grade.seal(label.upper(), {label: selected})
        if answer_spec:
            verify(answer_spec)
        result = grade.grade(selected)
        result["residual_positions"] = None
        if chosen and not null:
            case = practice_case(inputs)
            witness = replay(case.packet(), chosen["witness"])
            truth = replay(case.packet(), read(answer_spec["path"]))
            residual = [i for i, (a, b) in enumerate(zip(truth, witness, strict=True)) if a != b]
            assert result["C1_correct"] == 1027-len(residual)
            assert witness == chosen["flat"]
            result.update(residual_positions=residual, certified_equivalent=True, exact_messages=9)
        if null:
            result["shuffle_silent"] = bool(result["solver_snapshot"] and result["shuffle_silent"])
    report(label.upper(), **result)
    return result


def stage2():
    s1 = read(OUT / "STAGE1.json")
    assert s1["status"] == "COMPLETE" and awake() < END - RESERVE
    plan = git_pin(OUT / "PLAN.md", "origin/main")
    freeze = git_pin(OUT / "STAGE1.json", "origin/main")
    pins = read(OUT / "PINS.json")["solver"]
    for item in pins["dependencies"] + pins["archives"]:
        verify(item)
    for item in pins["assets"]:
        verify(dict(item, path=str(WORK / "assets" / Path(item["path"]).name)))
    comparison = git_pin(OLD / "STAGE1.json", "1dc36f52e5ad3854a710c8e52b807c76f15992ba")
    archived = read(comparison["path"])
    assert (archived["reads"], archived["wrong_picks"]) == (3, 0)
    report("STAGE2_START", status="RUNNING", plan=plan, frozen_inputs=freeze,
           driver=git_pin(SCRIPT, "origin/main"), archived_comparison=comparison)
    runs, skipped = {}, {}
    for label, row in [*((f"{tag}-360", s1["plants"][tag]) for tag in PLANTS),
                       ("en0-360-shuffle", s1["shuffles"]["en0"])]:
        if "tie_file" not in row:
            skipped[label] = "Minimum unresolved within frozen repair cap"
        elif awake() + 1200 >= END - RESERVE:
            skipped[label] = "Insufficient awake time for the full cap"
        elif shutil.disk_usage(WORK).free < 6 * GIB:
            skipped[label] = "Free disk below the 6 GiB launch floor"
        else:
            runs[label] = stage2_search(pins, label, row)
    reads = sum(row["hit"] for row in runs.values())
    wrong = sum(row["wrong_pick"] for row in runs.values())
    silent = runs.get("en0-360-shuffle", {}).get("shuffle_silent")
    all_graded = all(runs.get(f"{tag}-360", {}).get("evaluable") for tag in PLANTS)
    verdict = ("BLIND-POISONS" if wrong else "INCOMPLETE" if not all_graded else
               "BLIND-HOLDS" if reads >= 3 else "BLIND-HURTS")
    report("STAGE2", status="COMPLETE" if all_graded and silent is True else "CONTROL_UNCONFIRMED",
           verdict=verdict, reads=reads, wrong_picks=wrong, silent_shuffle=silent,
           oracle_reads=3, oracle_wrong=0, skipped=skipped, runs=runs)


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    if action == "keyed":
        tie_runtime()
    {"stage0": stage0, "eye-replay": eye_replay, "stage1": stage1,
     "blind": blind_child, "keyed": keyed_checks, "stage2": stage2, "solve": solve_child}[action](
         *(map(Path, args) if action in {"eye-replay", "blind"} else args))
