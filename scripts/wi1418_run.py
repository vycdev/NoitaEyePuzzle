"""Build and run the indexed W4 decoder on the revealed step 1414 practice set."""
import ast
import ctypes
import hashlib
import itertools
import json
import math
import os
import shutil
import signal
import subprocess
import sys

from lb1394_common import FLOOR, LENGTHS, ROOT, awake, free_disk, load, pin, select_r2, utc, verify_pin, write

WORK = ROOT / "generated/wi1418"
OUT = ROOT / "results/w4index_1418_20261118"
OLD = ROOT / "generated/w4x1414"
RECEIPTS = ROOT / "results/w4exact_1414_20261118"
FAST = ROOT / "results/nodecost2_1393_20261117/BUILD_fast.json"
R2 = ROOT / "results/multicert_1383_20261117/RULE_FREEZE.json"
GUARD = ROOT / "results/guard38_1404_20261118/SELECTION.json"
TABLES = WORK / "tables"
BINARY = WORK / "indexed"
PLANTS = ("en0", "fi0", "en1", "fi1")
CASES = (*PLANTS, "null")
HARD = 14400
CLOSEOUT = 240
FLAGS = ["-O3", "-std=c++17", "-Wno-deprecated-declarations", "-I", ROOT / "scripts"]
PROTOCOL = "FREEZE"


def initialize():
    for name in ("inputs", "outputs", "tmp", "cache", "tables"):
        (WORK / name).mkdir(parents=True, exist_ok=True)
    (WORK / ".gitignore").write_text("*\n")
    OUT.mkdir(parents=True, exist_ok=True)
    for variable in ("TMPDIR", "TMP", "TEMP"):
        os.environ[variable] = str(WORK / "tmp")
    os.environ["XDG_CACHE_HOME"] = str(WORK / "cache")
    os.environ["CLANG_MODULE_CACHE_PATH"] = str(WORK / "cache/clang")
    for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                     "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
        os.environ[variable] = "1"
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    start = OUT / "START.json"
    if not start.exists():
        write(start, dict(start_utc=utc(), start_awake=awake(),
                          initial_free_bytes=shutil.disk_usage(ROOT).free, hard_awake_seconds=HARD,
                          awake_clock="CLOCK_UPTIME_RAW", worker_limit=2,
                          minimum_child_free_bytes=6 * 2**30))


def elapsed():
    return awake() - load(OUT / "START.json")["start_awake"]


def checkpoint(name, **fields):
    data = dict(utc=utc(), awake_seconds=elapsed(), free_bytes=shutil.disk_usage(ROOT).free, **fields)
    write(OUT / f"{name}.json", data)
    return data


def before(name, reserve=0, deadline=HARD):
    data = checkpoint(name)
    if data["awake_seconds"] + reserve >= deadline:
        raise TimeoutError(f"{name} cannot fit within {deadline} awake seconds")


def run_children(jobs, deadline=HARD - CLOSEOUT):
    """Wait for up to two owned native workers and preserve their endpoints."""
    assert 1 <= len(jobs) <= 2
    active = {}
    finished = {}
    try:
        for tag, argv, limit in jobs:
            before(f"LAUNCH_{tag}", limit, deadline)
            free_disk()
            with (WORK / "tmp" / f"{tag}.log").open("w") as log:
                start = awake()
                proc = subprocess.Popen(list(map(str, argv)), cwd=ROOT, stdout=log,
                                        stderr=subprocess.STDOUT, start_new_session=True)
            active[tag] = proc, start, limit
        while active:
            for tag, (proc, start, limit) in list(active.items()):
                code = proc.poll()
                remaining = min(limit - (awake() - start), deadline - elapsed())
                watchdog = code is None and (remaining <= 0 or shutil.disk_usage(ROOT).free < 6 * 2**30)
                if watchdog:
                    os.killpg(proc.pid, signal.SIGKILL)
                if code is None:
                    try:
                        code = proc.wait(timeout=max(.01, min(2, remaining)))
                    except subprocess.TimeoutExpired:
                        continue
                finished[tag] = dict(returncode=code, watchdog=watchdog, seconds=awake() - start)
                del active[tag]
    finally:
        for tag, (proc, start, _) in active.items():
            if proc.poll() is None:
                os.killpg(proc.pid, signal.SIGKILL)
            finished[tag] = dict(returncode=proc.wait(), cleanup=True, seconds=awake() - start)
        for tag, fields in finished.items():
            checkpoint(f"CHILD_{tag}", **fields)
    for tag, fields in finished.items():
        if fields["returncode"] != 0:
            raise RuntimeError(f"{tag} {fields}: {(WORK / 'tmp' / f'{tag}.log').read_text()[-3000:]}")


