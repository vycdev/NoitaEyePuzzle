"""Check, freeze and benchmark the two 770-letter puzzle prefix fallbacks."""

from contextlib import contextmanager
from hashlib import file_digest
import json
from math import ceil
import os
from pathlib import Path
from random import Random
from resource import RUSAGE_CHILDREN, getrusage
from shutil import copyfile, disk_usage
import subprocess
import sys
from time import process_time

from br1619_prefix import boundary_glyphs, independent_positions
from ck1571_transport import CheckedCadical
from cl1466_engine import load_case
from cu1651_worker import eager_pool
from fm1577_common import GIB, LENGTHS, ROOT, awake, decrypt, draw_row, encrypt, read, replay, utc, write
from fm1577_encoding import assumptions, build
from ore1638_checks import legal_witness
from ore1638_search import native_records, witness
from s770_1650_panel import grade, prefix_freeze, shuffle_body
from s770_1650_run import pack
from sc1409_sat import SEED
from sr1652_develop import select_panel
from sr1652_panel import constraints, crop, exact_in_pool, reading_hash, summary

OUT = ROOT / "results/fallback770_1660_20261123"
WORK = ROOT / "generated/fallback770_1660"
TMP = WORK / "tmp"
OLD = ROOT / "results/singleton770_1652_20261123"
RETAINED = ROOT / "generated/singleton770_1652"
START = read(OUT / "START.json")
STOP = START["start_awake"] + START["hard_awake_seconds"]
BENCH = OUT / "BENCH_PROTOCOL.json"
EN, FI, SHUFFLE = "trial-en0", "trial-fi0", "trial-en0-shuffle"
CUBES = [ROOT / f"results/{name}_20261123/FREEZE.json" for name in ("cube31_1651", "cubefinish31_1654")]
ENV = os.environ | {name: "1" for name in (
    "PYTHONDONTWRITEBYTECODE", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS", "MallocSpaceEfficient")}
ENV.update({name: str(TMP) for name in ("TMPDIR", "TMP", "TEMP")})
ENV.update(XDG_CACHE_HOME=str(WORK / "cache"), PYTHONPYCACHEPREFIX=str(WORK / "cache/pyc"))
os.environ.update(ENV)


def pin(path):
    with path.open("rb") as stream:
        return dict(path=str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
                    bytes=path.stat().st_size, sha256=file_digest(stream, "sha256").hexdigest())


def checked(spec):
    path = ROOT / spec["path"]
    assert pin(path) == spec, spec["path"]
    return path


def commit_bytes(path):
    return subprocess.check_output(["git", "show", f"HEAD:{path.relative_to(ROOT)}"], cwd=ROOT)


def append(name, row):
    with (OUT / f"{name}.jsonl").open("a") as stream:
        stream.write(json.dumps(row) + "\n")


def elapsed():
    return awake() - START["start_awake"]


def checkpoint(name, status, **details):
    row = dict(stage=name, status=status, utc=utc(), awake_seconds=elapsed(),
               awake_remaining=STOP-awake(), **details)
    append("STAGES", row)
    print(name, status, round(row["awake_seconds"], 3), flush=True)


@contextmanager
def stage(name):
    checkpoint(name, "START")
    began = process_time()
    try:
        if awake() >= STOP-180:
            raise TimeoutError("Measured awake closeout reserve reached")
        yield
    except BaseException as error:
        checkpoint(name, "ERROR", error=str(error), controller_cpu_seconds=process_time()-began)
        raise
    else:
        checkpoint(name, "DONE", controller_cpu_seconds=process_time()-began)


def dispatch_used():
    receipt = OUT / "CHILDREN.jsonl"
    return sum(json.loads(line)["awake_seconds"] for line in receipt.read_text().splitlines()) if receipt.exists() else 0


def cpu_children():
    usage = getrusage(RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def worker(label, mode, cap, request, *other, minimum=None):
    free = disk_usage(WORK).free
    if free < 6 * GIB:
        raise OSError(f"Only {free} free bytes before {label}")
    output = TMP / f"{label}.json"
    log = TMP / f"{label}.log"
    assert not output.exists() and not log.exists(), label
    now, cpu = awake(), cpu_children()
    budget = min(cap, STOP-180-now, START["timed_dispatch_seconds"]-dispatch_used())
    if budget < (minimum if minimum is not None else cap):
        raise TimeoutError(f"{label} requires {minimum or cap:g} available dispatch seconds, saw {budget:.3f}")
    stop = now + budget
    command = [sys.executable, "-B", ROOT / "scripts/fb1660_worker.py", mode,
               request, output, stop, budget, *other]
    row = dict(label=label, mode=mode, requested_cap_seconds=cap, effective_cap_seconds=budget,
               started_utc=utc(), free_disk_bytes=free)
    print(label, "launch", round(budget, 3), flush=True)
    with log.open("xb") as stream:
        try:
            run = subprocess.run(list(map(str, command)), env=ENV, cwd=ROOT, stdout=stream,
                                 stderr=subprocess.STDOUT, timeout=max(.01, stop-awake()))
        except subprocess.TimeoutExpired:
            status, code = "TIME_CAP", None
        else:
            code = run.returncode
            status = "EXIT" if code == 0 else "ERROR"
    row.update(status=status, exit=code, reaped=True, awake_seconds=awake()-now,
               cpu_seconds=cpu_children()-cpu)
    append("CHILDREN", row)
    print(label, status, round(row["awake_seconds"], 3), flush=True)
    if status == "ERROR":
        raise RuntimeError(f"{label} failed. See {log}")
    return output, row


def full_certificate(packet, key):
    text = decrypt(packet["ciphertext"], key["q"], key["T"], packet["sites"])
    if text is None:
        return None
    certificate = key | dict(plaintext=text)
    assert legal_witness(packet, certificate) == replay(packet, certificate, "W4") == 9
    return certificate


def find_case(label, field="packet"):
    item = read(OLD / "TRIAL_INPUTS.json")[label]
    return read(checked(item[field]))


def replay_fi0(frozen):
    seal = read(OLD / "DECISION_SEAL.json")
    archived = read(checked(seal["decisions"]))["outcomes"][FI]
    pools = {}
    for role, old in archived["pools"].items():
        paths = [checked(spec) for spec in old["streams"]]
        raw = read(paths[0].with_suffix(".json"))
        assert raw["streams"] == old["streams"] and raw["status"] == old["status"]
        pools[role] = raw | dict(request=old["request"])
        checked(old["request"])
        for field in ("stock", "stock_top_sha256", "absolute", "coverage"):
            assert summary(pools[role])[field] == old[field], (role, field)
    roles = ["null0", "null1"]
    choices = select_panel(pools, roles, frozen["absolute"]["min_mean_log2_bits"])
    records = {}
    for role, (candidate, reason, branch, refs) in choices.items():
        old = archived["pools"][role]["decision"]
        digest = reading_hash(candidate) if candidate else None
        assert (digest, reason, branch, refs) == (old["reading_sha256"], old["reason"],
                                                   old["branch"], old["references"])
        if candidate is not None:
            assert candidate == read(checked(old["selected"]))
        records[role] = dict(candidates=pools[role]["sweep"]["distinct_texts"], selected_sha256=digest,
                             reason=reason, branch=branch)
    packet, truth = find_case(FI), find_case(FI, "answer")
    key = read(checked(archived["prefix"]["key"]))
    assert independent_positions(crop(packet), key) == archived["prefix"]["independent_replay"]
    assert exact_in_pool(pools["query"], truth["plaintext"])
    evaluation = grade(packet, truth, choices["query"][0])
    assert evaluation == read(OLD / "TRIAL_GRADES.json")["results"][FI]["selection"]
    return dict(decisions=records, grade=evaluation, re_solver_calls=0)


def toy_round_trip(frozen):
    rng = Random(1652007)
    n, a, readers = (frozen["law"][field] for field in ("cards", "alphabet", "readers"))
    text = [[rng.randrange(a) for _ in range(size)] for size in LENGTHS]
    key = dict(q=rng.sample(range(n), n), T=[draw_row(rng, n, "W4") for _ in readers], plaintext=text)
    packet = pack(text) | dict(ciphertext=encrypt(text, key["q"], key["T"], readers))
    cropped = crop(packet)
    assert full_certificate(packet, key) == key
    proof = independent_positions(cropped, key | dict(plaintext=cropped["crib"]))
    assert proof == dict(messages=9, letters=770, readable_boundaries=0)
    path = TMP / "toy-crop.json"
    write(path, cropped)
    case = load_case(path)
    formulas = {}
    for arm in ("A", "B"):
        with CheckedCadical() as solver:
            solver.configure({"seed": SEED})
            pool = build(solver, case, "W4") if arm == "A" else eager_pool(solver, cropped)
            lits = assumptions(pool, key["q"], key["T"])
            solver.conf_budget(2048)
            assert solver.solve_limited(assumptions=lits) is True, arm
            formulas[arm] = pool.formula.counts()
    return dict(seed=1652007, crop=proof, complete_messages=9, complete_letters=sum(LENGTHS),
                solver_assumptions=formulas)


def preflight():
    with stage("Stage 0 archived pins, FI0 decision and toy"):
        assert START["free_disk_start_bytes"] >= 6 * GIB and disk_usage(WORK).free >= 6 * GIB
        path = OLD / "FREEZE.json"
        assert path.read_bytes() == commit_bytes(path) == (RETAINED / "FREEZE.json").read_bytes()
        frozen = read(path)
        items = [*frozen["files"], *frozen["models"], *frozen["native"]]
        for spec in items:
            checked(spec)
        input_seal = read(OLD / "INPUT_SEAL.json")
        assert checked(input_seal["freeze"]) == path
        for field in ("inputs", "sources"):
            checked(input_seal[field])
        source_pins = read(checked(input_seal["sources"]))["sources"]
        for label, spec in source_pins.items():
            retained = pin(checked(spec["raw"]))
            original = frozen["trial"]["public_source_hashes"][label]["raw"]
            assert (retained["bytes"], retained["sha256"]) == (original["bytes"], original["sha256"])
        assert prefix_freeze() == frozen["prefix"]
        for spec in frozen["native"]:
            source = checked(spec)
            destination = TMP / source.name
            copyfile(source, destination)
            assert (pin(destination)["bytes"], pin(destination)["sha256"]) == (spec["bytes"], spec["sha256"])
        cube_pins = {}
        for freeze in CUBES:
            assert freeze.read_bytes() == commit_bytes(freeze)
            previous = read(freeze)
            cube_files = [spec for group in ("files", "inherited_dependencies") for spec in previous.get(group, [])
                          if spec["path"].startswith("scripts/")]
            for spec in cube_files:
                checked(spec)
            cube_pins[freeze.parent.name] = len(cube_files)
        packets = {label: find_case(label) for label in (EN, FI, SHUFFLE)}
        crops = {label: crop(packet) for label, packet in packets.items()}
        assert crops[EN] == crops[SHUFFLE] and packets[EN]["ciphertext"] != packets[SHUFFLE]["ciphertext"]
        for label, packet in crops.items():
            path = TMP / f"{label}-crop.json"
            write(path, packet)
            prior = read(OLD / f"PREFIX_{label}.json")["cropped"]
            assert all(pin(path)[field] == prior[field] for field in ("bytes", "sha256")), label
        historical = replay_fi0(frozen)
        toy = toy_round_trip(frozen)
        write(OUT / "CHECKS.json", dict(status="PASS", freeze=pin(OLD / "FREEZE.json"),
              direct_pins=len(items), public_source_pins=len(source_pins),
              prefix=frozen["prefix"], cube_script_pins=cube_pins,
              historical_fi0=historical, toy=toy, shuffle_crop_identical=True))


def freeze_benchmark():
    with stage("Stage 1 benchmark freeze"):
        assert read(OUT / "CHECKS.json")["status"] == "PASS" and not BENCH.exists()
        assert elapsed() < 2400, "Cube adapter preparation exceeded the 40-minute allowance"
        stock = read(OLD / "FREEZE.json")
        manifest = read(OLD / "TRIAL_INPUTS.json")
        paths = [OLD / "FREEZE.json", OUT / "CHECKS.json", *CUBES,
                 *(ROOT / f"scripts/fb1660_{name}.py" for name in ("bench", "worker"))]
        write(BENCH, dict(utc=utc(), files=list(map(pin, paths)), hard_awake_seconds=10800,
            timed_dispatch_seconds=7200, workers=1, disk_floor_bytes=6*GIB, law=stock["law"],
            arms={
                "A": dict(cap=2400, solver="unchanged 1652/1619 stock prefix, no boundary glyphs", seed=SEED),
                "B": dict(cap=2400, solver="1651 eager support split with unchanged 1654 recursive rule",
                          seed=SEED, depth=10, top_letters=4, per_letter=3, stationary_first=True,
                          conflicts=[8, 32, 128, 512, 2048], stall_awake_seconds=60,
                          positive_control=dict(packet=FI, cap=600)),
                "C": dict(cap=1200, solver="1619 first-hidden-glyph prefix", seed=SEED,
                          dispatch="optional; if both mandatory arms fail and full cap plus closeout fits")
            },
            inputs={label: {field: manifest[label][field] for field in ("packet", "seed", "answer")
                            if field in manifest[label]} | dict(crop=pin(TMP / f"{label}-crop.json"))
                    for label in (EN, FI, SHUFFLE)},
            null_seeds={label: stock["trial"]["matched_null_seeds"][label] for label in (EN, SHUFFLE)},
            selection=dict(prefix_witness="independent physical replay of every crop position",
                           full_key="legal width-four key, all 770 letters, exact full nine-body re-encryption",
                           fastest_prefix="lowest first independent prefix verification time among eligible arms; A breaks ties. B without FI0 is development-only if no other arm succeeds",
                           fi0="B must verify a prefix within 600 s for eligibility",
                           reading="unchanged 1652 pools, two archived null seeds per packet, 300 s per pool, unchanged 1648 selector and 1652 singleton rule; at least 1007 of 1027 with certified residual equivalence",
                           full_shuffle="repeat chosen prefix arm at 2400 s inclusive; the crop is identical, so check the shuffled full bodies with pinned 1583 completion in time left inside that same arm cap",
                           cube_spot_check="separate Glucose4 instance, first/middle/last recorded refutation per kind, 2048 conflicts each and up to 120 s inside shuffle cap",
                           freeze_condition="qualifying EN0 pick, all four matched null pools complete and silent, full shuffle exact UNSAT and its one-row query silent; B requires FI0 control",
                           fallback_margin="25% of measured maximum for the chosen arm on plant and shuffle, rounded up to 60 s",
                           early_stop="once sealed eligible picks plus remaining plants are fewer than three",
                           dispatch_order="A EN0, B EN0, B FI0. For a verified EN0 prefix, run chosen arm on full shuffle crop, then its spot check if applicable, then the unchanged pools. Use any full shuffle witness from direct replay or the pool. Otherwise use the remaining shuffle allowance for full-suffix completion.")))


def load_benchmark():
    assert BENCH.read_bytes() == commit_bytes(BENCH), "Commit the benchmark before dispatch"
    protocol = read(BENCH)
    for spec in protocol["files"]:
        checked(spec)
    return protocol


def prefix_arm(protocol, arm, label, cap, minimum=None):
    original = checked(protocol["inputs"][label]["packet"])
    crop_path = checked(protocol["inputs"][label]["crop"])
    packet, cropped = read(original), read(crop_path)
    args, boundary = (), None
    if arm == "C":
        boundary = boundary_glyphs(packet, cropped)
        path = TMP / f"{label}-boundaries.json"
        write(path, boundary)
        args = (path,)
    name = f"{arm}-{label}"
    raw_path, run = worker(name, arm, cap, crop_path, *args, minimum=minimum)
    raw = read(raw_path) if raw_path.exists() else {}
    key, first = raw.get("certificate"), raw.get("first_verified_awake_seconds")
    verified = key is not None and first is not None and first <= run["effective_cap_seconds"]
    details = dict(arm=arm, input=label, run=run, first_verified_prefix_seconds=first if verified else None,
                   status="SAT" if verified else "UNSAT" if raw.get("status") == "UNSAT" else "TIME_CAP",
                   sat=raw.get("sat"), cnf=raw.get("current_cnf", raw.get("initial_cnf")),
                   root_cubes=raw.get("root"), by_depth=raw.get("partition_depths"),
                   root_split=raw.get("phases", {}).get("lookahead", {}).get("plan"),
                   peak_rss_bytes=raw.get("peak_rss_bytes"),
                   snapshot=pin(raw_path) if raw_path.exists() else None)
    trace = raw_path.with_suffix(".refutations.jsonl")
    if trace.exists():
        details["refutations"] = pin(trace)
    if verified:
        assert tuple(map(len, key["plaintext"])) == tuple(map(len, cropped["crib"]))
        proof = independent_positions(cropped, key, boundary)
        assert proof == raw["independent_replay"] and proof["letters"] == 770
        assert replay(cropped, key, "W4") == 9
        key_path = WORK / "keys" / f"{name}-prefix.json"
        write(key_path, key)
        complete = full_certificate(packet, key)
        details.update(prefix_replay=proof, prefix_key=pin(key_path),
                       direct_valid_full_key=complete is not None)
        if complete is not None:
            key_path = WORK / "keys" / f"{name}-full.json"
            write(key_path, complete)
            details["direct_full_key"] = pin(key_path)
    write(OUT / f"PREFIX_{name}.json", details)
    return details


def plant(protocol):
    with stage("Stage 2 EN0 stock prefix"):
        a = prefix_arm(protocol, "A", EN, protocol["arms"]["A"]["cap"])
    with stage("Stage 2 EN0 recursive prefix"):
        b = prefix_arm(protocol, "B", EN, protocol["arms"]["B"]["cap"])
    with stage("Stage 2 FI0 recursive control"):
        fi = prefix_arm(protocol, "B", FI, protocol["arms"]["B"]["positive_control"]["cap"])
    solved = [row for row in (a, b) if row["status"] == "SAT"]
    eligible = [row for row in solved if row["arm"] == "A" or fi["status"] == "SAT"]
    chosen = min(eligible or solved, key=lambda row: (row["first_verified_prefix_seconds"], row["arm"])) if solved else None
    c = None
    if not chosen and START["timed_dispatch_seconds"]-dispatch_used() >= protocol["arms"]["C"]["cap"] \
            and STOP-awake() >= protocol["arms"]["C"]["cap"]+180:
        with stage("Stage 2 optional EN0 boundary prefix"):
            c = prefix_arm(protocol, "C", EN, protocol["arms"]["C"]["cap"])
    result = dict(en0=[a, b, c], fi0=fi, chosen=chosen["arm"] if chosen else None,
                  c_reason=None if c else "conserve dispatch for shuffle and pools" if chosen else "dispatch or awake limit",
                  b_control_passed=fi["status"] == "SAT")
    result["direct_replay_grades"] = {
        row["arm"] + "-" + row["input"]: grade(
            find_case(row["input"]), find_case(row["input"], "answer"), read(checked(row["direct_full_key"])))
        for row in (a, b, fi, c) if row and row.get("direct_valid_full_key")
    }
    write(OUT / "STAGE2.json", result)
    return result


def run_pool(label, request):
    path = TMP / f"{label}-pool-input.json"
    write(path, request)
    try:
        raw_path, run = worker(f"{label}-pool", "pool", 300, path)
    except TimeoutError as error:
        return dict(status="UNRUN_DISPATCH_LIMIT", blocker=str(error), request=pin(path))
    raw = read(raw_path) if raw_path.exists() else {}
    if raw.get("status") != "COMPLETE" or run["status"] != "EXIT":
        raw["status"] = "TIME_CAP"
    return raw | dict(request=pin(path), run=run)


def pool_witness(packet, key, fixed, weak, raw):
    if raw["status"] != "COMPLETE" or not raw["sweep"]["distinct_texts"]:
        return None
    stream = checked(raw["streams"][0])
    letter, row, text = next(native_records(stream, packet["n"]))
    candidate = witness(key, fixed, weak, letter, row, text)
    certificate = full_certificate(packet, candidate)
    assert certificate is not None
    return certificate


def pools(protocol, label, arm_row):
    prefix = read(checked(arm_row["prefix_key"]))
    packet = read(checked(protocol["inputs"][label]["packet"]))
    key = {field: prefix[field] for field in ("q", "T")}
    fixed, weak, means = constraints(packet, key, "en")
    seeds = protocol["null_seeds"][label]
    roles = [f"null{i}" for i in range(len(seeds))]
    targets, metadata = {"query": packet}, {}
    for role, seed in zip(roles, seeds, strict=True):
        targets[role], metadata[role] = shuffle_body(packet, weak, seed)
    outcomes = {role: run_pool(f"{label}-{role}", dict(packet=target, language="en", key=key, fixed=fixed, weak=weak))
                for role, target in targets.items()}
    freeze = read(OLD / "FREEZE.json")
    choices = select_panel(outcomes, roles, freeze["absolute"]["min_mean_log2_bits"])
    report = {}
    for role, (candidate, reason, branch, refs) in choices.items():
        spec = None
        if candidate is not None:
            assert full_certificate(targets[role], candidate) == candidate
            path = WORK / "keys" / f"{label}-{role}-selection.json"
            write(path, candidate)
            spec = pin(path)
        report[role] = summary(outcomes[role]) | dict(decision=dict(
            selected=spec, reason=reason, branch=branch, references=refs))
    evaluation, full_witness = None, None
    if label == EN:
        truth = find_case(EN, "answer")
        assert full_certificate(packet, truth) == truth
        evaluation = dict(
            exact_in_pool=exact_in_pool(outcomes["query"], truth["plaintext"]),
            pick=grade(packet, truth, choices["query"][0]),
            unselected_stock_leader=grade(packet, truth, outcomes["query"].get("profiles", {}).get("5", {}).get("best")))
    else:
        candidate = pool_witness(packet, key, fixed, weak, outcomes["query"])
        if candidate is not None:
            path = WORK / "keys" / f"{label}-pool-witness.json"
            write(path, candidate)
            full_witness = pin(path)
    output = dict(weak_body=weak+1, direct_suffix_scores=means, matched_shuffles=metadata,
                  pools=report, evaluation=evaluation, full_witness=full_witness)
    write(OUT / f"POOLS_{label}.json", output)
    return output


def shuffle_and_downstream(protocol, result):
    chosen = result["chosen"]
    if not chosen:
        checkpoint("Stage 3 shuffle and pools", "SKIP", reason="Neither mandatory arm verified EN0 within cap")
        return None
    chosen_row = next(row for row in result["en0"] if row and row["arm"] == chosen)
    cap = protocol["arms"][chosen]["cap"]
    with stage("Stage 3 matched full shuffle prefix"):
        try:
            shuffle = prefix_arm(protocol, chosen, SHUFFLE, cap, minimum=15)
        except TimeoutError as error:
            shuffle = dict(status="UNRUN", blocker=str(error), run=dict(awake_seconds=0))
    check, exact = None, None
    room = max(0., cap-shuffle["run"]["awake_seconds"])
    if chosen == "B" and shuffle.get("refutations") and shuffle.get("root_cubes"):
        with stage("Stage 3 Glucose refutation spot-check"):
            check_cap = min(120, room, START["timed_dispatch_seconds"]-dispatch_used()-1800)
            if check_cap >= 15:
                path, run = worker("shuffle-glucose", "spot-check", check_cap,
                                   checked(protocol["inputs"][SHUFFLE]["crop"]), checked(shuffle["snapshot"]),
                                   checked(shuffle["refutations"]))
                check = (read(path) if path.exists() else {"checks": []}) | dict(run=run)
                room -= run["awake_seconds"]
            else:
                check = dict(status="UNRUN", reason="Fewer than 15 dispatch seconds available after pool reserve")
            write(OUT / "SHUFFLE_GLUCOSE.json", check)
    with stage("Stage 3 EN0 query and matched null pools"):
        query = pools(protocol, EN, chosen_row)
    with stage("Stage 3 full shuffle query and matched null pools"):
        # Both packets have the same crop, even if the separate shuffle dispatch caps.
        control_prefix = shuffle if shuffle["status"] == "SAT" else chosen_row
        control = pools(protocol, SHUFFLE, control_prefix)
    with stage("Stage 3 full-body shuffle feasibility"):
        remaining = min(room, START["timed_dispatch_seconds"]-dispatch_used())
        witness_pin = shuffle.get("direct_full_key") or control["full_witness"]
        if witness_pin:
            exact = dict(status="SAT", certificate=witness_pin, replay_messages=9)
        elif remaining >= 15:
            target = checked(protocol["inputs"][SHUFFLE]["packet"])
            path, run = worker("shuffle-full-bodies", "full-shuffle", remaining,
                               target, checked(control_prefix["prefix_key"]))
            raw = read(path) if path.exists() else {}
            certificate = raw.get("certificate")
            if certificate is not None:
                assert full_certificate(read(target), certificate) == certificate
            status = raw.get("status", "TIME_CAP")
            if status == "SEARCHING":
                status = "TIME_CAP"
            exact = dict(status=status, run=run, snapshot=pin(path) if path.exists() else None,
                         replay_messages=9 if certificate else None, sat=raw.get("sat"),
                         initial_cnf=raw.get("initial_cnf"), current_cnf=raw.get("current_cnf"),
                         peak_rss_bytes=raw.get("peak_rss_bytes"), refinement_rounds=raw.get("refinement_rounds"))
        else:
            exact = dict(status="UNRUN", reason="Fewer than 15 dispatch seconds available")
        write(OUT / "SHUFFLE_FULL.json", exact)
    result = dict(chosen=chosen, shuffle_prefix=shuffle, shuffle_full=exact, glucose=check,
                  plant_pick=query["evaluation"], pools={label: pin(OUT / f"POOLS_{label}.json")
                  for label in (EN, SHUFFLE)}, shuffle_pool=control["pools"]["query"]["status"])
    write(OUT / "STAGE3.json", result)
    return result


def panel_freeze(protocol, plant_result, outcome):
    with stage("Stage 4 conditional sealed-panel freeze"):
        blockers = []
        if outcome is None:
            blockers.append("No verified EN0 prefix from either mandatory arm")
        else:
            if not outcome["plant_pick"]["pick"]["qualified"]:
                blockers.append("EN0 had no qualifying frozen pick")
            shuffle = outcome["shuffle_full"] or {}
            if shuffle.get("status") != "UNSAT":
                blockers.append("Full shuffle exact UNSAT was not established")
            for label in (EN, SHUFFLE):
                report = read(checked(outcome["pools"][label]))["pools"]
                roles = [role for role in report if role != "query" or label == SHUFFLE]
                if any(report[role]["status"] != "COMPLETE" or report[role]["decision"]["selected"]
                       for role in roles):
                    blockers.append(f"{label} controls did not all complete silently")
            if outcome["chosen"] == "B" and not plant_result["b_control_passed"]:
                blockers.append("Arm B did not pass its FI0 control")
        if blockers:
            write(OUT / "STAGE4.json", dict(fallback_frozen=False, blockers=blockers,
                  projected_one_worker_seconds=None, tracked_letters=899, grade="development only"))
            return
        chosen = outcome["chosen"]
        en = next(row for row in plant_result["en0"] if row and row["arm"] == chosen)
        shuffle = outcome["shuffle_prefix"]
        cap = 60*ceil(1.25*max(en["run"]["awake_seconds"], shuffle["run"]["awake_seconds"])/60)
        full_cap = 60*ceil(1.25*outcome["shuffle_full"]["run"]["awake_seconds"]/60)
        worst = 8*(900+cap+3*300) + 4*full_cap
        path = OUT / "FALLBACK_FREEZE.json"
        write(path, dict(benchmark=pin(BENCH), baseline=pin(OLD / "FREEZE.json"), utc=utc(),
             solver=dict(stock_prefix_seconds=900, fallback=protocol["arms"][chosen] | dict(cap=cap),
                         fallback_arm=chosen, one_row_pool_seconds=300, full_shuffle_completion_seconds=full_cap),
             panel=dict(english=2, finnish=2, matched_full_shuffles=4, matched_nulls=16, workers=1,
                        required_picks=3, minimum_correct_letters=1007, all_controls_complete_and_silent=True,
                        early_stop="Stop when eligible sealed picks plus remaining plants are fewer than three",
                        fresh_input_generation="Use disjoint new titles and seeds committed before generation",
                        grade_after_seal=True),
             projected_one_worker_solver_seconds=worst,
             projection="8 packets at stock + fallback + three pools each, plus 4 full-suffix checks"))
        write(OUT / "STAGE4.json", dict(fallback_frozen=True, freeze=pin(path), tracked_letters=899,
              projected_one_worker_seconds=worst, grade="development only"))


def run_benchmark():
    protocol = load_benchmark()
    result = plant(protocol)
    outcome = shuffle_and_downstream(protocol, result)
    panel_freeze(protocol, result, outcome)


if __name__ == "__main__":
    command, = sys.argv[1:]
    if command == "preflight":
        preflight()
    elif command == "freeze":
        freeze_benchmark()
        write(OUT / "STAGE1.json", dict(awake_seconds=elapsed(), protocol=pin(BENCH)))
    elif command == "run":
        run_benchmark()
    else:
        raise ValueError(command)
