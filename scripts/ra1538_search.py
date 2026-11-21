"""Use the frozen BUDGET29 controller with full-row puzzle assumptions."""
from collections import defaultdict
from pathlib import Path
from random import Random
from unittest.mock import patch

from ra1538_agreement import agreement
from ra1538_inputs import EN0, HIT, MISSES, OUT, P3, SHUFFLE, SOLVER, WORK
from sc1409_replay_io import pin, read, verify, write

WRONG_SEED = 153803
C1_MINIMUM = 1007


def wrong_pins(ballot):
    rng = Random(WRONG_SEED)
    by_letter = defaultdict(list)
    for variant in ballot["variants"]:
        if not variant["agreed"]:
            by_letter[variant["letter"]].append(tuple(variant["row"]))
    count = len(ballot["pins"])
    letters = rng.sample(sorted(by_letter), min(count, len(by_letter)))
    pins = [(letter, rng.choice(by_letter[letter])) for letter in letters]
    if len(pins) < count:
        selected = set(pins)
        rest = [(letter, row) for letter, rows in sorted(by_letter.items())
                for row in rows if (letter, row) not in selected]
        pins.extend(rng.sample(rest, min(len(rest), count - len(pins))))
    distinct = len({letter for letter, _ in pins})
    return sorted(pins), dict(seed=WRONG_SEED, requested=count, drawn=len(pins),
                              distinct_letters=distinct, available_letters=len(by_letter),
                              conflict=distinct != len(pins), valid_control=distinct == count)


def run_arm(controller, label, root, pins, cap, deadline):
    assert controller.awake() + cap + 2 < deadline, (label, "stage time would expire")
    manifest_path = WORK / "manifest.json"
    manifest = read(manifest_path)
    spec = manifest[root]
    manifest[label] = spec
    write(manifest_path, manifest)
    folder = WORK / "pins"
    folder.mkdir(exist_ok=True)
    pinned = folder / f"{label}.json"
    write(pinned, pins)
    write(OUT / f"{label}_PINS.json", dict(root=root, pins=pins, pin_file=pin(pinned),
                                           cap_seconds=cap, coordinate_shift=1, seed=1409))

    pin_rows = [(letter, list(row)) for letter, row in pins]
    run_child = controller.run_child
    replay = controller.verify_certificate

    def replay_with_pins(case, record):
        replay(case, record)
        assert all(record["witness"]["T"][letter] == row for letter, row in pin_rows)

    def launch(name, budget, command, observer, cwd):
        def with_pins(begun):
            argv = command(begun)
            assert Path(argv[2]).name == "kn25_1493_eager.py"
            argv[2] = SOLVER / "scripts/ra1538_pins.py"
            argv.insert(3, "solve")
            return [*argv, pinned]

        return run_child(name, budget, with_pins, observer, cwd)

    with patch.object(controller, "run_child", launch), patch.object(controller, "verify_certificate", replay_with_pins):
        controller.search(label, cap, tail=False)
    path = OUT / f"{label.upper()}.json"
    row = read(path)
    assert row["initial_cnf"] == spec["original_cnf"], label
    raw = row["solver_status"]
    satisfiability = ("SAT" if row["legal_certificates_replayed"] else
                      "UNSAT" if raw in {"UNSAT", "UNSAT_ROOT"} else "UNKNOWN")
    return dict(root=root, pins=len(pins), status=satisfiability, solver_status=raw,
                certificates=row["legal_certificates_replayed"], admitted=row["admitted_certificates"],
                best=row["best_correct"], C1=row["C1"]["correct"] if row["C1"] else None,
                C1_picked=row["C1"] is not None, wrong_pick=row["wrong_pick"], readable=row["readable"],
                complete=row["complete"], cap_seconds=cap, result=pin(path), raw=row["raw"])


