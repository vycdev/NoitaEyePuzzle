"""Run the pinned PROOFSEL puzzle pipeline on opened 3/8 practice packets."""
import argparse
from contextlib import contextmanager
from pathlib import Path
from random import Random
import os
import shutil

import pf1474_common as control

ROOT = control.ROOT
WORK = ROOT / "generated/f38_1477"
OUT = ROOT / "results/frontier38_1477_20261119"
PARENT = control.OUT
PARENT_REV = "7ce56a214"
PARENT_FREEZE_REV = "aa55a3453"
control.WORK, control.OUT, control.START = WORK, OUT, OUT / "START.json"
for name in ("TMPDIR", "TMP", "TEMP"):
    os.environ[name] = str(WORK / "tmp")
os.environ["XDG_CACHE_HOME"] = str(WORK / "cache")
os.environ["CLANG_MODULE_CACHE_PATH"] = str(WORK / "cache/clang")

from pf1474_common import (ASSETS, FRONT_CAP, LANE3, PROOF_CAP, PYTHON, awake,
                           checkpoint, children, clean, committed, digest, git,
                           job, load, pin, remaining, supervise, utc, verify_key,
                           verify_pin, write)
from pf1474_select import (attach, choose_c1, frontier_pool, native_case, ranked,
                           save_case, select_proved)
from fg1389_run import match_null, model_source
from fg1412_sources import serialize
import lb1394_common
from lb1394_common import FLOOR, LENGTHS, PREFIXES as PREFIXES_716, READERS, parse_packet
from fg1438_runtime import PREFIXES
from lf1458_family import make_context
import lf1458_run
from pf1474_archives import json_hash
from pt1436_gate import unpack

FG_ARCHIVE = LANE3 / "generated/fg1438"
FG_ROWS = LANE3 / "results/freshgate38_1438_20261118"
DEV_ROWS = ROOT / "results/pass716to38_1436_20261118"
FE = ROOT / "results/frontentry_1469_20261119"
PLANTS = ("en0", "en1", "fi0", "fi1")
DEV = ("EN_a", "EN_c", "en1", "fi0")
SEED = 1_477_004_000
CLOSEOUT = 480


def setup():
    OUT.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / ".gitignore").write_text("*\n")
    if not control.START.exists():
        write(control.START, dict(utc=utc(), awake_clock=awake(), clock="CLOCK_UPTIME_RAW",
                                  limit_seconds=12600, free_bytes=shutil.disk_usage(ROOT).free))
    control.setup()


def verify_at(spec, path=None):
    verified = verify_pin(spec, path)
    return ROOT / verified["path"]


def pins():
    for name in ("STAGE3.json", "PANEL_INPUTS.json", "PANEL_OUTPUTS.json", "PANEL_PLAN.json", "PINS.json"):
        assert committed(PARENT / name, PARENT_REV), name
    assert committed(PARENT / "FREEZE.json", PARENT_FREEZE_REV)
    freeze = load(PARENT / "FREEZE.json")
    for spec in [*freeze["implementation"], *freeze["scoring"], freeze["guards"]]:
        verify_at(spec)
    historical = load(PARENT / "PINS.json")
    for name in ("frontier", "root_export", "root_source"):
        verify_at(historical[name])
    data = dict(parent=git("rev-parse", PARENT_REV).decode().strip(),
                selector=git("rev-parse", PARENT_FREEZE_REV).decode().strip(),
                frontier=historical["frontier"], root_export=historical["root_export"],
                root_source=historical["root_source"], freeze=pin(PARENT / "FREEZE.json"),
                stage0_dev=pin(DEV_ROWS / "STAGE0_PRACTICE.json"))
    write(OUT / "PINS.json", data)
    return data


@contextmanager
def framing(prefixes=PREFIXES):
    # Use the historical 1438 framing adapter's prefix values only while
    # reading or preparing packets. Both frozen selectors stay unchanged.
    saved = lb1394_common.PREFIXES
    lb1394_common.PREFIXES = prefixes
    try:
        yield
    finally:
        lb1394_common.PREFIXES = saved


