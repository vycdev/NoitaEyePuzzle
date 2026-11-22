"""Run the sealed synthetic cube experiment and write compact stage receipts."""
from math import ceil, inf
from pathlib import Path
from random import Random
from statistics import median
import sys

from cl1466_engine import load_case
from fs1576_cubes import (
    Cube, encode, frequency_order, moves_from_masks, root_masks, sample_large, single, split, type_parts,
)
from fs1576_formula import grade
from fs1576_runtime import OUT, PYTHON, ROOT, WORK, checkpoint, children, remaining, setup
from fs1576_worker import read_cube
from sc1409_replay_io import pin, read, text_hash, verify, write

FI_SEED = 15764302
TRANSFER_SEED = 15768304
CLOSEOUT = 210
EXPECTED = {"43-en": 5612333, "43-fi": 5275412, "83-en": 8228876}
WORKER = Path("scripts/fs1576_worker.py")
GUARDS = Path("results/guard38_1404_20261118/GUARD_THRESHOLDS.json")


def packet(label):
    return WORK / "inputs" / f"{label}.json"


def root_path(label):
    return packet(label).with_suffix(".root.json")


def answer(label):
    return WORK / "answers" / f"{label.removesuffix('-full')}.json"


def snapshot(label):
    return WORK / "runs" / f"{label}.json"


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_START", status="RUNNING")
    output = snapshot("toys")
    timing = children([("toys", 4, 110, lambda _: [
        PYTHON, "-B", "scripts/fs1576_toys.py", output])], 120)["toys"]
    assert timing["returncode"] == 0 and not timing["watchdog"], timing
    toy = read(output)
    assert toy["status"] == "PASS"
    files = [OUT / "PLAN.md", GUARDS,
             *sorted(Path("scripts").glob("fs1576_*.py")),
             *sorted((WORK / "frozen").glob("*.py"))]
    for name in ("pf1474_select", "lf1458_grade", "lr1434_score", "lb1394_common",
                 "rv1454_grade", "rd1572_toys", "mp1575_oracles"):
        files.append(Path("scripts") / f"{name}.py")
    checkpoint("STAGE1", status="FROZEN", files=[pin(p) for p in files],
               toy=toy, timing=timing, toy_snapshot=pin(output))


def frozen():
    stage = read(OUT / "STAGE1.json")
    assert stage["status"] == "FROZEN"
    stage0 = read(OUT / "STAGE0.json")
    for spec in [*stage["files"], *stage0["historical_sources"], *stage0["copied"]]:
        if not Path(spec["path"]).is_relative_to(WORK / "answers"):
            verify(spec)


def solver_job(label, mode, stem, cap, plan=None):
    memory = 5 if stem.startswith("83-") else 4
    return (label, memory, cap, lambda deadline: [
        PYTHON, "-B", WORKER, mode, packet(stem), root_path(stem), snapshot(label),
        cap, deadline - .35, plan or "-"])


def plan_pilot(stem, count, seed, seconds):
    case = load_case(packet(stem))
    root = read(root_path(stem))
    truth = read(answer(stem))
    order, frequencies = frequency_order(case)
    bank, letter = None, None
    for letter in (x for x in order if x not in case.moves):
        if case.n > 64:
            break
        bank = moves_from_masks(root_masks(case, root, letter))
        if len(bank) > 1:
            break
    assert letter is not None
    correct = encode(truth["T"][letter])
    selected = []

    def record(level, cube, root_count):
        selected.append(dict(level=level, cube=cube.receipt(), root_count=root_count,
                             contains_true=cube.contains(correct)))

    if bank is None:
        wrong = sample_large(case, root, letter, truth["T"][letter], count, seed)
        record("row", single(correct), None)
        for code in wrong:
            record("row", single(code), None)
    else:
        assert correct in bank
        rng = Random(seed)
        record("row", single(correct), 1)
        for code in rng.sample([code for code in bank if code != correct], count):
            record("row", single(code), 1)
        types = {part.cube.kind: part for part in type_parts(bank)}
        for kind in (0, 3, 4):
            record("type", Cube(kind), types[kind].size if kind in types else 0)
        first = [child for kind, part in types.items() if kind and part.size > 1
                 for child in split(bank, part)]
        first += [type(part)(Cube(kind, (bank[part.start][0],)), part.start, part.stop)
                  for kind, part in types.items() if kind and part.size == 1]
        actual = [part for part in first if part.cube.contains(correct)]
        assert len(actual) == bool(correct)
        others = [part for part in first if part not in actual]
        for part in actual + rng.sample(others, 10 - len(actual)):
            record("first", part.cube, part.size)
    return dict(stem=stem, letter=letter, frequency=frequencies[letter],
                root_rows=len(bank) if bank is not None else None,
                seed=seed, seconds=seconds, probes=selected)