def definitions(filename, names, namespace):
    """Load frozen pure functions without running their historical controllers."""
    source = ROOT / "scripts" / filename
    syntax = ast.parse(source.read_text())
    nodes = [node for node in syntax.body
             if isinstance(node, ast.FunctionDef) and node.name in names]
    assert {node.name for node in nodes} == set(names)
    if filename == "gd1404_guard.py":
        default = next(node.value for node in syntax.body if isinstance(node, ast.Assign)
                       and any(isinstance(t, ast.Name) and t.id == "CANDIDATES" for t in node.targets))
        namespace["CANDIDATES"] = ast.literal_eval(default)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(source), "exec"), namespace)


definitions("w4x1414_common.py", ("physical", "write_packet"), globals())
definitions("w4x1414_setup.py", ("toy_brute",), globals())
definitions("w4x1414_run.py", ("select_and_grade",), globals())


def local_copy(spec, target):
    source = ROOT / spec["path"]
    assert source.is_relative_to(OLD)
    verify_pin(spec)
    shutil.copyfile(source, target)
    return verify_pin(spec, target)


def build(source, binary, tag):
    run_children([(tag, ["clang++", *FLAGS, source, "-o", binary], 90)])


def path_out(tag):
    return WORK / "outputs" / f"{tag}.json"


def native_job(tag, packet, cap, indexed=True, *, binary=BINARY, flags=()):
    option = ["--w4-index"] if indexed else []
    endpoint = path_out(tag)
    for suffix in ("alltexts.jsonl", "certificates.jsonl"):
        endpoint.with_suffix(".json." + suffix).unlink(missing_ok=True)
    return tag, [binary, packet, endpoint, "--w4", *option, *flags], cap + 30


def runtime(case, pct, cap, limit=0):
    packet = load(WORK / "inputs" / f"{case}_{pct}.json")
    tracker = "-" if case == "null" else WORK / "inputs" / f"{case}.key"
    return write_packet(runtime_path(case, pct, cap, limit), packet, cap, tracker=tracker, limit=limit)


def runtime_path(case, pct, cap, limit=0):
    return WORK / "inputs" / f"{case}_{pct}_{cap}_{limit}.txt"


def prefix(first, second, count=5000):
    paths = [path.with_suffix(".json.expansions.jsonl") for path in (first, second)]
    digest = hashlib.sha256()
    with paths[0].open("rb") as left, paths[1].open("rb") as right:
        for record in range(1, count + 1):
            a, b = left.readline(), right.readline()
            assert a and a == b, f"Branch record {record} differs or is absent in {paths}"
            digest.update(a)
    return dict(records=count, sha256=digest.hexdigest())


