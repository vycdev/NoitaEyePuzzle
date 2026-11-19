"""Frozen 29-card Noita practice benchmark with hidden-letter equalities."""
import argparse
from datetime import datetime, timezone
import shutil
from pathlib import Path

from et1445_build import DEPENDENCIES, compile_argv
from et1445_check import toys
from et1445_inputs import (FRACTIONS, GEOMETRY, WINDOWS, geometry, packet as make_packet,
                           partition, plant, prefixes, spread, tie_file, ties_hold, window_edges)
from lb1394_common import FLOOR, GIB, ROOT, awake, load, pin, rows, select_r2, utc, verify_pin, write
from pt1436_gate import need, physical, unpack
import pt1436_watch as watch

WORK = ROOT / "generated/et1445"
OUT = ROOT / "results/eyeties_1445_20261119"
PARENT = ROOT / "generated/nc1393"
HISTORY = ROOT / "generated/pt1436"
PRACTICE = ROOT / "generated/gf1430/inputs"
OLD = ROOT / "results/pass716to38_1436_20261118"
AGES = ROOT / "results/agesched_1441_20261119"
CASES = ("EN_a", "EN_c", "en1", "fi0")
NULL = "gate_null"
WIDTH = 3911
PILOT_CAP, PANEL_CAP = 600, 900
WRAP = 18
MIN_CORRECT = 1007
PLAN = OUT / "PROTOCOL.json"
BINARY = WORK / "fast"

watch.WORK, watch.OUT = WORK, OUT


def setup():
    for path in (OUT, *(WORK / p for p in ("tmp", "cache", "inputs", "runs"))):
        path.mkdir(parents=True, exist_ok=True)
    if not (OUT / "START.json").exists():
        first = datetime.now(timezone.utc)
        write(OUT / "START.json", dict(utc=first.isoformat(), start_awake=awake(),
              first_free_bytes=shutil.disk_usage(ROOT).free,
              hard_seconds=watch.HARD, workers=2, solver_rss=4 * GIB, launch_disk=6 * GIB))
    watch.setup()


def native(tag):
    return WORK / "runs" / f"{tag}.json"


def stream(tag, suffix):
    return Path(f"{native(tag)}.{suffix}")


def verified(spec):
    path = ROOT / spec["path"]
    verify_pin(spec, path)
    return path


def stage0():
    watch.checkpoint("STAGE0_BEGIN")
    protocol = OLD / "PROTOCOL.json"
    pins = load(AGES / "STAGE0_PINS.json")["pins"]
    for spec in pins:
        verified(spec)
    build = load(AGES / "BUILD.json")
    for spec in [*build["parent"], *build["artifacts"], build["parent_receipt"]]:
        verified(spec)
    plan = load(protocol)
    for tag in CASES:
        for field in ("source", "witness"):
            verified(plan["cases"][tag][field])
    watch.checkpoint("STAGE0_PINS", pins=pins, build=build["parent"] + build["artifacts"],
                     protocols=[pin(protocol), pin(AGES / "PROTOCOL.json")],
                     c1=plan["selector"], practice={tag: plan["cases"][tag] for tag in CASES})
    tag = "replay_fi0"
    packet = HISTORY / "inputs/gate_replay.txt"
    timing = watch.children([(tag, [PARENT / "fast", packet, native(tag)], 2118)])[tag]
    need(not timing.get("watchdog") and timing.get("returncode") == 0, "Finnish replay child incomplete")
    cutoff = 1200
    metadata = [row for row in rows(stream(tag, "certificates.jsonl")) if row["seconds"] <= cutoff]
    top = sorted(metadata, key=lambda row: (-row["S"], row["rank"]))[:20]
    retained = {row["rank"]: row["witness"] for row in rows(stream(tag, "texts.jsonl"))}
    case = unpack(packet)
    chosen = select_r2([(row, physical(retained[row["rank"]], case)) for row in top])
    expected = load(OLD / "STAGE0_REPLAY.json")["detail"]
    need(chosen is not None and chosen["rank"] == expected["selected_rank"], "Finnish R2 replay differs")
    witness = WORK / "runs/replay_fi0.selected.json"
    write(witness, retained[chosen["rank"]])
    verify_pin(expected["certificate"], witness)
    expected_native = load(HISTORY / "runs/gate_replay.json")
    summary = load(native(tag))
    for field in ("status", "expanded", "enqueued", "distinct_texts", "frontier_cap"):
        need(summary[field] == expected_native[field], f"Finnish replay differs at {field}")
    watch.checkpoint("STAGE0", status="PASS", exact=1027, same_witness_bytes=True,
                     input=pin(packet), native=pin(native(tag)), selected=pin(witness),
                     cutoff=cutoff, certificates=len(metadata), timing=timing)