def source_packet(raw, language):
    # Copy only puzzle givens from the opened source file.
    return dict(ciphertext=[list(row) for row in raw["ciphertext"]],
                crib=[[None if x is None or x < 0 else x for x in row] for row in raw["crib"]],
                language=language, readers=list(READERS))


def parent_sources(group, case):
    if group == "opened":
        spec = next(row for row in load(FG_ROWS / "SEALED_INPUTS.json")["rows"] if row["case"] == case)
        source = verify_at(spec["input"], FG_ARCHIVE / "launch_tree" / spec["input"]["path"])
        with framing():
            packet = source_packet(parse_packet(source), spec["language"])
        return packet, pin(source), (spec["answer"], FG_ARCHIVE / spec["answer"]["path"])
    spec = load(DEV_ROWS / "STAGE0_PRACTICE.json")["cases"][case]
    source = verify_at(spec["source"])
    return source_packet(load(source), spec["language"]), pin(source), (spec["witness"], None)


def frame(tag, packet, base, seed):
    packets = base / "packets"
    packets.mkdir(parents=True, exist_ok=True)
    intake = base / "solver" / tag
    infile = packets / f"{tag}.txt"
    with framing():
        serialize(infile, packet, seed)
        lf1458_run.PACKETS, lf1458_run.ASSETS = packets, ASSETS
        native, sites = lf1458_run.runtime(tag, packet["readers"], FRONT_CAP, intake)
        case = native_case(infile, packet["readers"])
    actual = unpack(native)
    expected = [[-1 if x is None else x for x in row] for row in packet["crib"]]
    assert actual["crib"] == expected and actual["ciphertext"] == packet["ciphertext"]
    assert case.crib == packet["crib"] and case.ciphertext == packet["ciphertext"]
    assert all(len(row) == length for row, length in zip(case.crib, LENGTHS, strict=True))
    positions = [[i for i, x in enumerate(row) if x is not None] for row in case.crib]
    assert positions == [list(range(n)) for n in PREFIXES]
    assert list(map(int, sites.read_text().split())) == list(packet["readers"])
    clause = intake / "clause.json"
    save_case(case, clause)
    return dict(input=pin(infile), native=pin(native), readers=pin(sites), clause=pin(clause),
                reader_coordinates=packet["readers"], known=sum(map(len, positions)),
                known_positions=positions, search_seed=seed)


def frontier_job(tag, row, base, cap=FRONT_CAP + 3):
    frontier = verify_at(load(OUT / "PINS.json")["frontier"])
    directory = base / "solver" / tag / "frontier"
    native = directory / "native.json"
    return job(directory, cap, [frontier, verify_at(row["native"]), native,
                                "--reader-layout", verify_at(row["readers"]), "--entry"]), native


def replay_en1(replay_base):
    files = load(PARENT / "PANEL_INPUTS.json")["cases"]["en1"]
    old = load(PARENT / "PANEL_OUTPUTS.json")["cases"]["en1"]
    old_decision = old["decision"]
    for spec in old["streams"]:
        verify_at(spec)
    for key in ("input", "native", "readers", "clause"):
        verify_at(files[key])
    task, output = frontier_job("en1", files, replay_base)
    receipt = yield task
    clean(receipt)
    old_streams = {Path(item["path"]).name: item for item in old["streams"]}
    witness_stream = output.with_suffix(".json.alltexts.jsonl")
    assert pin(witness_stream)["sha256"] == old_streams[witness_stream.name]["sha256"]
    decision, pool = yield from decide_one(files, output, receipt, PREFIXES_716)
    assert decision["C1"] == old_decision["C1"] and decision["count"] == old_decision["count"]
    for field in ("C1_pick", "C1_P_pick"):
        assert decision[field]["text_sha256"] == old_decision[field]["text_sha256"]
        assert decision[field]["witness"]["sha256"] == old_decision[field]["witness"]["sha256"]

    plan = load(PARENT / "PANEL_PLAN.json")
    row = next(item for item in plan["cases"] if item["case"] == "en1")
    book = verify_at(row["book"]["body"]).read_text()
    plaintext, offsets = model_source(plan["framing"])["source"](book, files["source"]["seed"])
    assert offsets == files["source"]["offsets"]
    key, _ = make_context(files["reader_coordinates"])["keygen"](row["key_seed"], 29)
    truth = dict(key, plaintext=plaintext, readers=files["reader_coordinates"])
    assert json_hash(truth) == files["answer_sha256"]
    grade = grade_pick(decision["C1_P_pick"], pool.case, verify_key(pool.case, truth))
    assert grade["correct"] == 1027
    return dict(C1=decision["C1"], certificates=decision["count"], grade=grade,
                identical_witness_stream=pin(witness_stream), child=receipt)