def c1_grades(label, stem, raw, timing, truth=None):
    from lr1434_score import Model
    import pf1474_select as c1

    case = load_case(packet(stem))
    case.lm, case.source_model = (str(WORK / "assets" / Path(p).name)
                                  for p in (case.lm, case.source_model))
    c1.ASSETS = WORK / "assets"
    records = raw.get("certificates", [])
    model = Model(case) if records else None
    entries, certificates, hashes = [], [], set()
    for rank, record in enumerate(records, 1):
        witness = record["key"]
        physical = grade(case, witness)
        assert text_hash(witness["plaintext"]) == record["sha256"]
        assert record["found_cpu"] <= timing["cpu_budget"]
        flat = bytes(x for body in witness["plaintext"] for x in body)
        correct = None
        if truth is not None:
            correct = sum(x == y for x, y in zip(flat,
                          (x for body in truth["plaintext"] for x in body), strict=True))
        destination = OUT / f"CERT_{label}_{rank}.json"
        write(destination, dict(record, **physical, correct=correct))
        certificates.append(dict(file=pin(destination), correct=correct,
                                 cpu_seconds=record["found_cpu"],
                                 sha256=record["sha256"], exact_messages=physical["messages"]))
        if flat not in hashes:
            hashes.add(flat)
            entries.append(dict(rank=rank, flat=flat, witness=witness, sha256=record["sha256"],
                                old4=model.score(witness["plaintext"], 4),
                                S=model.score(witness["plaintext"], 5)))
    pool = c1.Pool(packet(stem), case, entries, {})
    picked, rule = c1.choose_c1(pool, c1.ranked(pool))
    return dict(certificates=certificates, first_cpu=certificates[0]["cpu_seconds"] if records else None,
                C1=rule, C1_pick=picked["sha256"] if picked else None,
                C1_correct=certificates[picked["rank"]-1]["correct"] if picked else None)


def result(label, stem, timing, truth=None):
    path = snapshot(label)
    raw = read(path) if path.is_file() else {}
    status = raw.get("status", "NO_SNAPSHOT")
    if timing["watchdog"]:
        status = timing["watchdog"].upper() + "_WATCHDOG"
    elif timing["returncode"]:
        status = "ERROR"
    if stem.endswith("-full") and raw:
        assert raw["initial_cnf"]["clauses"] == EXPECTED[stem.removesuffix("-full")]
    if status == "ERROR":
        print(Path(timing["log"]["path"]).read_text()[-4000:], flush=True)
    rendered = c1_grades(label, stem, raw, timing, truth)
    return dict(status=status, timing=timing, snapshot=pin(path) if raw else None,
                formula={k: raw[k] for k in ("initial_cnf", "final_cnf", "stats", "topology") if k in raw},
                rows=raw.get("rows", []), probes=raw.get("probes", []), **rendered)


def run_pilot(label, stem, wrong, seed, per_probe, wall, cpu):
    plan = plan_pilot(stem, wrong, seed, per_probe)
    plan_path = OUT / f"{label.upper()}_PROBES.json"
    write(plan_path, plan)
    plan_pin = pin(plan_path)
    timing = children([solver_job(label, "pilot", stem, cpu, plan_path)], wall)[label]
    verify(plan_pin)
    raw = result(label, stem, timing, read(answer(stem)))
    assert not any(row["contains_true"] and row["status"] == "UNSAT" for row in raw["probes"]), raw
    return dict(raw, plan=plan_pin, planned_count=len(plan["probes"]))


def stage2():
    frozen()
    checkpoint("STAGE2_START", status="RUNNING")
    pilot = run_pilot("fi43", "43-fi-full", 5, FI_SEED, 60, 1650, 1240)
    wrong = [row for row in pilot["probes"] if row["level"] == "row" and not row["contains_true"]]
    capped_median = median([row["cpu"] if row["status"] == "UNSAT" else inf for row in wrong]) if wrong else inf
    coarse = [row for row in pilot["probes"] if row["level"] != "row" and row["root_count"] > 0
              and not row["contains_true"] and row["status"] == "UNSAT"]
    passed = (pilot["status"] == "COMPLETE" and len(pilot["probes"]) == pilot["planned_count"]
              and len(wrong) == 5 and capped_median <= 30 and bool(coarse))
    policy = None
    if passed:
        full = sum(row["level"] == "first" for row in coarse) >= 2
        policy = dict(probe_cpu=max(15, min(60, ceil(2 * median(row["cpu"] for row in coarse)))),
                      prefix_depth=4 if full else 2, ordering="breadth" if full else "largest",
                      letter_weights=[40, 30, 20, 10])
    checkpoint("STAGE2", status="PASS" if passed else "SPLIT-SLOW",
               pilot=pilot, wrong_median_cpu=capped_median if capped_median < inf else None,
               wrong_coarse_refutations=len(coarse), derived_policy=policy)