def require_phase(name):
    need(load(OUT / f"{name}.json")["status"] == "PASS", f"{name} did not pass")
    need(watch.elapsed() < watch.HARD - watch.CLOSEOUT, "Measured awake budget exhausted")


def run_call(tag, inp, seconds, *, binary=BINARY, fixed=True, ties=None):
    flags = ["--fixed-frontier"] if fixed else []
    if ties:
        flags.extend(["--ties", ties])
    return tag, [binary, inp, native(tag), *flags], seconds + WRAP


def endpoint(tag, timing):
    need(timing.get("returncode") == 0 and not timing.get("watchdog"), f"{tag} child incomplete")
    result = load(native(tag))
    need(result["status"] in {"ALL", "UNSAT", "BEAM_EXHAUSTED", "CAPPED", "NODE_LIMIT", "SAT"},
         f"{tag} incomplete native endpoint")
    return result


def input_for(tag, case, key, rung, arm, cap, classes, *, pinned=False, node_limit=0):
    limits = prefixes(rung)
    if key is None:
        known = [[x if t < limits[b] else -1 for t, x in enumerate(row)]
                 for b, row in enumerate(case["crib"])]
        need(all(all(x >= 0 for x in row[:limit]) for row, limit in zip(known, limits, strict=True)),
             "The saved null has insufficient prefix letters")
    else:
        known = [[x if t < limits[b] else -1 for t, x in enumerate(row)]
                 for b, row in enumerate(key["plaintext"])]
    mask = spread(known, classes) if arm in ("PRE", "DYN") else known
    if mask is None:
        return dict(arm=arm, rung=rung, cap=cap, precheck="contradictory known letters in a tie class")
    # PRE has only the spread clue mask. DYN additionally constrains the
    # classes whose letters are still unknown.
    residual = [group for group in classes if mask[group[0][0]][group[0][1]] < 0]
    ties = tie_file(tag, residual) if arm == "DYN" else None
    case = dict(case, crib=mask)
    inp = make_packet(tag, case, cap, pinned_key=key if pinned else None, observer=key if not pinned else None,
                      width=WIDTH, node_limit=node_limit, enum_limit=1 if pinned else 0)
    return dict(arm=arm, rung=rung, cap=cap, input=pin(inp), ties=pin(ties) if ties else None,
                language=case["language"], clues=sum(x >= 0 for row in mask for x in row),
                prefixes=limits, residual_classes=len(residual) if ties else 0)