def replay_fi0_and_crib(replay_base):
    old = load(PARENT / "PILOT_1469_FI0.json")["case"]["full"]
    packet = verify_at(old["source"]["packet"])
    native = verify_at(old["source"]["native"])
    for spec in old["source"]["files"]:
        verify_at(spec)
    inputs = next(item for item in load(FE / "PANEL_INPUTS.json")["rows"] if item["case"] == "fi0")
    sites = list(map(int, verify_at(inputs["readers"]).read_text().split()))
    case = native_case(verify_at(inputs["packet"]), sites)
    pool = frontier_pool(packet, case, native, None)
    result = yield from select_proved(pool, replay_base / "proof_fi0", require_abstention=True)
    assert result["status"] == old["status"] == "PROVED" and result["attempts"][0]["status"] == "UNSAT"
    truth_path = ROOT / "generated/fe1469/panel/evaluator/fi0.json"
    assert pin(truth_path)["sha256"] == inputs["answer_sha256"]
    grade = grade_pick(result["C1_P_pick"], case, verify_key(case, load(truth_path)))
    assert grade["correct"] == 1027 and grade["text_sha256"] == old["C1_P_pick"]["text_sha256"]

    packet, origin, _ = parent_sources("dev", "EN_a")
    framed = frame("dev_EN_a", packet, replay_base, SEED + 4)
    infile = verify_at(framed["native"])
    # One expansion checks the native reader without spending this plant's run.
    lines = infile.read_text().splitlines()
    tracker, limit, style = lines[-1].split()
    assert (tracker, limit, style) == ("-", "0", "frequent")
    lines[-1] = "- 1 frequent"
    probe = infile.with_name("smoke_input.txt")
    probe.write_text("\n".join(lines) + "\n")
    task, output = frontier_job("dev_EN_a", dict(framed, native=pin(probe)), replay_base, 90)
    child = yield task
    clean(child)
    raw = load(output)
    assert raw["root_complete"] and raw["root_consistent"] and raw["expanded"] == 1, raw
    return dict(proof=result, grade=grade,
                crib=dict(plant=origin, input=pin(probe), known=framed["known"],
                          positions=framed["known_positions"], child=child, native_status=raw["status"]))


def stage0():
    checkpoint("STAGE0_START", status="RUNNING")
    try:
        data = pins()
        replay_base = WORK / "replay_checked"
        en1, fi0 = supervise(replay_en1(replay_base), replay_fi0_and_crib(replay_base))
    except Exception as exc:
        checkpoint("STAGE0", status="STOP", error=repr(exc))
        raise
    checkpoint("STAGE0", status="PASS", pins=data, replay_1474_en1=en1, replay_1469_fi0=fi0)


def prepare_pool(row, native, receipt, prefixes=PREFIXES):
    with framing(prefixes):
        case = native_case(verify_at(row["input"]), row["reader_coordinates"])
    pool = frontier_pool(verify_at(row["clause"]), case, native, receipt["watchdog"])
    ordered = ranked(pool)
    selected, _ = choose_c1(pool, ordered)
    if selected is None:
        for candidate in ordered[:3]:
            far = next((r for r in pool.entries if sum(x != y for x, y in
                       zip(r["flat"], candidate["flat"], strict=True)) > 20), None)
            if far:
                attach(pool, [far])
    return pool


def decide_one(row, native, receipt, prefixes=PREFIXES):
    pool = prepare_pool(row, native, receipt, prefixes)
    decision = yield from select_proved(pool, native.parent.parent / "decision")
    return decision, pool