def stage0():
    before("STAGE0_START", 300)
    previous = load(RECEIPTS / "STAGE1.json")
    frozen = load(RECEIPTS / "PLANT_FREEZE.json")
    old_pins = load(RECEIPTS / "STAGE0.json")["pins"]
    tables = [
        local_copy(next(spec for spec in old_pins if spec["path"] == f"generated/w4x1414/tables/{name}"),
                   TABLES / name)
        for name in ("lm_en.bin", "lm_fi.bin", "S_en.bin", "S_fi.bin")
    ]
    common_pins = [pin(ROOT / f"scripts/{name}") for name in (
        "nc1393_fast.patch", "fg1386_refill.cpp", "nc1393_fast.h", "mc1383_eval.h",
        "w4x1414_decoder.patch", "w4x1414_moves.h", "w4x1414_common.py", "w4x1414_setup.py",
        "w4x1414_run.py", "lb1394_common.py", "gd1404_guard.py",
    )]
    core = WORK / "fast.cpp"
    source = WORK / "refill.cpp"
    for dest, base, patch in (
        (core, ROOT / "scripts/fg1386_refill.cpp", ROOT / "scripts/nc1393_fast.patch"),
        (source, core, ROOT / "scripts/w4x1414_decoder.patch"),
    ):
        if not dest.exists():
            run_children([(f"patch_{dest.stem}", ["patch", "-s", "-o", dest, base, "-i", patch], 30)])
    verify_pin(load(FAST)["source"], core)
    verify_pin(previous["materialized_source"], source)
    verify_pin(previous["binary"])
    binary = WORK / "baseline"
    build(source, binary, "build_baseline")
    original_catalogue = load(RECEIPTS / "STAGE1_CATALOGUE.json")
    catalogue = WORK / "catalogue29.txt"
    run_children([("catalogue", [binary, "--list-w4", 29, catalogue], 30)])
    checked_catalogue = verify_pin(original_catalogue["dump"], catalogue)
    answers = {}
    for case in CASES:
        old_case = frozen["cases"][case]
        answer = local_copy(old_case["answer"], WORK / "inputs" / f"{case}.truth.json")
        packet = local_copy(old_case["rungs"]["50"]["packet"], WORK / "inputs" / f"{case}_50.json")
        tracker = None
        if case != "null":
            tracker = local_copy(old_case["tracker"], WORK / "inputs" / f"{case}.key")
        truth = load(ROOT / answer["path"])
        puzzle = load(ROOT / packet["path"])
        assert tuple(map(len, puzzle["ciphertext"])) == LENGTHS
        assert sum(x is not None for line in puzzle["crib"] for x in line) == 511
        assert len(physical(truth, puzzle)) == 1027
        answers[case] = dict(packet=packet, answer=answer, tracker=tracker, messages=9, characters=1027)
    optional = local_copy(frozen["cases"]["fi0"]["rungs"]["75"]["packet"], WORK / "inputs/fi0_75.json")
    historical = OLD / "outputs/en0_50_3600.json"
    trace = historical.with_suffix(".json.expansions.jsonl").relative_to(ROOT)
    archived = load(RECEIPTS / "BULK_MANIFEST.json")["files"]
    original_trace = verify_pin(next(spec for spec in archived if spec["path"] == str(trace)))
    # Terminal and duplicate expansions do not always emit a branch record.
    replay = runtime("en0", 50, 300, 5200)
    tag = "baseline_en0_prefix"
    run_children([native_job(tag, replay, 300, False, binary=binary)])
    baseline_result = load(path_out(tag))
    assert baseline_result["status"] == "NODE_LIMIT"
    match = prefix(historical, path_out(tag))
    checkpoint("STAGE0", status="PASS", catalogue=checked_catalogue, rows=original_catalogue["count"],
               en0_prefix=match, archived_trace=original_trace,
               baseline=pin(binary), source=pin(source), fast_source=pin(core),
               first_attempt=dict(expansions=5000, compared_equal=4998, remaining="No branch records emitted"),
               inputs=answers, optional_input=optional, dependencies=common_pins, tables=tables)



def indexed_build():
    source = WORK / "indexed.cpp"
    source.unlink(missing_ok=True)
    run_children([("patch_indexed", ["patch", "-s", "-o", source, WORK / "refill.cpp",
                                     "-i", ROOT / "scripts/wi1418_decoder.patch"], 30)])
    build(source, BINARY, "build_indexed")
    return pin(source)


def archived_toy():
    source = OLD / "inputs/toy.txt"
    lines = source.read_text().splitlines()
    n, a, *_ = map(int, lines[0].split())
    q = list(map(int, lines[1].split()))
    moves = [list(map(int, line.split())) for line in lines[2:2+a]]
    _, edges, obs = map(int, lines[2+a].split())
    start = 4+a+edges+obs   # Skip graph, graph rows, and empty block.
    messages = int(lines[start])
    ciphertext, crib = [], []
    for line in lines[start+1:start+1+messages]:
        size, *cells = map(int, line.split())
        assert len(cells) == 2*size
        ciphertext.append(cells[:size])
        crib.append([None if x == -1 else x for x in cells[size:]])
    language = next(lang for lang in ("en", "fi") if f"/lm_{lang}.bin" in lines[-6])
    assert (n, a) == (7, 4) and q == [-1]*n and any(None in line for line in crib)
    return dict(n=n, a=a, ciphertext=ciphertext, crib=crib, language=language), dict(q=q, T=moves)


def current_texts(endpoint):
    path = endpoint.with_suffix(".json.alltexts.jsonl")
    if path.exists():
        with path.open() as stream:
            for row in stream:
                yield json.loads(row)["witness"]


