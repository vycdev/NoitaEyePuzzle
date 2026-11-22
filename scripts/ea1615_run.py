"""Run the exact start-placement comparison on four opened practice packets."""

from collections import Counter
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
import subprocess
import sys
from time import process_time

from ca1613_allocate import allocate as greedy, export_crib, opening_lengths
from cf1583_worker import prefix_packet
from ea1615_allocate import RADIUS, RELOCATION, recount
from fg1605_runtime import CUTS, ORDER, SEED_TEXT, cell, install_signal_handlers
from fm1577_common import LENGTHS, ROOT, awake, read, utc, write
import gp1581_pack as pack
from gp1581_grade import grade_null, grade_plant
from gp1581_runtime import pin
import lg1603_runtime as watchdog
from lg1603_worker import key_hint

WORK = ROOT / "generated/ea1615"
OUT = ROOT / "results/exactalloc29_1615_20261122"
ARCHIVE = ROOT / "results/freshgate960_1605_20261122"
PREVIOUS = ROOT / "results/criballoc29_1613_20261122"
REF = "949e6ec8a"
STANDARD = (74, 76, 88, 76, 102, 92, 88, 89, 85)
ARMS = ("standard", "optimized")
ORDERED_ARMS = tuple((root, arm) for i, root in enumerate(ORDER)
                     for arm in (ARMS if i % 2 == 0 else ARMS[::-1]))
BUDGETS = dict(allocation=60, pilot_prefix=145, pilot_replay=15, prefix=120, ending=45, shuffle_ending=75)
PLAN = OUT / "PLAN.md"
START = read(WORK / "START.json")
DEADLINE = START["start_awake"] + START["limit_seconds"]
CPU_START = process_time()


def deposit(name, **fields):
    now = awake()
    row = dict(utc=utc(), awake_seconds=round(now - START["start_awake"], 3),
               remaining_seconds=round(DEADLINE - now, 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), row["awake_seconds"], flush=True)
    return row


def check_clock():
    if awake() >= DEADLINE - watchdog.RESERVE:
        raise TimeoutError("The measured-awake research window reached the closeout reserve")


def begin(stage):
    check_clock()
    deposit(f"{stage}_START", status="RUNNING", resources=watchdog.resources())


def verify(spec):
    path = ROOT / spec["path"]
    assert pin(path) == spec, f"Pin mismatch: {path}"
    return path


def opened(manifest, root, answer=False):
    assert root in ORDER
    label = cell(root)
    spec = manifest["answers" if answer else "packets"][label]
    relative = (f"generated/fg1605/sealed/{label}.answer.json" if answer
                else f"generated/fg1605/public/{label}.json")
    assert spec["path"] == relative
    return read(verify(spec))