def grade_pick(pick, case, truth):
    if pick is None:
        return None
    flat = verify_key(case, load(verify_at(pick["witness"])))
    assert digest(flat) == pick["text_sha256"]
    residuals = None if truth is None else [i for i, (a, b) in
                                           enumerate(zip(flat, truth, strict=True)) if a != b]
    return dict(correct=None if residuals is None else 1027-len(residuals),
                exact_messages=9, residuals=residuals,
                residuals_certified=None if residuals is None else len(residuals),
                text_sha256=pick["text_sha256"])



def configs(base):
    cases = {}
    evaluator = {}
    parents = {}
    for group, roster in (("opened", PLANTS), ("dev", DEV)):
        for name in roster:
            tag = f"{group}_{name}"
            packet, source, answer = parent_sources(group, name)
            cases[tag] = dict(frame(tag, packet, base, SEED + len(cases)), source=source)
            evaluator[tag] = answer
            parents[tag] = packet
    for i, lang in enumerate(("en", "fi")):
        parent = f"opened_{lang}0"
        tag = f"null_{lang}"
        seed = 1_477_005_000 + i
        null, attempts = matched_shuffle(parents[parent], seed)
        cases[tag] = dict(frame(tag, null, base, SEED + len(cases)), shuffle_seed=seed,
                          parent=parent, shuffle_attempts=attempts)
        evaluator[tag] = None
    return cases, evaluator


def matched_shuffle(parent, seed):
    null, attempts = match_null(parent, seed)
    rng = Random(seed)
    assert null["crib"] == parent["crib"] and null["readers"] == parent["readers"]
    for original, actual, n, tries in zip(parent["ciphertext"], null["ciphertext"],
                                          PREFIXES, attempts, strict=True):
        suffix = original[n:]
        idx = list(range(len(suffix)))
        for trial in range(1, tries + 1):
            for i in range(len(idx) - 1, 0, -1):
                j = rng.randrange(i + 1)
                idx[i], idx[j] = idx[j], idx[i]
            drawn = [suffix[i] for i in idx]
            legal = (drawn != suffix and drawn[0] != original[n - 1] and
                     all(x != y for x, y in zip(drawn, drawn[1:])))
            assert legal == (trial == tries)
        assert actual == original[:n] + drawn and sorted(drawn) == sorted(suffix)
    return null, attempts


def solve_batch(tags, cases, base):
    tasks = {tag: frontier_job(tag, cases[tag], base) for tag in tags}
    pending = [task for task, _ in tasks.values() if not (task.directory / "child.json").exists()]
    if pending:
        children(*pending)
    reports = {}
    for tag, (task, output) in tasks.items():
        reports[tag] = (load(task.directory / "child.json"), output)
        assert reports[tag][0]["returncode"] == 0 or reports[tag][0]["watchdog"]
    # Prepare and verify any pool witnesses before either proof child starts.
    pools = {tag: prepare_pool(cases[tag], native, report)
             for tag, (report, native) in reports.items()}
    chosen = supervise(*(select_proved(pools[tag], native.parent.parent / "decision")
                         for tag, (_, native) in reports.items()))
    sealed = {}
    for (tag, (report, native)), decision in zip(reports.items(), chosen, strict=True):
        raw = load(native) if native.exists() else {}
        sealed[tag] = dict(decision=decision, child=report,
                           decision_file=pin(native.parent.parent / "decision/decision.json"),
                           native={key: raw.get(key) for key in (
                               "status", "elapsed_seconds", "expanded", "beam_pruned", "distinct_texts")},
                           streams=[pin(path) for path in sorted(native.parent.glob("native.json*"))],
                           readable_pool=sum(row["old4"] >= FLOOR for row in pools[tag].entries))
    return sealed, pools