def finite_controls():
    toy, given = archived_toy()
    toy_path = write_packet(WORK / "inputs/toy.txt", toy, 90, witness=given, beam=0, keepall=True)
    run_children([native_job("toy", toy_path, 90, flags=("--all-keys",))])
    expected, tested = toy_brute(toy, given)
    result = load(path_out("toy"))
    keys = {tuple(key) for key in result["solutions"]}
    assert result["status"] == "ALL" and result["beam_pruned"] == 0
    assert keys == expected.keys()
    assert len(keys) == len(result["solutions"]) == result["certified_completions"]
    texts = set()
    for key in keys:
        n, a = toy["n"], toy["a"]
        moves = [[(v - 1) % n for v in key[i*n:(i+1)*n]] for i in range(a)]
        physical(dict(q=list(key[a*n:]), T=moves, plaintext=expected[key]), toy)
        texts.add(expected[key])
    assert texts == {tuple(map(tuple, w["plaintext"])) for w in current_texts(path_out("toy"))}

    puzzle = load(WORK / "inputs/en0_50.json")
    planted = load(WORK / "inputs/en0.truth.json")
    correct = dict(q=[-1]*29, T=planted["T"])
    wrong, letter, changed = wrong_row(puzzle, planted)
    controls = [("true_rows", correct), ("wrong_row", wrong)]
    paths = {name: write_packet(WORK / "inputs" / f"{name}.txt", puzzle, 180, witness=key, beam=0)
             for name, key in controls}
    run_children([native_job(name, paths[name], 180) for name, _ in controls])
    true_result = load(path_out("true_rows"))
    wrong_result = load(path_out("wrong_row"))
    assert true_result["status"] == "ALL" and true_result["distinct_texts"] == 1
    assert wrong_result["status"] == "UNSAT" and wrong_result["distinct_texts"] == 0
    witness, = current_texts(path_out("true_rows"))
    assert physical(witness, puzzle) == physical(planted, puzzle)
    return dict(toy=dict(checked=tested, keys=len(keys), texts=len(texts)),
                true_rows=dict(correct=1027, messages=9, seconds=true_result["elapsed_seconds"]),
                wrong_row=dict(status="UNSAT", letter=letter, changes=changed,
                               seconds=wrong_result["elapsed_seconds"]))


