"""Run the frozen CRIBALLOC29 synthetic development comparison on macOS."""
import argparse
from collections import Counter
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
import sys
from time import process_time

from ca1613_allocate import allocate, export_crib, opening_lengths, toy
from cf1583_worker import prefix_packet
from fg1605_runtime import CUTS, ORDER, SEED_TEXT, cell
from fm1577_common import LENGTHS, ROOT, awake, read, replay, utc, write
import gp1581_pack as pack
from gp1581_grade import grade_null, grade_plant
from gp1581_runtime import pin
import lg1603_runtime as watchdog
from lg1603_worker import key_hint

WORK = ROOT / "generated/ca1613"
OUT = ROOT / "results/criballoc29_1613_20261122"
ARCHIVE = ROOT / "results/freshgate960_1605_20261122"
STANDARD = (74, 76, 88, 76, 102, 92, 88, 89, 85)
ARMS = ("standard", "new")
PILOT_PREFIX, PILOT_REPLAY = 145, 15
PREFIX, ENDING, SHUFFLE = 120, 45, 75
START = read(WORK / "START.json")
DEADLINE = START["awake_start"] + START["limit_seconds"]
OVERHEAD_START = process_time()


def check_clock():
    if awake() >= DEADLINE:
        raise TimeoutError("7,200-second measured awake limit reached")


def deposit(name, **fields):
    now = awake()
    info = dict(utc=utc(), awake_seconds=round(now - START["awake_start"], 3),
                remaining_seconds=round(DEADLINE - now, 3),
                controller_cpu_seconds=round(process_time() - OVERHEAD_START, 3), **fields)
    write(OUT / f"{name}.json", info)
    print(name, info.get("status", ""), info["awake_seconds"], flush=True)
    return info


def begin(stage):
    check_clock()
    deposit(f"{stage}_START", status="RUNNING", resources=watchdog.resources())


def verify(spec, path=None):
    path = ROOT / spec["path"] if path is None else path
    assert pin(path) == spec, f"Pin mismatch: {path}"
    return path


def archived_packet(manifest, root, answer=False):
    label = cell(root)
    suffix = ".answer.json" if answer else ".json"
    folder = "sealed" if answer else "public"
    path = ROOT / f"generated/fg1605/{folder}/{label}{suffix}"
    spec = manifest["answers" if answer else "packets"][label]
    return read(verify(spec, path))


