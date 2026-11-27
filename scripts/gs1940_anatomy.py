"""Replay the frozen step 1939 W4 growth witnesses and oracle-prefix ladder."""

import argparse
from pathlib import Path
from unittest.mock import patch

from cd1917_intake import audit
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
import gm1939_run as growth


OUT = ROOT / "results/growsym_1940_20261127"
WORK = OUT / "generated"
GM_COMMIT = "b3e6d9abe"
FF_COMMIT = "7bd0ba818"
CD_COMMIT = "7930e1fc9"
PACKET_COMMIT = "3c53407af"
PILOTS = ("EN1-600", "R1")
LADDER = (2, 4, 8)


def start():
    path = OUT / "START.json"
    if path.exists():
        raise FileExistsError(path)
    write(path, dict(utc=utc(), awake_origin=awake(), hard_awake_seconds=14400, step=1940,
                     lane=2, max_native_workers=2, disk_free_bytes=free_disk()))


def checkpoint(name, **fields):
    item = dict(utc=utc(), awake_seconds=round(awake() - read(OUT / "START.json")["awake_origin"], 3),
                disk_free_bytes=free_disk(), **fields)
    write(OUT / f"{name}.json", item)
    print(name, item.get("status", ""), item["awake_seconds"], flush=True)
    return item


def begin(stage):
    start = read(OUT / "START.json")
    deadline = start["awake_origin"] + start["hard_awake_seconds"]
    if awake() >= deadline:
        raise TimeoutError(f"Four-hour awake cap before stage {stage}")
    label = f"STAGE{stage}_START" if isinstance(stage, int) else f"{stage}_START"
    if not (OUT / f"{label}.json").exists():
        checkpoint(label, status="RUNNING", deadline_awake=deadline)
    return deadline


def tracked(path, commit, deadline):
    relative = path.relative_to(ROOT)
    old = growth.call(["git", "show", f"{commit}:{relative}"], deadline, capture_output=True).stdout
    assert old == path.read_bytes(), relative
    return pin(path)


def run(label, packet, cap, deadline, rows=None):
    # Redirect every frozen driver output to this step. Use the original native binary.
    with patch.object(growth, "WORK", WORK):
        return growth.run_growth(label, packet, cap, deadline, rows)


def intake():
    deadline = begin(0)
    gm_checks = growth.OUT / "CHECKS.json"
    ff_freeze = growth.FR / "FREEZE.json"
    cd_freeze = growth.CD / "cd1917_FREEZE.json"
    packet_receipt = growth.PRIOR / "REHEARSAL_INPUTS.json"
    frozen_receipts = [tracked(path, commit, deadline) for path, commit in (
        (gm_checks, GM_COMMIT), (growth.SRC, GM_COMMIT),
        (Path(growth.__file__), GM_COMMIT), (ff_freeze, FF_COMMIT),
        (cd_freeze, CD_COMMIT), (packet_receipt, PACKET_COMMIT),
        (growth.PRIOR / "REPLAY.json", PACKET_COMMIT),
    )]
    gm, ff, cd = map(read, (gm_checks, ff_freeze, cd_freeze))
    assert ff["version"] == "ff1930-v2" and cd["engine_version"] == "cd1917-v1"
    verified = {item["path"]: verify(item) for item in (
        gm["source"], gm["binary"], *ff["code"], ff["native"], ff["inherited_binary"],
        *cd["sources"], cd["binary"], cd["checks"], cd["intake"],
    )}
    packets = {tag: {field: verify(spec[field]) for field in ("packet", "mask")}
               for tag, spec in growth.archive_specs().items()}
    packet_archive = read(growth.PRIOR / "REPLAY.json")
    packet, archived_key = (growth.checked(packet_archive[field]) for field in ("packet", "witness"))
    archived_audit = audit(packet, archived_key)
    assert archived_audit == packet_archive["replay"]
    truth = growth.truth_for("EN1-600")
    audit(packet, truth)
    control, key = run("planted_EN1", packet, 30, deadline, dict(enumerate(truth["T"])))
    assert key is not None and key["plaintext"] == truth["plaintext"] and key["q"] == truth["q"]
    assert control["replay"]["letters"] == 1027 and control["replay"]["messages"] == 9
    checkpoint("STAGE0", status="PASS", frozen_receipts=frozen_receipts, verified=verified,
               packet_and_mask_pins=packets, archived_en1_packet=packet_archive["packet"],
               archived_en1_witness=packet_archive["witness"], supplied_move_control=control,
               en1_correct_letters=1027, en1_correct_slots=83)