def stage2(controller, deadline):
    power = read(OUT / "STAGE1.json")
    assert power["proceed"]
    ballots = read(verify(power["agreement_seal"])["path"])["cases"]
    hit = agreement(read(WORK / "archive" / f"{HIT}_validated.json"))
    wrong, audit = wrong_pins(ballots[EN0])
    controller.checkpoint("STAGE2_SELECTION", status="SEALED", miss_votes=power["agreement_seal"],
                          hit_voters=hit["solvers"], hit_pins=hit["pins"],
                          wrong_pins=wrong, wrong_pin_selection=audit)
    arms = {}
    arms[EN0] = run_arm(controller, "EN0_AGREED", EN0, ballots[EN0]["pins"], 1800, deadline)

    # Protect all controls and 30 seconds of grading/closeout inside Stage 2.
    slack = deadline - controller.awake() - (600 + 900 + 30)
    wrong_cap = 1200 if slack >= 1800 + 1200 else 600
    p3_cap = 1800 if slack >= 1800 + wrong_cap else 900
    arms[P3] = run_arm(controller, "P3_AGREED", P3, ballots[P3]["pins"], p3_cap, deadline)
    arms[HIT] = run_arm(controller, "HIT_AGREED", HIT, hit["pins"], 600, deadline)
    arms["wrong"] = run_arm(controller, "EN0_WRONG", EN0, wrong, wrong_cap, deadline)
    arms[SHUFFLE] = run_arm(controller, "P3_SHUFFLE", SHUFFLE, ballots[P3]["pins"], 900, deadline)

    qualify = [root for root in MISSES if (arms[root]["C1"] or 0) >= C1_MINIMUM]
    no_loss = (arms[HIT]["C1"] or 0) >= C1_MINIMUM and arms[HIT]["complete"]
    silent = not arms[SHUFFLE]["C1_picked"] and arms[SHUFFLE]["readable"] == 0 and arms[SHUFFLE]["complete"]
    wrong_count = sum(arm["wrong_pick"] for arm in arms.values())
    trigger = any((arms[root]["best"] or 0) >= 900 for root in MISSES)
    assert controller.awake() < deadline
    controller.checkpoint("STAGE2", status="DONE", arms=arms, qualifying_misses=qualify,
                          no_loss_pass=no_loss, shuffle_silent=silent, wrong_picks=wrong_count,
                          wrong_pin_selection=audit, stage3_trigger=trigger,
                          wrong_cap_shortened=wrong_cap == 600, p3_cap_shortened=p3_cap == 900)


def stage3(controller, deadline):
    prior = read(OUT / "STAGE2.json")
    pool = read(WORK / "archive" / f"{EN0}_validated.json")
    stage2_arm = prior["arms"][EN0]
    found = read(verify(stage2_arm["raw"])["path"])
    bundle = read(verify(stage2_arm["result"])["path"])
    kept = [record for record in found["certificates"] if
            record["seconds"] + found["solver_startup_seconds"] <= stage2_arm["cap_seconds"] and
            record["peak_rss_bytes"] < 4 * controller.GIB]
    assert len(kept) == stage2_arm["admitted"]
    pool.extend(dict(record, backend="E+P", source="EN0_AGREED") for record in kept)
    ballots = agreement(pool)
    old = [(letter, tuple(row)) for letter, row in read(OUT / "AGREEMENT_SEAL.json")["cases"][EN0]["pins"]]
    seal = OUT / "ROUND2_AGREEMENT_SEAL.json"
    write(seal, dict(added_certificates=len(kept), first_run=bundle["raw"],
                     new_agreement=ballots, unchanged_pins=old == ballots["pins"]))
    cap = min(1200, int(deadline - controller.awake() - 10))
    assert cap > 0
    arm = run_arm(controller, "EN0_ROUND2", EN0, ballots["pins"], cap, deadline)
    controller.checkpoint("STAGE3", status="DONE", arm=arm, agreement_seal=pin(seal),
                          added_certificates=len(kept), original_pins=len(old), new_pins=len(ballots["pins"]))


def verdict(controller):
    second = read(OUT / "STAGE2.json")
    third = read(OUT / "STAGE3.json")
    qualifies = second["qualifying_misses"].copy()
    wrong_picks = second["wrong_picks"]
    if third["status"] == "DONE":
        repeat = third["arm"]
        wrong_picks += repeat["wrong_pick"]
        if (repeat["C1"] or 0) >= C1_MINIMUM:
            qualifies.append("391_EN0_round2")
    candidate = bool(qualifies) and not wrong_picks and second["no_loss_pass"] and second["shuffle_silent"]
    controller.checkpoint("VERDICT", status="CANDIDATE" if candidate else "CLOSED",
                          qualifying_misses=qualifies, wrong_picks=wrong_picks,
                          no_loss_pass=second["no_loss_pass"], shuffle_silent=second["shuffle_silent"],
                          wrong_pin_control_valid=second["wrong_pin_selection"]["valid_control"],
                          candidate_for_fresh_gate=candidate)