def limits():
    """Reserve the stages in drop order using conservative CPU-to-awake margins."""
    available = remaining() - CLOSEOUT
    pair_cpu, null_cpu = 3600, 600
    pair_wall, null_wall, transfer_wall = 5250, 850, 820
    transfer = available >= pair_wall + null_wall + transfer_wall
    if available < pair_wall + null_wall:
        null_cpu, null_wall = 300, 460
    if available < pair_wall + null_wall:
        pair_cpu, pair_wall = 2400, 3500
    assert available >= pair_wall + null_wall, "Awake limit cannot fit the minimum paired arm and null"
    return dict(pair_cpu=pair_cpu, pair_wall=pair_wall, null_cpu=null_cpu, null_wall=null_wall,
                transfer_reserved=transfer)


def stage3():
    frozen()
    fi = read(OUT / "STAGE2.json")
    if fi["status"] != "PASS":
        checkpoint("STAGE3", status="SKIPPED", reason="Finnish pilot did not meet the frozen pass rule")
        return
    try:
        policy = dict(fi["derived_policy"], **limits())
    except AssertionError as exc:
        checkpoint("STAGE3", status="SKIPPED", reason=str(exc))
        return
    config = OUT / "ENGLISH_FREEZE.json"
    write(config, policy)
    config_pin = pin(config)
    checkpoint("STAGE3_START", status="FROZEN", settings=config_pin, protocol=pin(OUT / "PLAN.md"))
    pairs = [solver_job(mode, mode, "43-en-full", policy["pair_cpu"], config if mode == "decoder" else None)
             for mode in ("decoder", "baseline")]
    timing = children(pairs, policy["pair_wall"])
    sealed = {label: pin(snapshot(label)) if snapshot(label).is_file() else None for label in timing}
    checkpoint("STAGE3_SEAL", status="OUTPUTS_SEALED", outputs=sealed, timing=timing)
    verify(config_pin)
    truth = read(answer("43-en-full"))
    pair = {label: result(label, "43-en-full", value, truth) for label, value in timing.items()}
    for spec in sealed.values():
        if spec:
            verify(spec)
    decoder = pair["decoder"]
    rejected = [row for row in decoder["probes"] if row["status"] == "UNSAT"]
    bad = [row for row in rejected if read_cube(row["cube"]).contains(encode(truth["T"][row["letter"]]))]
    for row in decoder["rows"]:
        code = encode(truth["T"][row["letter"]]).hex()
        row["fixed_true"] = row["fixed"] == code if row["fixed"] is not None else None
        row["removed_fraction"] = (row["start"] - row["surviving"]) / row["start"]
        if row["fixed_true"] is False:
            bad.append(row)
    if bad:
        checkpoint("STAGE3", status="SOUNDNESS_BUG", errors=bad, pair=pair)
        return
    write(OUT / "DOMAIN_COUNTS.json", decoder["rows"])
    checkpoint("STAGE3_PAIR", status="GRADED", pair=pair, refutations_verified=len(rejected))
    checkpoint("STAGE3_NULL_START", status="RUNNING")
    null_timing = children([solver_job("null", "decoder", "43-en-null", policy["null_cpu"], config)],
                           policy["null_wall"])["null"]
    null = result("null", "43-en-null", null_timing)
    a, b = (pair[label]["first_cpu"] for label in ("decoder", "baseline"))
    if null["certificates"]:
        verdict = "NULL-CERTIFICATE"
    elif a is not None and b is None:
        verdict = "SPLIT-43"
    elif a is not None and b is not None and a < b:
        verdict = "SPLIT-FAST"
    elif a is None and b is None and any(r["removed_fraction"] >= .99 or r["fixed_true"]
                                         for r in decoder["rows"]):
        verdict = "SPLIT-NARROW"
    else:
        verdict = "SPLIT-NONE"
    checkpoint("STAGE3", status=verdict, pair_receipt=pin(OUT / "STAGE3_PAIR.json"),
               null=null, transfer_reserved=policy["transfer_reserved"])


def stage4():
    frozen()
    stage = read(OUT / "STAGE3.json")
    if stage["status"] == "SOUNDNESS_BUG":
        checkpoint("STAGE4", status="SKIPPED", reason="Soundness stop")
        return
    if not stage.get("transfer_reserved", True) or remaining() < 820 + CLOSEOUT:
        checkpoint("STAGE4", status="SKIPPED", reason="Awake limit, first drop")
        return
    checkpoint("STAGE4_START", status="RUNNING")
    pilot = run_pilot("en83", "83-en-full", 3, TRANSFER_SEED, 120, 820, 595)
    checkpoint("STAGE4", status=pilot["status"], pilot=pilot)


if __name__ == "__main__":
    setup()
    stages = {1: stage1, 2: stage2, 3: stage3, 4: stage4}
    for arg in sys.argv[1:]:
        number = int(arg)
        try:
            stages[number]()
        except Exception as exc:
            checkpoint(f"STAGE{number}_ERROR", status="ERROR", reason=str(exc)[-4000:])
            raise