def packet_truth_control(cases, geom):
    records, calls = {}, []
    classes = geom["true"]["classes"]
    for label, pair in cases.items():
        case, key = pair
        tag = f"fixed_{label}"
        spec = input_for(tag, case, key, "3_8", "DYN", 30, classes, pinned=True)
        calls.append(run_call(tag, verified(spec["input"]), 30, ties=verified(spec["ties"])))
        records[tag] = spec

    case, key = cases["EN_c"]
    plaintext = key["plaintext"]
    false_pairs = [(left, right) for left, right in (((0, 60), (1, t)) for t in range(60, 70))
                   if plaintext[left[0]][left[1]] != plaintext[right[0]][right[1]]]
    need(bool(false_pairs), "Wrong tie control needs unequal hidden letters")
    wrong_dyn = partition([false_pairs[0]])
    first = (0, 0)
    wrong_pre = partition([(first, next((1, t) for t in range(60, 70)
                                        if plaintext[0][0] != plaintext[1][t]))])
    for arm, false in (("PRE", wrong_pre), ("DYN", wrong_dyn)):
        tag = f"wrong_{arm.lower()}"
        spec = input_for(tag, case, key, "3_8", arm, 30, false, pinned=True)
        calls.append(run_call(tag, verified(spec["input"]), 30,
                              ties=verified(spec["ties"]) if spec["ties"] else None))
        records[tag] = dict(spec, wrong_class=false)

    timings = watch.children(calls)
    for tag, record in records.items():
        result = endpoint(tag, timings[tag])
        record.update(status=result["status"], certificates=result["distinct_texts"],
                      timing=timings[tag], native=pin(native(tag)))
        if tag.startswith("wrong"):
            need(result["status"] == "UNSAT" and result["distinct_texts"] == 0,
                 f"{tag}: wrong tie admitted the planted key")
            continue
        key = cases[tag.removeprefix("fixed_")][1]
        witness, = [row["witness"] for row in rows(stream(tag, "texts.jsonl"))]
        text = physical(witness, unpack(verified(record["input"])))
        need(text == bytes(x for row in key["plaintext"] for x in row)
             and ties_hold(witness["plaintext"], classes), f"{tag}: full-key tie certificate differs")
    watch.checkpoint("PLANT_CHECKS", status="PASS", legal_plant_keys=4, wrong_ties_rejected=2,
                     results=records)


def empty_check(case, key):
    spec = input_for("empty_quarter", case, key, "1_4", "OFF", 90, [], node_limit=150)
    inp = verified(spec["input"])
    empty = tie_file("empty", [])
    calls = [run_call("empty_original", inp, 90, binary=PARENT / "fast", fixed=False),
             run_call("empty_pre", inp, 90, ties=empty),
             run_call("empty_dyn", inp, 90, ties=empty)]
    timings = watch.children(calls)
    checks = {}
    keys = ("expanded", "status", "enqueued", "frontier_peak", "frontier_cap", "beam_pruned", "trace_queries")
    original_trace = pin(stream("empty_original", "expansions.jsonl"))
    original_sequence = load(stream("empty_original", "observation.json"))["sequence_sha256"]
    for tag, _, _ in calls:
        result = endpoint(tag, timings[tag])
        need(result["status"] == "NODE_LIMIT" and result["expanded"] == 150, f"{tag} did not reach 150 nodes")
        trace = pin(stream(tag, "expansions.jsonl"))
        need(trace["sha256"] == original_trace["sha256"] and trace["bytes"] == original_trace["bytes"] and
             load(stream(tag, "observation.json"))["sequence_sha256"] == original_sequence,
             f"{tag}: empty arms changed the frozen branch bytes")
        checks[tag] = dict(stats={k: result[k] for k in keys}, trace=trace, timing=timings[tag])
    need(len({tuple(row["stats"].values()) for row in checks.values()}) == 1,
         "Empty-tie search statistics differ")
    watch.checkpoint("EMPTY_CHECK", status="PASS", expansions=150, results=checks,
                     input=pin(inp), empty=pin(empty), sequence_sha256=original_sequence)