def consistent_crib(puzzle, moves):
    """Check whether these supplied moves imply a single consistent naming."""
    n, a = puzzle["n"], puzzle["a"]
    readers = [n*x//a for x in range(a)]
    required, placements = {}, {}
    for ct, crib in zip(puzzle["ciphertext"], puzzle["crib"], strict=True):
        current = list(range(n))
        for card, known in zip(ct, crib, strict=True):
            if known is None:
                break
            initial = current[readers[known]]
            if required.setdefault(initial, card) != card or placements.setdefault(card, initial) != initial:
                return False
            current = [current[(r + 1) % n] for r in moves[known]]
    return True


def wrong_row(puzzle, planted):
    n, a = puzzle["n"], puzzle["a"]
    readers = [n*x//a for x in range(a)]
    counts = [sum(line.count(x) for line in puzzle["crib"]) for x in range(a)]
    letter = max(range(1, a), key=counts.__getitem__)
    moves = planted["T"][:]
    assert consistent_crib(puzzle, moves)
    with (WORK / "catalogue29.txt").open() as stream:
        for line in stream:
            row = list(map(int, line.split()))
            if row == planted["T"][letter] or any((row[r]+1) % n == readers[letter] for r in readers):
                continue
            moves[letter] = row
            if not consistent_crib(puzzle, moves):
                changed = sum(x != y for x, y in zip(row, planted["T"][letter], strict=True))
                return dict(q=[-1]*n, T=moves), letter, changed
    raise RuntimeError("No legal wrong row contradicted the known practice text")


def native_metrics(tag):
    endpoint = path_out(tag)
    native = load(endpoint)
    path = load(endpoint.with_suffix(".json.w4.json"))
    seconds = native["elapsed_seconds"]
    return dict(
        status=native["status"], seconds=seconds, root_seconds=native["root_seconds"],
        certificates=native["distinct_texts"], certified_keys=native["certified_completions"],
        first_certificate_seconds=native["first_certificate_seconds"] if native["distinct_texts"] else None,
        nodes=native["nodes"], nodes_per_second=native["nodes"]/seconds,
        constraint_share=path["propagation_seconds"]/seconds,
        index_cache_share=path["index_hits"]/path["index_queries"] if path["index_queries"] else None,
        rss=native["peak_rss_bytes"], beam_pruned=native["beam_pruned"], path=path,
    )


def launch_cases(stage, items, pct=50, *, protocol=None):
    jobs = []
    for case, cap in items:
        tag = f"{stage}_{case}_{pct}_{cap}"
        path = runtime(case, pct, cap) if protocol is None else frozen_runtime(protocol, case, pct, cap)
        jobs.append(native_job(tag, path, cap))
    run_children(jobs)
    return [(case, cap, job[0]) for (case, cap), job in zip(items, jobs, strict=True)]


def stage1():
    before("STAGE1_START", 2400)
    assert load(OUT / "STAGE0.json")["status"] == "PASS"
    indexed_build()
    for case in ("en0", "fi0"):
        cap = 900
        path = runtime(case, 50, cap, 5200)
        names = [f"{case}_{mode}_prefix" for mode in ("scan", "index")]
        run_children([native_job(names[0], path, cap, False), native_job(names[1], path, cap)])
    finish_stage1()


def finish_stage1():
    before("STAGE1_CONTROLS_START", 540)
    source = pin(WORK / "indexed.cpp")
    pairs = {}
    for case in ("en0", "fi0"):
        names = [f"{case}_{mode}_prefix" for mode in ("scan", "index")]
        assert all(load(path_out(tag))["status"] == "NODE_LIMIT" for tag in names)
        pairs[case] = dict(**prefix(*map(path_out, names)),
                           scan=native_metrics(names[0]), index=native_metrics(names[1]))
    controls = finite_controls()
    checkpoint("STAGE1_EXACT", status="PASS", prefixes=pairs, **controls)
    before("PROFILE_START", 335)
    profile = {}
    for case, cap, tag in launch_cases("profile", [("fi0", 300), ("en1", 300)]):
        old = load(RECEIPTS / f"GRADE_{case}_50_3600.json")
        now = native_metrics(tag)
        profile[case] = dict(
            budget=cap,
            step1414=dict(nodes_per_second=old["nodes_per_second"],
                          constraint_share=old["path"]["propagation_seconds"]/old["seconds"],
                          planted_depth=old["path"]["planted_expanded_depth"]),
            indexed=now, speedup=now["nodes_per_second"]/old["nodes_per_second"],
        )
    checkpoint("STAGE1", status="PASS", source=source, binary=pin(BINARY), profile=profile, **controls)



def freeze():
    before("FREEZE_START", 660)
    stage0_receipt = load(OUT / "STAGE0.json")
    stage1_receipt = load(OUT / "STAGE1.json")
    assert stage0_receipt["status"] == stage1_receipt["status"] == "PASS"
    historical = load(RECEIPTS / "STAGE0.json")["pins"]
    rule_pins = [verify_pin(next(p for p in historical if ROOT / p["path"] == path))
                 for path in (R2, GUARD)]
    r2, guard = load(R2), load(GUARD)
    assert (r2["chosen_rule"], r2["R2_agreement"], r2["k"], r2["readability_floor"],
            r2["correct_threshold"]) == ("R2", .98, 20, -2.46, 1007)
    assert guard["status"] == "FROZEN" and guard["rule"] == "worst_message"
    assert guard["thresholds"]["path"] == "results/guard38_1404_20261118/GUARD_THRESHOLDS.json"
    rule_pins.append(verify_pin(guard["thresholds"]))
    options = dict(
        pilot=dict(cases=["fi0", "en1"], cap=600, min_depth_gain=4, min_speedup=3,
                   any_case_and_any_condition=True),
        main=dict(waves=[[["fi0", 3600], ["en1", 3600]], [["en0", 1200], ["fi1", 1200]],
                         [["null", 1800]]],
                  short_control_cap=600, optional=["fi0", 75, 1200],
                  minimum_per_rule=3, minimum_correct=1007, floor=FLOOR,
                  null="Zero certificates at the floor and both rules abstain.",
                  equivalence="Independently replay legal recovered and planted keys on all nine messages.",
                  selection=["R2", "R0_guard"]),
    )
    dependencies = [verify_pin(spec) for spec in stage0_receipt["dependencies"]]
    dependencies += [pin(ROOT / f"scripts/wi1418_{name}") for name in
                     ("index.h", "decoder.patch", "run.py")]
    baseline = {case: stage1_receipt["profile"][case]["step1414"] for case in ("fi0", "en1")}
    budgeted = [(case, 50, options["pilot"]["cap"]) for case in options["pilot"]["cases"]]
    budgeted += [(case, 50, cap) for wave in options["main"]["waves"] for case, cap in wave]
    budgeted += [(case, 50, options["main"]["short_control_cap"]) for case, _ in options["main"]["waves"][1]]
    budgeted.append(tuple(options["main"]["optional"]))
    native_packets = [pin(runtime(*setting)) for setting in dict.fromkeys(budgeted)]
    checkpoint(PROTOCOL, status="FROZEN", owner_gate_eligibility=False, **options,
               comparison=baseline, rules=rule_pins, dependencies=dependencies,
               build_receipts=[pin(OUT / f"{name}.json") for name in ("STAGE0", "STAGE1_EXACT", "STAGE1")],
               binary=verify_pin(stage1_receipt["binary"]), source=verify_pin(stage1_receipt["source"]),
               tables=stage0_receipt["tables"], inputs=stage0_receipt["inputs"],
               optional_input=stage0_receipt["optional_input"], known_characters=511,
               dimensions=[29, 27], support=4, readers="floor(29*x/27)",
               lengths=LENGTHS, beam_width=20000, seed=1377001, workers=2,
               flags=["--w4", "--w4-index"], branch="frequent, binary", native_packets=native_packets,
               tracker="Revealed practice key is used only as an observational tracker. Null has no tracker.",
               rule_margin_r0=r2["margin_R0"])


def committed_freeze():
    path = OUT / f"{PROTOCOL}.json"
    spec = path.relative_to(ROOT)
    for ref in ("HEAD", "origin/main"):
        assert subprocess.check_output(["git", "show", f"{ref}:{spec}"], cwd=ROOT, timeout=20) == path.read_bytes()
    protocol = load(path)
    for spec in [protocol["binary"], protocol["source"], protocol["optional_input"],
                 *protocol["tables"], *protocol["dependencies"], *protocol["rules"],
                 *protocol["build_receipts"]]:
        verify_pin(spec)
    for assets in protocol["inputs"].values():
        for key in ("packet", "answer", "tracker"):
            if assets[key] is not None:
                verify_pin(assets[key])
    return protocol


def frozen_runtime(protocol, case, pct, cap):
    path = runtime_path(case, pct, cap)
    spec = next(item for item in protocol["native_packets"] if ROOT / item["path"] == path)
    verify_pin(spec)
    return path


def stage2():
    before("STAGE2_START", 650)
    protocol = committed_freeze()
    pilot = protocol["pilot"]
    rows = {}
    for case, cap, tag in launch_cases("pilot", [(case, pilot["cap"]) for case in pilot["cases"]],
                                       protocol=protocol):
        now = native_metrics(tag)
        old = protocol["comparison"][case]
        depth_gain = now["path"]["planted_expanded_depth"] - old["planted_depth"]
        rate_ratio = now["nodes_per_second"] / old["nodes_per_second"]
        rows[case] = dict(**now, depth_gain=depth_gain, speedup=rate_ratio,
                          pass_on_certificate=now["certificates"] > 0,
                          pass_on_depth=depth_gain >= pilot["min_depth_gain"],
                          pass_on_speed=rate_ratio >= pilot["min_speedup"])
    go = any(item["pass_on_certificate"] or item["pass_on_depth"] or item["pass_on_speed"]
             for item in rows.values())
    checkpoint("STAGE2", status="GO" if go else "STOP", rows=rows)
    if not go:
        checkpoint("STAGE3", status="SKIPPED_PILOT_RULE", rows=[], success=False,
                   reason="Neither pilot case certified, added four planted levels, or tripled throughput.")
        checkpoint("STAGE4", status="WITHHELD", handoff=False, reason="Stage 3 success required.")


def grade(case, pct, cap, tag):
    endpoint = path_out(tag)
    measurements = native_metrics(tag)
    assert measurements["status"] in {"CAPPED", "ALL", "UNSAT", "BEAM_EXHAUSTED"}
    meta = endpoint.with_suffix(".json.certificates.jsonl")
    hashes = [pin(endpoint), pin(runtime_path(case, pct, cap))]
    for suffix in ("w4.json", "expansions.jsonl", "observation.json", "letters.json",
                   "texts.jsonl", "certificates.jsonl", "alltexts.jsonl"):
        candidate = endpoint.with_suffix(".json." + suffix)
        if candidate.exists():
            hashes.append(pin(candidate))
    checkpoint(f"SEAL_{tag}", files=hashes)

    packet = load(WORK / "inputs" / f"{case}_{pct}.json")
    truth = load(WORK / "inputs" / f"{case}.truth.json")
    planted = physical(truth, packet)
    rows = [json.loads(line) for line in meta.read_text().splitlines()] if meta.exists() else []
    assert len(rows) == measurements["certificates"]
    assert [row["rank"] for row in rows] == list(range(1, len(rows) + 1))
    leaders = sorted(rows, key=lambda row: (-row["S"], row["rank"]))[:20]
    lead_ids = {row["rank"] for row in leaders}
    best = None
    top = []
    for row, witness in zip(rows, current_texts(endpoint), strict=True):
        text = bytes(itertools.chain.from_iterable(witness["plaintext"]))
        assert len(text) == len(planted) == 1027
        assert hashlib.sha256(text).hexdigest() == row["text_sha256"]
        if row["rank"] in lead_ids:
            top.append((row, text, witness))
        correct = sum(x == y for x, y in zip(text, planted, strict=True))
        if best is None or correct > best[0]:
            best = (correct, row["rank"], text, witness)
    if best:
        assert best[2] == physical(best[3], packet)
    top.sort(key=lambda item: (-item[0]["S"], item[0]["rank"]))
    selections = select_and_grade(packet, truth, rows, top)
    hits = sum(row["old4"] >= FLOOR for row in rows)
    return checkpoint(f"GRADE_{tag}", case=case, pct=pct, budget=cap, **measurements,
                      selections=selections, best_correct=best[0] if best else None,
                      best_rank=best[1] if best else None, floor_hits=hits,
                      initially_revealed_development_set=True)


def stage3():
    before("STAGE3_START", 3600 + 600 + 1800 + 150, HARD - CLOSEOUT)
    assert load(OUT / "STAGE2.json")["status"] == "GO"
    protocol = committed_freeze()
    main = protocol["main"]
    waves = main["waves"]
    controls = waves[1][0][1]
    null_cap = waves[2][0][1]
    rows = {}
    for case, cap, tag in launch_cases("main", waves[0], protocol=protocol):
        rows[case] = grade(case, 50, cap, tag)
    checkpoint("STAGE3_FIRST_WAVE", rows=rows)

    if elapsed() + controls + null_cap + 120 >= HARD - CLOSEOUT:
        controls = main["short_control_cap"]
    for case, cap, tag in launch_cases("main", [(case, controls) for case, _ in waves[1]],
                                       protocol=protocol):
        rows[case] = grade(case, 50, cap, tag)
    checkpoint("STAGE3_SECOND_WAVE", rows=rows)

    # Reserve time for the compulsory null before the optional higher-crib run.
    optional = None
    if elapsed() + null_cap + 180 < HARD - CLOSEOUT:
        case, pct, cap = main["optional"]
        extra_tag = f"main_{case}_{pct}_{cap}"
        null_tag = f"main_null_50_{null_cap}"
        run_children([native_job(null_tag, frozen_runtime(protocol, "null", 50, null_cap), null_cap),
                      native_job(extra_tag, frozen_runtime(protocol, case, pct, cap), cap)])
        rows["null"] = grade("null", 50, null_cap, null_tag)
        optional = grade(case, pct, cap, extra_tag)
    else:
        for case, cap, tag in launch_cases("main", waves[2], protocol=protocol):
            rows[case] = grade(case, 50, cap, tag)
    passing = {}
    for rule in main["selection"]:
        passing[rule] = [case for case in PLANTS if rows[case]["selections"][rule] is not None
                         and rows[case]["selections"][rule]["correct"] >= main["minimum_correct"]
                         and rows[case]["selections"][rule]["same_ciphertext"]]
    null = rows["null"]
    null_clean = null["floor_hits"] == 0 and all(null["selections"][rule] is None for rule in main["selection"])
    success = null_clean and any(len(cases) >= main["minimum_per_rule"] for cases in passing.values())
    checkpoint("STAGE3", status="PASS" if success else "MISSED", **dict(rows=rows, optional=optional),
               passing=passing, null_clean=null_clean, success=success)


if __name__ == "__main__":
    initialize()
    globals()[sys.argv[1]]()