def grade_case(sealed, pool, planted_key):
    verify_at(sealed["decision_file"])
    for spec in sealed["streams"]:
        verify_at(spec)
    truth = None if planted_key is None else verify_key(pool.case, planted_key)
    decision = sealed["decision"]
    result = dict(certificates=decision["count"], native=sealed["native"],
                  watchdog=sealed["child"]["watchdog"], readable_pool=sealed["readable_pool"],
                  C1_rule=decision["C1"], C1_P_status=decision["status"],
                  proof_attempts=decision["attempts"], planted_exact_messages=9 if truth else None,
                  C1=grade_pick(decision["C1_pick"], pool.case, truth),
                  C1_P=grade_pick(decision["C1_P_pick"], pool.case, truth))
    if decision["status"] == "PROVED" and truth is not None:
        assert result["C1_P"]["correct"] >= 1007
    result["best_correct"] = result["best_distance"] = None
    if truth is not None and pool.entries:
        best = min(pool.entries, key=lambda row: sum(x != y for x, y in zip(row["flat"], truth, strict=True)))
        attach(pool, [best])
        distance = sum(x != y for x, y in zip(verify_key(pool.case, best["witness"]), truth, strict=True))
        result.update(best_correct=1027-distance, best_distance=distance,
                      best_legal_sha256=best["text_sha256"])
    return result


def historical():
    step1448 = FG_ROWS / "JOB_GRADE.json"
    step1453 = ROOT / "results/clausefresh_1453_20261119/STAGE3.json"
    step1462 = ROOT / "results/repairguide_1462_20261119/STAGE0.json"
    old, union, dev = (load(path)["cases"] for path in (step1448, step1453, step1462))
    compared = {}
    for case in PLANTS:
        entry = union[case]["union"]
        compared[f"opened_{case}"] = dict(step1448=old[case][-1],
                                         step1453=dict(best=entry["best_correct"],
                                                       C1=entry["c1"] and entry["c1"]["correct"]))
    for case in DEV:
        tag = f"dev_{case}"
        compared[tag] = dict(step1448=None, step1453=None, step1462=dev[tag])
    return compared, [pin(path) for path in (step1448, step1453, step1462)]


def passes(result, field="C1_P"):
    return bool(result[field] and (result[field]["correct"] or 0) >= 1007)


def silent(result):
    return result["C1_P"] is None and result["readable_pool"] == 0