def stage1():
    require_phase("STAGE0")
    watch.checkpoint("STAGE1_BEGIN")
    plan = load(OLD / "PROTOCOL.json")
    for name, path in (("historical OFF", plan["engine"]), ("C1", plan["selector"]["r2"])):
        need(verified(path).is_file(), f"{name} asset unavailable")
    geom = geometry()
    cases, plants = {}, {}
    for tag in CASES:
        source = verified(plan["cases"][tag]["source"])
        witness = verified(plan["cases"][tag]["witness"])
        plants[tag] = plant(tag, source, witness, geom)
        cases[tag] = tuple(load(verified(plants[tag][kind])) for kind in ("packet", "planted"))
    watch.checkpoint("PLANTS", status="PASS", geometry_inputs=[pin(GEOMETRY), pin(WINDOWS)], plants=plants,
                     ties=pin(OUT / "TIES.json"))
    cmd = compile_argv(WORK)
    timing = watch.children([("build", cmd, 90)])["build"]
    need(timing.get("returncode") == 0 and not timing.get("watchdog"), "Local DYN build failed")
    watch.checkpoint("BUILD", status="PASS", timing=timing, command=list(map(str, cmd)),
                     copy=pin(WORK / "fast.cpp"), binary=pin(BINARY),
                     dependencies=[pin(ROOT / "scripts" / name) for name in DEPENDENCIES])
    empty_check(*cases["EN_c"])
    toys(watch, BINARY, native, stream)
    packet_truth_control(cases, geom)
    need(watch.elapsed() - load(OUT / "STAGE1_BEGIN.json")["awake_seconds"] <= 3600,
         "DYN missed its 60-minute build and check window")

    jobs, pilot = {}, []

    def add(case_name, rung, mode, section, cap):
        tag = f"{section}_{mode.lower()}_{rung}_{case_name}"
        case, key = cases[case_name]
        if section == "shuffled":
            class_key = "shuffled"
            classes = geom[class_key]["classes"]
            if case_name == NULL:
                # The historical null keeps its own opening clues. Only the
                # shifted copy windows are shared with the wrong-tie plants.
                classes = partition(window_edges(geom["shuffled_windows"]))
        else:
            class_key = "true" if mode != "OFF" else "none"
            classes = geom["true"]["classes"] if mode != "OFF" else []
        jobs[tag] = dict(input_for(tag, case, key, rung, mode, cap, classes),
                         case=case_name, section=section, geometry=class_key)
        return tag

    for mode in ("OFF", "PRE", "DYN"):
        pilot.append(add("EN_c", "1_4", mode, "pilot", PILOT_CAP))
    for tag in CASES:
        add(tag, "1_4", "OFF", "panel", PANEL_CAP)
    for mode in ("PRE", "DYN"):
        for rung in FRACTIONS:
            if mode == "PRE" and rung == "0":
                continue
            for tag in CASES:
                add(tag, rung, mode, "panel", PANEL_CAP)
    null_source = verified(plan["cases"][NULL]["source"])
    cases[NULL] = load(null_source), None
    for mode in ("PRE", "DYN"):
        for rung in FRACTIONS:
            if mode == "PRE" and rung == "0":
                continue
            for tag in ("EN_c", "fi0", NULL):
                add(tag, rung, mode, "shuffled", PANEL_CAP)

    selector = plan["selector"]
    need((selector["floor"], selector["agreement"], selector["k"]) == (-2.46, .98, 20),
         "Frozen C1 knobs disagree")
    scripts = [pin(path) for path in sorted((ROOT / "scripts").glob("et1445_*.py"))
               if path.name != "et1445_close.py"]
    write(PLAN, dict(status="PENDING COMPLETE EMPTY-CERTIFICATE CHECK", case_order=list(CASES),
                     source="Revealed practice keys with synthetic literal copies and exact opening LCPs",
                     width=WIDTH, watchdog=dict(workers=2, disk_bytes=6*GIB, rss_bytes=4*GIB,
                                               hard_awake_seconds=14400, outer_grace_seconds=WRAP),
                     selector=selector, success=dict(correct=MIN_CORRECT, plants=3,
                         equivalence="Independent physical replay of all nine messages with both legal keys",
                         null="C1 abstains and zero certificates at the frozen readability floor"),
                     pilot=dict(jobs=pilot, seconds=PILOT_CAP,
                         go="Any ties arm has a legal certificate or a strictly greater reached planted depth than OFF.",
                         depth="Deepest enqueued planted-compatible native branch, including any later evicted.",
                         winner="Among qualifying arms prefer any certificate, then greater depth, then PRE."),
                     panel=dict(ladder=["1_4", "1_8", "0"], below_three="Stop; if 1/4 fails, run 3/8 instead.",
                         off="Run 1/4 on all four. The step 1436 OFF 3/8 reference used unmodified plants.",
                         shuffled="Same winning arm at highest passing or last completed rung, EN_c/fi0 and saved 1400 null.",
                         drop_order=["DYN before pilot only", "1/8 and 0", "shuffled fi0"], seconds=PANEL_CAP),
                     masks="Largest remainders by message, total rounded jointly. Score only unknown sites in the effective mask.",
                     constraints=dict(PRE="Spread anchored classes into the native arbitrary-position mask and known trajectory graph.",
                         DYN="PRE plus exact partial-read consistency and 1417's conservative site-domain filter for residual classes.",
                         OFF="Original prefix-only constraints and search order.",
                         shuffle="Shift both ends from geometry alone, keep lengths and message pairs, avoid duplicate true endpoints and double anchors."),
                     plant_receipt=pin(OUT/"PLANTS.json"), plants=plants, null=pin(null_source),
                     tie_receipt=pin(OUT/"TIES.json"), engine=pin(BINARY), sources=scripts,
                     prerequisites=[pin(OUT / f"{label}.json") for label in
                         ("STAGE0", "STAGE0_PINS", "BUILD", "EMPTY_CHECK", "TOY", "PLANT_CHECKS")],
                     jobs=jobs))
    watch.checkpoint("STAGE1", status="PASS", protocol=pin(PLAN), jobs=len(jobs),
                     coverage=geom["true"]["coverage"], dyn=True)