def prefix_pulls(packet, native, rows):
    """Recover the successful prefix's reset routes, including its boundary reads."""
    n, peak = packet["n"], native["peak"]
    stage = native["stages"][peak["stage"]]
    assert stage["withheld_cells"] == 0, "A withheld read would require its selected letter"
    reads = {row: {} for row in rows}
    reconstructed_reset = [-1] * n
    for p, glyph in packet.get("names", []):
        reconstructed_reset[p] = glyph
    for body, (depth, crib, glyphs) in enumerate(zip(stage["segment_lengths"], packet["crib"],
                                                   packet["ciphertext"], strict=True)):
        # Independently update a deck whose cards are labeled by their reset slots.
        deck = list(range(n))
        for tick in range(min(depth + 1, len(crib))):
            letter = crib[tick]
            dest = packet["sites"][letter]
            origin = dest
            for prior in range(tick - 1, -1, -1):
                row = crib[prior]
                reads[row].setdefault(origin, [body, tick, prior])
                origin = (rows[row][origin] + 1) % n
            glyph = glyphs[tick]
            assert origin == deck[dest]
            assert peak["q_partial"][origin] == glyph
            assert reconstructed_reset[origin] in (-1, glyph)
            reconstructed_reset[origin] = glyph
            if tick < depth:
                assert letter in rows
                deck = [deck[(source + 1) % n] for source in rows[letter]]
            else:
                assert letter not in rows
    assert reconstructed_reset == peak["q_partial"]
    assert sum(glyph >= 0 for glyph in reconstructed_reset) == peak["bound_slots"]
    return reads


def anatomy(deadline):
    cases = {}
    for tag in PILOTS:
        seal_path = growth.OUT / f"PILOT_{tag}_SEALED.json"
        seal_pin = tracked(seal_path, GM_COMMIT, deadline)
        seal = read(seal_path)
        for field in ("growth", "wire"):
            verify(seal[field])
        native, packet, truth = growth.checked(seal["growth"]), growth.packet_for(tag), growth.truth_for(tag)
        audit(packet, truth)
        peak = native["peak"]
        order = native["row_order"]
        bound = dict(zip(order[:peak["stage"]], peak["moves"], strict=True))
        rows = growth.fixed_moves(packet) | bound
        assert len(rows) == peak["rows"]
        pulls = prefix_pulls(packet, native, rows)
        original = growth.grade(tag, seal, None, truth=truth, packet=packet)
        cases[tag] = dict(seal=seal_pin, witness=seal["growth"], wire=seal["wire"],
                          correct_rows=original["correct_rows"], bound_rows=peak["rows"],
                          historical_cpu_seconds=seal["cpu_seconds"],
                          original_stall=original["deepest_attempt"], row_order=order, rows=[])
        for row, move in bound.items():
            observed = pulls[row]
            differences = [d for d, (fitted, planted) in enumerate(zip(move, truth["T"][row], strict=True))
                           if fitted != planted]
            observed_differences = [dict(destination=d, fitted_source=move[d], planted_source=truth["T"][row][d],
                                         example_read=observed[d]) for d in differences if d in observed]
            category = ("b" if observed_differences else "a") if row in original["wrong_rows"] else "correct"
            cases[tag]["rows"].append(dict(row=row, category=category, observed_destinations=sorted(observed),
                                           all_different_destinations=differences,
                                           observed_differences=observed_differences))
        for category in ("a", "b", "correct"):
            cases[tag][category] = sum(row["category"] == category for row in cases[tag]["rows"])
    totals = {category: sum(case[category] for case in cases.values()) for category in ("a", "b", "correct")}
    checkpoint("ANATOMY", status="COMPLETE", cases=cases, totals=totals,
               definition="Trace each distinct read path in the selected deepest prefix (including the first "
                          "ungrown boundary read in each body) with the selected moves. A row's observed pulls "
                          "are its lookups along those successful paths. Examples are zero-based body, read "
                          "tick and move tick. Replay-equivalent substitutions use the step 1939 grade.")
    return totals


def ladder_case(tag, count, order, deadline):
    label = f"ORACLE_{tag}_{count}"
    receipt = OUT / f"{label}.json"
    if receipt.exists():
        return read(receipt)
    packet, truth = growth.packet_for(tag), growth.truth_for(tag)
    supplied = order[:count]
    fixed = {x: truth["T"][x] for x in supplied}
    report, key = run(label, packet, 300, deadline, fixed)
    # The historical grader obtains pinned rows from the packet. Include the
    # oracle moves there for grading without changing the frozen search input.
    graded_packet = packet | {"moves": list(growth.fixed_moves(packet).items()) + list(fixed.items())}
    grade = growth.grade(tag, report, key, truth=truth, packet=graded_packet)
    native = growth.checked(report["growth"])
    assert native["row_order"] == order[count:]
    assert native["peak"]["rows"] == grade["peak_rows"]
    assert set(supplied).issubset(grade["exact_rows"])
    return checkpoint(label, case=tag, oracle_rows=supplied, control=report, grade=grade,
                      further_bound_rows=grade["grown_mutable_rows"],
                      further_correct_rows=grade["correct_rows"] - len(graded_packet["moves"]))