def stage1():
    assert load(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_START", status="RUNNING")
    from f38_1477_toys import run_toys
    run_toys()

    base = WORK / "opened"
    cases, evaluator = configs(base)
    write(OUT / "OPENED_INTAKE.json", cases)
    write(OUT / "OPENED_PROTOCOL.json", dict(
        parent=load(OUT / "PINS.json"), driver=pin(Path(__file__)),
        toys=pin(ROOT / "scripts/f38_1477_toys.py"), law="L1249", cards=29,
        reader_coordinates=READERS, known=385, fraction="3/8", prefixes=PREFIXES,
        frontier_seconds=FRONT_CAP, proof_seconds=PROOF_CAP, maximum_proofs=3,
        proof_root_seconds=90, maximum_workers=2, rss_bytes=4<<30, disk_floor_bytes=6<<30,
        minimum_correct=1007, exact_messages=9, required_per_set=3, denominator_per_set=4,
        required_silent_nulls=2, null_pool_readability_floor=FLOOR,
        compare_answers_after_decision_write=True))
    compared, prior = historical()
    # Prioritize the four opened plants, the first two devs and one null.
    batches = [
        ("opened_en0", "opened_fi0"), ("opened_en1", "opened_fi1"),
        ("dev_EN_a", "dev_EN_c"), ("null_en", "null_fi"), ("dev_en1", "dev_fi0"),
    ]
    optional = {"dev_en1", "dev_fi0", "null_fi"}
    graded, dropped = {}, []
    for i, batch in enumerate(batches, 1):
        tags = []
        for tag in batch:
            if tag in optional and remaining() < FRONT_CAP + 3 + 90 + 3*PROOF_CAP + CLOSEOUT:
                dropped.append(tag)
            else:
                tags.append(tag)
        if not tags:
            continue
        checkpoint(f"BATCH_{i}_START", status="RUNNING", cases=tags)
        sealed, pools = solve_batch(tags, cases, base)
        checkpoint(f"BATCH_{i}_SEAL", status="DECISIONS_WRITTEN", cases=sealed)
        for tag in tags:
            truth_spec = evaluator[tag]
            truth = load(verify_at(*truth_spec)) if truth_spec else None
            result = grade_case(sealed[tag], pools[tag], truth)
            result.update(history=compared.get(tag), answer_source=truth_spec and truth_spec[0])
            graded[tag] = result
        checkpoint(f"BATCH_{i}_GRADE", status="GRADED", cases={tag: graded[tag] for tag in tags})
    counts = {group: {field: sum(passes(row, field) for tag, row in graded.items()
                                 if tag.startswith(group + "_")) for field in ("C1", "C1_P")}
              for group in ("opened", "dev")}
    completed_nulls = {tag: silent(row) for tag, row in graded.items() if tag.startswith("null_")}
    admitted = (all(row["C1_P"] >= 3 for row in counts.values()) and
                len(completed_nulls) == 2 and all(completed_nulls.values()))
    checkpoint("STAGE1", status="PASS" if admitted else "FAIL", cases=graded, counts=counts,
               nulls=completed_nulls, dropped=dropped, prior_comparisons=prior)


def pool_far(pool):
    import numpy as np

    if len(pool.entries) < 2:
        return None
    texts = np.array([np.frombuffer(row["flat"], dtype=np.uint8) for row in pool.entries])
    distances = np.count_nonzero(texts != texts[0], axis=1)
    ordered = np.argsort(-distances, kind="stable")
    for offset, i in enumerate(ordered):
        if remaining() < CLOSEOUT:
            raise TimeoutError("Closeout reserve reached during finite pool comparison")
        indices = ordered[offset+1:]
        indices = indices[distances[i] + distances[indices] > 20]
        for start in range(0, len(indices), 512):
            batch = indices[start:start+512]
            differences = np.count_nonzero(texts[batch] != texts[i], axis=1)
            found = np.flatnonzero(differences > 20)
            if len(found):
                k = found[0]
                left, right = pool.entries[i], pool.entries[batch[k]]
                attach(pool, [left, right])
                return dict(distance=int(differences[k]),
                            left_sha256=left["text_sha256"], right_sha256=right["text_sha256"])
    return None


def diagnose():
    stage = load(OUT / "STAGE1.json")
    assert stage["status"] == "FAIL"
    checkpoint("STAGE2_DIAGNOSIS_START", status="RUNNING")
    cases = load(OUT / "OPENED_INTAKE.json")
    diagnoses = {}
    for tag, row in stage["cases"].items():
        if tag.startswith("null_") or passes(row):
            continue
        if not row["certificates"]:
            diagnoses[tag] = dict(link="SEARCH_EMPTY", certificates=0)
            continue
        witness = next((a for a in row["proof_attempts"] if a["status"] in ("SAT", "SAT_POOL")), None)
        checked = False
        if witness is None:
            spec = cases[tag]
            with framing():
                case = native_case(verify_at(spec["input"]), spec["reader_coordinates"])
            native = WORK / f"opened/solver/{tag}/frontier/native.json"
            pool = frontier_pool(verify_at(spec["clause"]), case, native, row["watchdog"])
            try:
                witness = pool_far(pool)
                checked = True
            except TimeoutError:
                pass
        if witness is not None:
            link = "AMBIGUITY"
        elif row["C1_P"] is not None:
            link = "SELECTOR_RETURN_BELOW_TARGET"
        elif checked:
            link = "SELECTOR_ABSTENTION_COMPACT_POOL"
        else:
            link = "POOL_DIAMETER_UNRESOLVED"
        diagnoses[tag] = dict(link=link, certificates=row["certificates"], far=witness,
                              best_correct=row["best_correct"],
                              near_text_in_pool=row["best_correct"] >= 1007,
                              global_call=row["C1_P_status"])
    checkpoint("STAGE2_DIAGNOSIS", status="COMPLETE", fresh_panel="HELD_BY_OPENED_GATE",
               cases=diagnoses, omitted=stage["dropped"])

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("preflight", "opened", "diagnose"))
    args = parser.parse_args()
    setup()
    if args.stage == "preflight":
        stage0()
    elif args.stage == "opened":
        stage1()
    else:
        diagnose()


if __name__ == "__main__":
    main()