def freeze():
    require_phase("STAGE1")
    watch.checkpoint("FREEZE_BEGIN")
    inp = WORK / "inputs/toy_00_pre.txt"
    empty = WORK / "inputs/empty.ties.txt"
    calls = [run_call("empty_cert_original", inp, 15, binary=PARENT / "fast", fixed=False),
             run_call("empty_cert_pre", inp, 15, ties=empty),
             run_call("empty_cert_dyn", inp, 15, ties=empty)]
    timings = watch.children(calls)
    expected = None
    proof = {}
    for tag, _, _ in calls:
        result = endpoint(tag, timings[tag])
        need(result["status"] == "ALL" and result["distinct_texts"] > 1,
             f"{tag} did not exhaust the informative certificate check")
        trace = pin(stream(tag, "expansions.jsonl"))
        records = []
        for suffix in ("certificates.jsonl", "texts.jsonl"):
            records.append([dict((k, v) for k, v in row.items() if k != "seconds")
                            for row in rows(stream(tag, suffix))])
        same = dict(certificates=records[0], witnesses=records[1], branches=trace["sha256"],
                    sequence=load(stream(tag, "observation.json"))["sequence_sha256"])
        if expected is None:
            expected = same
        need(expected == same, f"{tag}: empty ties changed certificate bytes or order")
        proof[tag] = dict(timing=timings[tag], branches=trace, certificates=result["distinct_texts"],
                          sequence_sha256=same["sequence"])
    watch.checkpoint("EMPTY_CERTS", status="PASS", results=proof, input=pin(inp))
    plan = load(PLAN)
    plan["status"] = "FROZEN BEFORE THE PILOT AND PANEL"
    plan["sources"] = [pin(path) for path in sorted((ROOT / "scripts").glob("et1445_*.py"))
                       if path.name != "et1445_close.py"]
    plan["prerequisites"].append(pin(OUT / "EMPTY_CERTS.json"))
    write(PLAN, plan)
    watch.checkpoint("FREEZE", status="PASS", protocol=pin(PLAN), prepared=len(plan["jobs"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("stage0", "stage1", "freeze"))
    args = parser.parse_args()
    setup()
    try:
        globals()[args.stage]()
    except Exception as exc:
        watch.checkpoint(args.stage.upper(), status="FAIL", error=str(exc))
        raise


if __name__ == "__main__":
    main()