def solver_packet(public, crib):
    assert public["copy_ties"] == [] and public["sites"] == [29*x//27 for x in range(27)]
    return dict(n=public["n"], a=public["a"], sites=public["sites"], names=[], moves=[],
                ciphertext=public["ciphertext"], crib=crib, lm="-", source_model="-")


def prepare(tag, public, crib):
    started = awake()
    packet = solver_packet(public, crib)
    path = WORK / "inputs" / f"{tag}.json"
    cropped = path.with_name(f"{tag}-prefix.json")
    write(path, packet)
    write(cropped, prefix_packet(packet))
    return path, dict(packet=pin(path), prefix_packet=pin(cropped),
                      packet_assembly_seconds=round(awake() - started, 6))


def preflight(manifest):
    begin("STAGE0")
    historical = read(ARCHIVE / "PINS.json")
    versions = historical["versions"]
    assert (version("numpy"), version("python-sat"), sys.version) == (
        versions["numpy"], versions["sat"], versions["python"])
    for spec in (*historical["files"], versions["native"]):
        verify(spec)
    generator = read(verify(manifest["generator"], ARCHIVE / "GENERATOR.json"))
    for spec in generator["files"]:
        verify(spec)
    detector = verify(generator["detector"]["build"], ROOT / "generated/fg1605/cache/tk1310_detect.dylib")
    assert tuple(pack.masks()["770"]) == STANDARD
    archive = ROOT / "results/w4gatepack_1581_20261122/GENERATOR.json"
    assert tuple(read(archive)["masks"]["770"]) == STANDARD
    assert sum(STANDARD) == 770

    allocations = {}
    for root in ORDER:
        public = archived_packet(manifest, root)
        glyphs = public["ciphertext"]
        assert (public["n"], public["a"], public["law"], public["kind"]) == (29, 27, "W4", "plant")
        assert tuple(public["known_letter_masks"]["770"]) == STANDARD
        assert [list(row) for row in opening_lengths(glyphs)] == public["openings"]
        began = awake()
        allocation = allocate(glyphs, LENGTHS, STANDARD)
        assert sum(allocation["cuts"]) == 770
        allocations[root] = allocation | dict(allocation_seconds=round(awake() - began, 6))
    deposit("ALLOCATIONS", status="FROZEN", plan=pin(OUT / "PLAN.md"), allocations=allocations,
            packets={root: manifest["packets"][cell(root)] for root in ORDER})

    built, full_replays = {}, {}
    for root in ORDER:
        public, answer = (archived_packet(manifest, root, flag) for flag in (False, True))
        assert replay(solver_packet(public, answer["plaintext"]), answer, "W4") == 9
        full_replays[root] = 9
        for arm, cuts in zip(ARMS, (STANDARD, allocations[root]["cuts"]), strict=True):
            began = awake()
            crib = export_crib(answer["plaintext"], LENGTHS, cuts, 27)
            export_time = awake() - began
            _, record = prepare(f"{root}-{arm}", public, crib)
            built[f"{root}-{arm}"] = record | dict(crib_export_seconds=round(export_time, 6))

    label = cell("FI0")
    crib_spec = manifest["cribs"]["960"][label]
    crib_path = ROOT / f"generated/fg1605/rungs/960/cribs/{label}.json"
    crib = read(verify(crib_spec, crib_path))["crib"]
    public = archived_packet(manifest, "FI0")
    assert tuple(public["known_letter_masks"]["960"]) == tuple(CUTS[960])
    assert crib == export_crib(archived_packet(manifest, "FI0", True)["plaintext"], LENGTHS, CUTS[960], 27)
    packet_path, built["FI0-960"] = prepare("FI0-960", public, crib)
    seal = read(ARCHIVE / "SEAL_960.json")
    selection = seal["outputs"][label]
    selection_path = ROOT / f"generated/fg1605/outcomes/960-{label}-selection.json"
    past_prefix = read(ARCHIVE / f"RUN_960-{label}-prefix.json")["output"]
    previous_prefix_path = ROOT / f"generated/fg1605/outputs/960-{label}-prefix.json"
    old_packet_path = ROOT / f"generated/fg1605/inputs/960-{label}.json"
    old_cropped_path = old_packet_path.with_name(f"960-{label}-prefix.json")
    packet = read(packet_path)
    assert packet_path.read_bytes() == old_packet_path.read_bytes()
    assert (ROOT / built["FI0-960"]["prefix_packet"]["path"]).read_bytes() == old_cropped_path.read_bytes()
    prefix = read(verify(past_prefix, previous_prefix_path))["certificate"]
    certificate = read(verify(selection, selection_path))["certificate"]
    assert replay(prefix_packet(packet), prefix, "W4") == replay(packet, certificate, "W4") == 9
    assert {k: prefix[k] for k in ("q", "T")} == {k: certificate[k] for k in ("q", "T")}

    independent = toy()
    runs = {}
    runs["solver"], cases = watchdog.timed("remedy-toys", 600, "lg1603_toys.py")
    assert (runs["solver"]["status"], cases["cases"], cases["impossible"]) == ("PASS", 84, 34)
    runs["grader"], grader = watchdog.timed("grader-toy", 120, "lg1603_preflight.py", "toy")
    assert runs["grader"]["status"] == "PASS" and grader["text_queries"] == 64
    deposit("STAGE0", status="PASS", historical_pin_count=len(historical["files"]),
            native_solver=versions["native"], generator=manifest["generator"], shuffle_detector=pin(detector),
            standard_cut_archive=pin(archive), standard_cuts=STANDARD, input_builds=built,
            planted_replay_messages=full_replays, archived_replay=dict(messages=9, certificate=selection,
            prefix=past_prefix, crib=crib_spec, byte_identical_worker_inputs=True),
            independent_toy=independent,
            solver_toys={k: cases[k] for k in ("cases", "impossible", "keys", "endings", "seeds")},
            grader_toy_queries=grader["text_queries"], runs=runs)
    return allocations, built


def prefix_search(tag, cap, construction):
    check_clock()
    run, raw = watchdog.timed(f"{tag}-prefix", cap, "lg1603_prefix.py",
                              ROOT / construction["prefix_packet"]["path"])
    run |= dict(formula_build_seconds=raw.get("build_seconds"))
    return run, (run["output"] if raw.get("certificate") and run["status"] == "SAT" else None)


def ending_search(tag, root, cap, construction, retained, fixed=False):
    check_clock()
    initial = ROOT / retained["path"] if retained else "-"
    run, raw = watchdog.timed(tag, cap, "ca1613_end.py", ROOT / construction["packet"]["path"],
                              initial, watchdog.ASSETS, root[:2].lower(), "fixed" if fixed else "fallback")
    file = WORK / "outputs" / f"{tag}.build.json"
    run |= dict(formula_build_seconds=read(file)["build_seconds"] if file.exists() else None)
    return dict(run=run, raw_status=raw.get("status"), legal_endings=raw.get("endings_found", 0),
                c1_rule=raw.get("rule", "abstain"), fixed_key_legal=raw.get("seed_legal"),
                first_witness_seconds=raw.get("first_seconds")), raw


def grade(manifest, root, raw, cuts, construction):
    public = archived_packet(manifest, root)
    answer = archived_packet(manifest, root, True)
    public["known_letter_masks"][str(sum(cuts))] = cuts
    key = raw.get("certificate")
    if key is not None:
        assert replay(read(ROOT / construction["packet"]["path"]), key, "W4") == 9
    return grade_plant(public, answer, key, key["plaintext"] if key else None, sum(cuts))


def pilot(manifest, allocations, builds):
    begin("STAGE1")
    tag = "FI0-960"
    build = builds[tag]
    prefix_run, retained = prefix_search(tag, PILOT_PREFIX, build)
    ending, grade960 = None, None
    if retained:
        ending, raw = ending_search(tag, "FI0", PILOT_REPLAY, build, retained, fixed=True)
        grade960 = grade(manifest, "FI0", raw, CUTS[960], build)
        assert ending["legal_endings"] <= 1
    answer = archived_packet(manifest, "FI0", True)
    diagnostics = {}
    for arm in ARMS:
        packet = read(ROOT / builds[f"FI0-{arm}"]["packet"]["path"])
        planted_prefix = answer | {"plaintext": prefix_packet(packet)["crib"]}
        seed = key_hint(packet, planted_prefix)
        assert seed["plaintext"] == answer["plaintext"]
        diagnostics[arm] = dict(known=sum(map(len, planted_prefix["plaintext"])),
                                exact_chars=sum(map(len, seed["plaintext"])),
                                exact_messages=replay(packet, seed, "W4"))
    contrasted = [root for root, row in allocations.items()
                  if row["relocated"] >= 12 and row["extra_pairs"] >= 5]
    positive = bool(grade960 and grade960["passed"])
    passed = positive and len(contrasted) >= 3
    deposit("STAGE1", status="PASS" if passed else "PILOT_STOP",
            qualifying_960=positive, prefix_run=prefix_run, ending=ending, grade=grade960,
            same_planted_key_770=diagnostics, contrast_count=len(contrasted), contrast_roots=contrasted)
    return passed


def trial(manifest, allocations, builds):
    begin("STAGE2")
    order = [(root, arm) for i, root in enumerate(ORDER)
             for arm in (ARMS if i % 2 == 0 else ARMS[::-1])]
    deposit("TRIAL_FREEZE", status="FROZEN", plan=pin(OUT / "PLAN.md"),
            case_order=order, budgets=dict(prefix=PREFIX, ending=ENDING, shuffle=SHUFFLE),
            input_pins={f"{root}-{arm}": builds[f"{root}-{arm}"] for root, arm in order},
            code=[pin(ROOT / "scripts" / f"ca1613_{name}.py") for name in ("allocate", "run", "end")],
            allocation=pin(OUT / "ALLOCATIONS.json"), grader=pin(ROOT / "scripts/gp1581_grade.py"))
    cases = {}
    for root, arm in order:
        tag = f"{root}-{arm}"
        build = builds[tag]
        prefix_run, retained = prefix_search(tag, PREFIX, build)
        ending, _ = ending_search(tag, root, ENDING, build, retained)
        cases[tag] = dict(prefix_run=prefix_run, retained=retained, ending=ending)
        write(WORK / f"{tag}-outcome.json", cases[tag])
    deposit("TRIAL_SEARCH", status="SEARCHED", cases=cases)
    for root, arm in order:
        tag = f"{root}-{arm}"
        output = cases[tag]["ending"]["run"]["output"]
        raw = read(verify(output)) if output else {}
        cuts = STANDARD if arm == "standard" else allocations[root]["cuts"]
        cases[tag]["grade"] = grade(manifest, root, raw, cuts, builds[tag])
    gains = [root for root in ORDER if cases[f"{root}-new"]["grade"]["passed"]
             and not cases[f"{root}-standard"]["grade"]["passed"]]
    losses = [root for root in ORDER if cases[f"{root}-standard"]["grade"]["passed"]
              and not cases[f"{root}-new"]["grade"]["passed"]]
    deposit("STAGE2", status="GRADED", cases=cases, gains=gains, losses=losses,
            qualifying={arm: sum(cases[f"{root}-{arm}"]["grade"]["passed"] for root in ORDER) for arm in ARMS})
    return cases, gains, losses


def controls(manifest, allocations, builds, cases, gains, losses):
    begin("STAGE3")
    results = {}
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
        plant = archived_packet(manifest, root)
        cuts = allocations[root]["cuts"]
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
        parent = builds[f"{root}-new"]
        crib = read(ROOT / parent["packet"]["path"])["crib"]
        tag = f"{root}-new-shuffle"
        _, build = prepare(tag, shuffled, crib)
        assert (ROOT / build["prefix_packet"]["path"]).read_bytes() == (
            ROOT / parent["prefix_packet"]["path"]).read_bytes()
        setup_seconds = awake() - start
        prior = cases[f"{root}-new"]["retained"]
        ending, raw = ending_search(tag, root, SHUFFLE, build, prior)
        key = raw.get("witness")
        if key is not None:
            assert replay(read(ROOT / build["packet"]["path"]), key, "W4") == 9
        result = grade_null(shuffled, {"certificate": key}, ending["run"]["status"])
        results[root] = dict(ending=ending, grade=result, construction=build,
                             shuffle_setup_seconds=round(setup_seconds, 6), shuffle_seed=seed,
                             changes=changes, prefix_reused=prior)
    verdict = ("NULL_ALARM" if any(row["grade"]["outcome"] == "CERTIFICATE" for row in results.values())
               else "PASS" if len(gains) >= 2 and not losses and
               all(row["grade"]["silent"] for row in results.values()) else "NO_DEVELOPMENT_GAIN")
    deposit("STAGE3", status=verdict, controls=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resume-trial", action="store_true")
    args = parser.parse_args()
    for name in ("inputs", "outputs", "logs", "tmp", "cache"):
        (WORK / name).mkdir(exist_ok=True)
    watchdog.WORK = WORK
    watchdog.OUT = WORK
    watchdog.LIMIT = START["limit_seconds"]
    watchdog.RESERVE = 180
    if args.resume_trial:
        assert read(OUT / "STAGE1.json")["status"] == "PASS" and not (OUT / "STAGE2_START.json").exists()
    else:
        assert not (OUT / "STAGE0_START.json").exists()
        write(OUT / "START.json", START)
        write(WORK / "START.json", START | {"start_awake": START["awake_start"]})
    manifest = read(ARCHIVE / "STAGE1.json")
    assert manifest["status"] == "PASS"
    if args.resume_trial:
        allocations = read(OUT / "ALLOCATIONS.json")["allocations"]
        builds = read(OUT / "STAGE0.json")["input_builds"]
    else:
        allocations, builds = preflight(manifest)
        if not pilot(manifest, allocations, builds):
            return
    cases, gains, losses = trial(manifest, allocations, builds)
    controls(manifest, allocations, builds, cases, gains, losses)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        deposit("FAILURE", status="STOP", error_type=type(error).__name__, error=str(error))
        raise