def stage1(case=None, rungs=LADDER):
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    deadline = begin(1)
    existing = read(OUT / "ANATOMY.json")
    totals = existing["totals"] if existing else anatomy(deadline)
    detailed = read(OUT / "ANATOMY.json")
    if case:
        for j in rungs:
            ladder_case(case, j, detailed["cases"][case]["row_order"], deadline)
        return
    ladder = [ladder_case(tag, j, detailed["cases"][tag]["row_order"], deadline)
              for tag in PILOTS for j in LADDER]
    pass_gate = totals["a"] >= totals["b"]
    checkpoint("STAGE1", status="PASS" if pass_gate else "GATE_CLOSED", anatomy=pin(OUT / "ANATOMY.json"),
               totals=totals, oracle_ladder=[dict(case=item["case"], supplied=len(item["oracle_rows"]),
                   further_bound=item["further_bound_rows"], further_correct=item["further_correct_rows"],
                   read=item["grade"]["read"], cpu_seconds=item["control"]["cpu_seconds"],
                   status=item["control"]["status"]) for item in ladder],
               gate="At least half of the wrong mutable rows agree on every observed pull.")


def close():
    begin("CLOSE")
    stage = read(OUT / "STAGE1.json")
    assert stage["status"] == "GATE_CLOSED"
    for step in (2, 3, 4):
        checkpoint(f"STAGE{step}", status="NOT_RUN", reason="Stage 1 anatomy gate closed")
    cases = read(OUT / "ANATOMY.json")["cases"]
    ladder = stage["oracle_ladder"]
    checkpoint("TRACKED_ROW", status="RECORDED", date="2026-11-27", step=1940,
               solver="gm1939-v1", symbolic_solver="Gate closed before implementation",
               supplied="Sites, 600 original English letters plus copy ties, fixed identity row 0. "
                        "The separate oracle ladder also supplies 2, 4 or 8 planted mutable moves.",
               pilot_correct_and_bound={tag: [c["correct_rows"], c["bound_rows"]] for tag, c in cases.items()},
               historical_pilot_reads=0, historical_pilot_cases=2, historical_cpu_budget_per_case=300,
               oracle_cpu_budget_per_case=300, oracle_solver_cpu_seconds=sum(r["cpu_seconds"] for r in ladder),
               oracle_reads=sum(r["read"] for r in ladder), oracle_cases=len(ladder), wrong_rows=stage["totals"],
               held_out_reads=None, shuffle_results=None, owner_gate_credit=False)
    retained = [pin(path) for path in sorted(WORK.rglob("*")) if path.is_file()]
    generated_bytes = sum(spec["bytes"] for spec in retained)
    checkpoint("RETENTION", status="RECORDED", new_generated=retained, retained_bytes=generated_bytes,
               deleted_bulk_bytes=0, anatomy=stage["anatomy"], historical_witnesses=[
                   cases[tag][field] for tag in PILOTS for field in ("seal", "witness", "wire")],
               frozen_growth_source=read(growth.OUT / "CHECKS.json")["source"],
               frozen_growth_binary=read(growth.OUT / "CHECKS.json")["binary"], driver=pin(Path(__file__)),
               rebuild_commands=[f"python -B scripts/gs1940_anatomy.py {step}"
                                 for step in ("start", "intake", "ladder", "close")],
               rebuild_note="Use a clean step 1940 output directory and the pinned historical assets. "
                            "Timing can move the cutoff in CPU-bounded searches. Search is deterministic "
                            "before the cutoff and uses no random seeds.",
               dependencies="macOS CLOCK_UPTIME_RAW, Python 3.12, pinned gm1939-v1, ff1930-v2 and cd1917-v1")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("start", "intake", "anatomy", "ladder", "close"))
    parser.add_argument("--case", choices=PILOTS, help="Run only this case's oracle ladder rungs")
    parser.add_argument("--rungs", type=int, nargs="+", choices=LADDER)
    args = parser.parse_args()
    if (args.case and args.stage != "ladder") or (args.rungs and not args.case):
        parser.error("--case applies only to the ladder, and --rungs requires --case")
    environment(WORK / "tmp")
    if args.stage == "start":
        start()
    elif args.stage == "intake":
        intake()
    elif args.stage == "anatomy":
        assert read(OUT / "STAGE0.json")["status"] == "PASS"
        anatomy(begin(1))
    elif args.stage == "ladder":
        stage1(args.case, args.rungs or LADDER)
    else:
        close()


if __name__ == "__main__":
    main()