def solver_packet(public, crib):
    assert public["copy_ties"] == [] and public["sites"] == [29*x//27 for x in range(27)]
    return dict(n=public["n"], a=public["a"], sites=public["sites"], names=[], moves=[],
                ciphertext=public["ciphertext"], crib=crib, lm="-", source_model="-")


def prepare(tag, public, crib):
    started = awake()
    packet = solver_packet(public, crib)
    full = WORK / f"inputs/{tag}.json"
    cropped = WORK / f"inputs/{tag}-prefix.json"
    write(full, packet)
    write(cropped, prefix_packet(packet))
    return dict(packet=pin(full), prefix_packet=pin(cropped), assembly_seconds=round(awake()-started, 6))


def physical_replay(packet, key):
    """Independently advance each glyph's physical position and emit from its reader."""
    n, a = packet["n"], packet["a"]
    q, rows, text = (key[name] for name in ("q", "T", "plaintext"))
    sites = packet["sites"]
    assert sites == [n*x//a for x in range(a)]
    assert "sites" not in key or key["sites"] == sites
    assert sorted(q) == list(range(n)) and len(rows) == a
    assert all(sorted(row) == list(range(n)) and sum(i != x for i, x in enumerate(row)) <= 4
               for row in rows)
    push = [[row.index((old - 1) % n) for old in range(n)] for row in rows]
    reset = {glyph: pos for pos, glyph in enumerate(q)}
    count, letters = 0, 0
    for body, crib, cipher in zip(text, packet["crib"], packet["ciphertext"], strict=True):
        position = reset
        for x, known, glyph in zip(body, crib, cipher, strict=True):
            assert type(x) is int and 0 <= x < a and (known is None or x == known)
            assert position[glyph] == sites[x]
            position = {symbol: push[x][slot] for symbol, slot in position.items()}
            letters += 1
        count += 1
    assert count == len(packet["ciphertext"])
    return dict(messages=count, letters=letters)


def archived_positive(manifest):
    label = cell("FI0")
    public = opened(manifest, "FI0")
    crib = verify(manifest["cribs"]["960"][label])
    assert crib == ROOT / f"generated/fg1605/rungs/960/cribs/{label}.json"
    selection = read(ARCHIVE / "SEAL_960.json")["outputs"][label]
    retained = read(ARCHIVE / f"RUN_960-{label}-prefix.json")["output"]
    assert selection["path"] == f"generated/fg1605/outcomes/960-{label}-selection.json"
    assert retained["path"] == f"generated/fg1605/outputs/960-{label}-prefix.json"
    prefix, full = (read(verify(spec))["certificate"] for spec in (retained, selection))
    packet = solver_packet(public, read(crib)["crib"])
    cropped = prefix_packet(packet)
    assert tuple(map(len, cropped["crib"])) == CUTS[960]
    assert {k: prefix[k] for k in ("q", "T")} == {k: full[k] for k in ("q", "T")}
    return dict(prefix=retained, selection=selection, crib=pin(crib),
                prefix_replay=physical_replay(cropped, prefix), full_replay=physical_replay(packet, full))


def preflight():
    begin("STAGE0")
    historical = read(ARCHIVE / "PINS.json")
    versions = historical["versions"]
    assert (version("numpy"), version("python-sat"), sys.version) == (
        versions["numpy"], versions["sat"], versions["python"])
    for spec in (*historical["files"], versions["native"]):
        verify(spec)

    tracked = [ARCHIVE / p for p in ("PLAN.md", "PINS.json", "GENERATOR.json", "STAGE1.json",
                                    "SEAL_960.json", f"RUN_960-{cell('FI0')}-prefix.json")]
    tracked += [PREVIOUS / p for p in ("PLAN.md", "ALLOCATIONS.json")]
    tracked += [ROOT / p for p in ("scripts/ca1613_allocate.py", "scripts/ca1613_end.py",
                                   "scripts/cr1413_common.py", "scripts/cr1413_prepare.py",
                                   "results/w4gatepack_1581_20261122/GENERATOR.json",
                                   "results/freemove29_1577_20261122/STAGE0.json")]
    subprocess.run(["git", "diff", "--exit-code", REF, "--", *map(str, tracked)], cwd=ROOT,
                   check=True, timeout=20)
    manifest = read(ARCHIVE / "STAGE1.json")
    assert manifest["status"] == "PASS"
    generator = read(verify(manifest["generator"]))
    assert read(ARCHIVE / "GENERATOR.json") == generator
    for spec in generator["files"]:
        verify(spec)
    assert verify(generator["detector"]["build"]) == ROOT / "generated/fg1605/cache/tk1310_detect.dylib"
    assert tuple(pack.masks()["770"]) == STANDARD
    assert tuple(read(tracked[-2])["masks"]["770"]) == STANDARD and sum(STANDARD) == 770

    archived = read(PREVIOUS / "ALLOCATIONS.json")
    rows = {}
    for root in ORDER:
        public = opened(manifest, root)
        glyphs = public["ciphertext"]
        assert (public["n"], public["a"], public["law"], public["kind"]) == (29, 27, "W4", "plant")
        assert tuple(public["known_letter_masks"]["770"]) == STANDARD
        assert [list(row) for row in opening_lengths(glyphs)] == public["openings"]
        assert archived["packets"][root] == manifest["packets"][cell(root)]
        local = greedy(glyphs, LENGTHS, STANDARD)
        for key in ("standard", "cuts", "opening_minimum", "standard_pairs", "new_pairs",
                    "extra_pairs", "relocated", "exchanges"):
            assert local[key] == archived["allocations"][root][key] or normalize(local[key]) == (
                archived["allocations"][root][key]), (root, key)
        assert recount(glyphs, LENGTHS, STANDARD, STANDARD) == (local["standard_pairs"], 0)
        assert recount(glyphs, LENGTHS, STANDARD, local["cuts"]) == (local["new_pairs"], local["relocated"])
        rows[root] = {k: local[k] for k in ("cuts", "standard_pairs", "new_pairs", "extra_pairs", "relocated")}

    archived_replay = archived_positive(manifest)
    solver_run, cases = watchdog.timed("solver-toys", 600, "lg1603_toys.py")
    assert (solver_run["status"], cases["cases"], cases["impossible"]) == ("PASS", 84, 34)
    grader_run, grader = watchdog.timed("grader-toy", 120, "lg1603_preflight.py", "toy")
    assert grader_run["status"] == "PASS" and grader["text_queries"] == 64
    allocator_run, allocator = watchdog.timed("allocation-toy", 60, "ea1615_allocate.py", "toy")
    assert allocator_run["status"] == allocator["status"] == "PASS"
    deposit("STAGE0", status="PASS", historical_ref=REF, historical_pin_count=len(historical["files"]),
            tracked_inputs=[pin(path) for path in tracked], native=versions["native"],
            detector=generator["detector"]["build"], opened_packets={
                root: manifest["packets"][cell(root)] for root in ORDER},
            archived_replay=archived_replay, greedy=rows, solver_toys={
                k: cases[k] for k in ("cases", "impossible", "keys", "endings", "seeds")},
            grader_toy_queries=grader["text_queries"], allocation_toys=allocator,
            runs=[solver_run, grader_run, allocator_run])
    return manifest, rows


def normalize(value):
    if isinstance(value, (list, tuple)):
        return [normalize(item) for item in value]
    if isinstance(value, dict):
        return {k: normalize(v) for k, v in value.items()}
    return value


def placement(manifest, greedy_rows):
    begin("PLACEMENT")
    deposit("FREEZE", status="FROZEN", plan=pin(PLAN), code=[
        pin(ROOT / f"scripts/ea1615_{name}.py") for name in ("allocate", "run")],
        ortools=version("ortools"), frozen_pins=pin(ARCHIVE / "PINS.json"),
        preflight=pin(OUT / "STAGE0.json"), budgets=BUDGETS, arms=ORDERED_ARMS,
        radius=RADIUS, relocation=RELOCATION, pair_increase=5, qualifying_roots=3,
        grade=dict(minimum_correct=1007, total=1027, exact_messages=9,
                   crib_match=True, certify_all_residuals=True),
        gain=dict(minimum_new_only=2, maximum_standard_only=0, maximum_shuffle_alarms=0))

    rows = {}
    for root in ORDER:
        check_clock()
        glyphs = opened(manifest, root)["ciphertext"]
        path = WORK / f"inputs/{root}-allocation.json"
        write(path, dict(glyphs=glyphs, lengths=LENGTHS, standard=STANDARD))
        run, result = watchdog.timed(f"{root}-allocation", BUDGETS["allocation"],
                                     "ea1615_allocate.py", "optimize", path)
        base = greedy_rows[root]["standard_pairs"]
        vector = result.get("cuts")
        relocated = extra = None
        if vector is not None:
            count, relocated = recount(glyphs, LENGTHS, STANDARD, vector)
            assert count == result["coverage"] and relocated >= RELOCATION
            extra = count - base
        upper = result.get("coverage_upper_bound")
        below_threshold = upper is not None and upper < base + 5
        qualifies = run["status"] == "OPTIMAL" and result["status"] == "OPTIMAL" and extra >= 5
        rows[root] = dict(run=run, model=result, allocator_input=pin(path), standard_pairs=base,
                          greedy_pairs=greedy_rows[root]["new_pairs"], proposed_extra_pairs=extra,
                          relocated=relocated, proved_maximum=(result.get("coverage")
                              if result.get("coverage_status") == "OPTIMAL" else None),
                          below_threshold_proved=below_threshold, qualifies=qualifies,
                          used_cuts=vector if qualifies else STANDARD)
        deposit(f"PLACEMENT_{root}", status="QUALIFIES" if qualifies else "DOES_NOT_QUALIFY", **rows[root])
    good = [root for root in ORDER if rows[root]["qualifies"]]
    continuation = len(good) >= 3
    deposit("PLACEMENT", status="PASS" if continuation else "PLACEMENT_STOP",
            vector_freeze=True, allocation=rows, qualifying_roots=good)
    return rows, good


def exports(manifest, rows):
    begin("EXPORT")
    builds, replays = {}, {}
    for root in ORDER:
        public, answer = opened(manifest, root), opened(manifest, root, answer=True)
        replays[root] = physical_replay(solver_packet(public, answer["plaintext"]), answer)
        for arm, cuts in zip(ARMS, (STANDARD, rows[root]["used_cuts"]), strict=True):
            if arm == "optimized" and not rows[root]["qualifies"]:
                builds[f"{root}-{arm}"] = builds[f"{root}-standard"]
                continue
            began = awake()
            crib = export_crib(answer["plaintext"], LENGTHS, cuts, 27)
            export_seconds = awake() - began
            tag = f"{root}-{arm}"
            builds[tag] = prepare(tag, public, crib) | dict(export_seconds=round(export_seconds, 6))
            cropped = read(verify(builds[tag]["prefix_packet"]))
            assert tuple(map(len, cropped["crib"])) == tuple(cuts) and sum(cuts) == 770
    label = cell("FI0")
    crib = read(verify(manifest["cribs"]["960"][label]))["crib"]
    assert crib == export_crib(opened(manifest, "FI0", True)["plaintext"], LENGTHS, CUTS[960], 27)
    builds["FI0-960"] = prepare("FI0-960", opened(manifest, "FI0"), crib)
    for name, suffix in (("packet", ""), ("prefix_packet", "-prefix")):
        old = ROOT / f"generated/fg1605/inputs/960-{label}{suffix}.json"
        assert verify(builds["FI0-960"][name]).read_bytes() == old.read_bytes()
    deposit("EXPORT", status="FROZEN", builds=builds, planted_replays=replays, placement=pin(OUT / "PLACEMENT.json"),
            opened_answers={root: manifest["answers"][cell(root)] for root in ORDER},
            archived_fi0_worker_inputs_byte_identical=True)
    return builds


def prefix_search(tag, cap, construction):
    check_clock()
    run, raw = watchdog.timed(f"{tag}-prefix", cap, "lg1603_prefix.py", verify(construction["prefix_packet"]))
    if raw.get("certificate"):
        replay = physical_replay(read(verify(construction["prefix_packet"])), raw["certificate"])
        assert replay["messages"] == 9
    else:
        replay = None
    return run | dict(formula_build_seconds=raw.get("build_seconds"), independent_replay=replay), (
        run["output"] if replay else None)


def ending_search(tag, root, cap, construction, retained, fixed=False):
    check_clock()
    initial = verify(retained) if retained else "-"
    run, raw = watchdog.timed(tag, cap, "ca1613_end.py", verify(construction["packet"]),
                              initial, watchdog.ASSETS, root[:2].lower(), "fixed" if fixed else "fallback")
    timing = WORK / f"outputs/{tag}.build.json"
    return dict(run=run, raw_status=raw.get("status"), legal_endings=raw.get("endings_found", 0),
                c1_rule=raw.get("rule", "abstain"), fixed_key_legal=raw.get("seed_legal"),
                formula_build_seconds=read(timing)["build_seconds"] if timing.exists() else None,
                first_witness_seconds=raw.get("first_seconds")), raw


def grade(manifest, root, raw, cuts, construction):
    public = opened(manifest, root)
    answer = opened(manifest, root, True)
    public["known_letter_masks"][str(sum(cuts))] = cuts
    key = raw.get("certificate")
    replay = physical_replay(read(verify(construction["packet"])), key) if key else None
    if replay:
        assert replay == dict(messages=9, letters=1027)
    report = grade_plant(public, answer, key, key["plaintext"] if key else None, sum(cuts))
    return report | dict(independent_replay=replay)


def pilot(manifest, good, builds):
    begin("PILOT")
    tag = "FI0-960"
    build = builds[tag]
    prefix, retained = prefix_search(tag, BUDGETS["pilot_prefix"], build)
    ending = qualification = None
    if retained:
        ending, raw = ending_search(tag, "FI0", BUDGETS["pilot_replay"], build, retained, fixed=True)
        qualification = grade(manifest, "FI0", raw, CUTS[960], build)
        assert ending["legal_endings"] <= 1
    if not qualification or not qualification["passed"]:
        deposit("PILOT", status="CONTROL_STOP", prefix=prefix, ending=ending, grade=qualification,
                planted_key_exports="NOT_RUN")
        return False
    root = "FI0" if "FI0" in good else good[0]
    answer = opened(manifest, root, True)
    diagnostics = {}
    for arm in ARMS:
        packet = read(verify(builds[f"{root}-{arm}"]["packet"]))
        sample = prefix_packet(packet)
        planted_prefix = answer | {"plaintext": sample["crib"]}
        assert physical_replay(sample, planted_prefix) == dict(messages=9, letters=770)
        seed = key_hint(packet, planted_prefix)
        assert seed["plaintext"] == answer["plaintext"]
        diagnostics[arm] = physical_replay(packet, seed)
        assert diagnostics[arm] == dict(messages=9, letters=1027)
    deposit("PILOT", status="PASS", prefix=prefix, ending=ending, grade=qualification,
            planted_key_root=root, planted_key_exports=diagnostics)
    return True


def trial(manifest, rows, builds):
    begin("PAIRED")
    unchanged = [root for root in ORDER if not rows[root]["qualifies"]]
    order = [(root, arm) for root, arm in ORDERED_ARMS if root not in unchanged or arm == "standard"]
    deposit("TRIAL_FREEZE", status="FROZEN", specification=pin(OUT / "FREEZE.json"),
            exports=pin(OUT / "EXPORT.json"), planned_order=ORDERED_ARMS,
            actual_order=order, unchanged=unchanged)
    cases = {}
    for root, arm in order:
        tag = f"{root}-{arm}"
        prefix, retained = prefix_search(tag, BUDGETS["prefix"], builds[tag])
        ending, _ = ending_search(tag, root, BUDGETS["ending"], builds[tag], retained)
        cases[tag] = dict(prefix=prefix, retained=retained, ending=ending)
        deposit(f"PAIR_{tag}", status="COMPLETE", **cases[tag])
    deposit("TRIAL_SEARCH", status="OUTPUTS_FIXED", cases=cases)
    for root, arm in order:
        tag = f"{root}-{arm}"
        case = cases[tag]
        output = case["ending"]["run"]["output"]
        raw = read(verify(output)) if output else {}
        cuts = STANDARD if arm == "standard" else rows[root]["used_cuts"]
        case["grade"] = grade(manifest, root, raw, cuts, builds[tag])
        status = case["ending"]["run"]["status"]
        if case["grade"]["passed"]:
            disposition = "QUALIFIES"
        elif status in {"TIME_CAP", "MEMORY_CAP"}:
            disposition = "CAPPED_WITH_WITNESS" if case["ending"]["legal_endings"] else "SILENT_CAP"
        elif status in {"UNSAT", "UNSAT_ROOT"}:
            disposition = "EXHAUSTED_WITH_WITNESS" if case["ending"]["legal_endings"] else "EXCLUDED"
        else:
            assert status == "C1_PICK"
            disposition = "SELECTED_BELOW_GRADE"
        case["disposition"] = disposition
    for root in unchanged:
        cases[f"{root}-optimized"] = cases[f"{root}-standard"] | dict(unchanged=True)
    gains = [root for root in ORDER if cases[f"{root}-optimized"]["grade"]["passed"]
             and not cases[f"{root}-standard"]["grade"]["passed"]]
    losses = [root for root in ORDER if cases[f"{root}-standard"]["grade"]["passed"]
              and not cases[f"{root}-optimized"]["grade"]["passed"]]
    unresolved = [root for root in ORDER if root not in unchanged and all(
        cases[f"{root}-{arm}"]["disposition"] in {"SILENT_CAP", "CAPPED_WITH_WITNESS"} for arm in ARMS)]
    deposit("PAIRED", status="GRADED", cases=cases, gains=gains, losses=losses,
            unresolved_both_capped=unresolved, unchanged=unchanged,
            qualifying={arm: sum(cases[f"{root}-{arm}"]["grade"]["passed"] for root in ORDER) for arm in ARMS})
    return cases, gains, losses


def controls(manifest, allocations, builds, cases, gains, losses):
    begin("CONTROLS")
    results = {root: dict(disposition="NOT_REQUIRED") for root in ORDER}
    if gains:
        generator = read(ARCHIVE / "GENERATOR.json")
        pack.DETECTOR = verify(generator["detector"]["build"])
        geo, _ = pack.read_geometry()
        protected = {tuple(site) for edge in geo["S3"]["fixed_background"] for site in edge}
        master = sha256(SEED_TEXT.encode()).digest()
        assert master.hex() == generator["master_sha256"]
    for root in gains:
        check_clock()
        start = awake()
        plant = opened(manifest, root)
        cuts = allocations[root]["used_cuts"]
        effective = [[0 if t < cut else -1 for t in range(length)]
                     for length, cut in zip(LENGTHS, cuts, strict=True)]
        seed = pack.seed(master, cell(root), "suffix-shuffle")
        glyphs, changes = pack.SOURCE["matched_null"](plant["ciphertext"], effective, protected, seed)
        shuffled = pack.packet_payload(cell(root, True), "shuffle", glyphs, geo, 29, "floor",
                                       plant["known_letter_masks"] | {"770": cuts})
        assert shuffled["openings"] == plant["openings"] and pack.distinct_adjacent(glyphs)
        for b, (old, new) in enumerate(zip(plant["ciphertext"], glyphs, strict=True)):
            assert old != new and Counter(old) == Counter(new)
            assert all(old[t] == new[t] for t, val in enumerate(effective[b])
                       if val >= 0 or (b, t) in protected)
        parent = builds[f"{root}-optimized"]
        crib = read(verify(parent["packet"]))["crib"]
        tag = f"{root}-optimized-shuffle"
        build = prepare(tag, shuffled, crib)
        assert verify(build["prefix_packet"]).read_bytes() == verify(parent["prefix_packet"]).read_bytes()
        setup_seconds = awake() - start
        prior = cases[f"{root}-optimized"]["retained"]
        ending, raw = ending_search(tag, root, BUDGETS["shuffle_ending"], build, prior)
        key = raw.get("witness")
        if key is not None:
            assert physical_replay(read(verify(build["packet"])), key) == dict(messages=9, letters=1027)
        result = grade_null(shuffled, {"certificate": key}, ending["run"]["status"])
        results[root] = dict(disposition=result["outcome"], ending=ending, grade=result,
                             construction=build, shuffle_setup_seconds=round(setup_seconds, 6),
                             shuffle_seed=seed, changes=changes, prefix_reused=prior)
        deposit(f"CONTROL_{root}", status=result["outcome"], **results[root])
    alarms = [root for root in gains if results[root]["disposition"] == "CERTIFICATE"]
    silent = all(results[root]["grade"]["silent"] for root in gains)
    verdict = ("NULL_ALARM" if alarms else "DEVELOPMENT_GAIN" if len(gains) >= 2 and not losses and silent
               else "NO_DEVELOPMENT_GAIN")
    deposit("CONTROLS", status=verdict, controls=results, alarms=alarms, required=len(gains))


def main():
    watchdog.WORK = WORK
    watchdog.OUT = WORK
    watchdog.LIMIT = START["limit_seconds"]
    watchdog.RESERVE = 180
    install_signal_handlers()
    assert not (OUT / "STAGE0_START.json").exists()
    write(OUT / "START.json", START)
    manifest, greedy_rows = preflight()
    allocations, good = placement(manifest, greedy_rows)
    if len(good) < 3:
        return "PLACEMENT_STOP"
    builds = exports(manifest, allocations)
    if not pilot(manifest, good, builds):
        return "CONTROL_STOP"
    cases, gains, losses = trial(manifest, allocations, builds)
    controls(manifest, allocations, builds, cases, gains, losses)
    return read(OUT / "CONTROLS.json")["status"]


if __name__ == "__main__":
    try:
        outcome = main()
    except Exception as error:
        deposit("FAILURE", status="STOP", error_type=type(error).__name__, error=str(error))
        raise
    finally:
        workers = [read(path) for path in sorted(WORK.glob("RUN_*.json"))]
        deposit("RESEARCH_CLOSE", status=locals().get("outcome", "INCOMPLETE"),
                worker_count=len(workers), worker_cpu_seconds=round(sum(r["cpu_seconds"] for r in workers), 3),
                controller_cpu_seconds=round(process_time() - CPU_START, 3),
                peak_rss_bytes=max((r["peak_rss_bytes"] for r in workers), default=0),
                minimum_dispatch_free_bytes=min((r["resources"]["disk_free_bytes"] for r in workers),
                                                default=START["start_disk_free_bytes"]),
                all_workers_reaped=all(r["reaped"] for r in workers))
