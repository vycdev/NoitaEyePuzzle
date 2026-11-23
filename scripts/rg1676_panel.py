"""Freeze, seal, and grade the fresh 800-letter practice puzzle panel."""

import json
from random import Random
from secrets import randbits
import sys
from unittest.mock import patch

from fm1577_common import LENGTHS, awake, decrypt, encrypt, read, replay, utc, write
import lf1672_panel as panel
import lf1672_run as previous
import lf1672_sources as sources
from ore1638_checks import legal_witness
from ore1638_run import plant_key
from rg1676_run import (CUTS, HISTORY, OUT, PARENT, PLANTS, ROOT, ROLES, SITES, WORK,
                        checked, configure, crop, full_shuffle, pack, pin)
import s770_1650_panel as shape
import se1669_run as pilot
import sr1652_runtime as runtime

FREEZE = OUT / "FREEZE.json"
INPUTS = OUT / "INPUT_SEAL.json"
DECISIONS = OUT / "DECISIONS.json"
OUTPUT_SEAL = OUT / "OUTPUT_SEAL.json"
CANDIDATES = {"en": (145, 158, 121, 1081, 599, 768),
              "fi": (39261, 13682, 50135, 57053, 50784)}
FULL_SHUFFLES = tuple(f"{label}-shuffle" for label in PLANTS)


def historical_scores():
    """Collect the old absolute lifts from their committed evaluation receipts."""
    receipts, leaders, controls = [], {}, {}

    def committed(path):
        receipts.append(previous.committed(path))
        return read(checked(receipts[-1]))

    previous_calibration = committed(HISTORY / "CALIBRATION.json")
    for label, row in previous_calibration["rows"].items():
        target = leaders if row["expected_acceptance"] else controls
        target[label] = row["absolute_lift_bits"]
    pilot_path = ROOT / "results/sealed840_1669_20261123/PILOT.json"
    calibration = ROOT / "results/calib840_1670_20261123"
    archived_pools = {label: row["pools"] for label, row in committed(pilot_path)["outcomes"].items()}
    for label in ("trial-fi0", "trial-en1", "trial-fi1"):
        archived_pools[label] = committed(calibration / f"RUN_{label}.json")["pools"]
    for label, pools in archived_pools.items():
        for role, row in pools.items():
            if role == "query" or row["status"] != "COMPLETE":
                continue
            name = f"{label}/{role}"
            lift = (row["absolute"]["eligible"] or {}).get("lift")
            assert name in controls and controls[name] == lift, name

    grade = committed(HISTORY / "GRADE.json")
    assert grade["passed"]
    for name, row in grade["plants"].items():
        if row["leader"] and row["leader"]["qualified"]:
            leaders[f"1672/{name}"] = row["metrics"]["absolute_lift_bits"]
    for name, row in grade["controls"].items():
        if row["status"] == "COMPLETE":
            assert row["state"] == "silent"
            controls[f"1672/{name}"] = row["metrics"]["absolute_lift_bits"]
    return leaders, controls, receipts


def qualified(row):
    return bool((row.get("leader_grade") or {}).get("qualified"))


def freeze(_deadline):
    assert not FREEZE.exists() and not INPUTS.exists()
    precheck = read(OUT / "PRECHECK.json")
    prior = read(checked(precheck["parent"]))
    development = read(OUT / "DEVELOPMENT.json")
    historical_leaders, historical_controls, receipts = historical_scores()
    queries = development["queries"]
    plants = {name: row for name, row in queries.items() if name in PLANTS}
    controls = {name: row for name, row in queries.items() if name not in PLANTS} | development["nulls"]
    initial = prior["threshold"]

    def absolute(row):
        return (row.get("metrics") or {}).get("absolute_lift_bits")

    correct_leaders = {name: absolute(row) for name, row in plants.items()
                       if row["status"] == "COMPLETE" and qualified(row)}
    completed_controls = {name: absolute(row) for name, row in controls.items()
                          if row["status"] == "COMPLETE"}
    leaders = historical_leaders | {f"800/{name}": value for name, value in correct_leaders.items()}
    control_scores = historical_controls | {f"800/{name}": value for name, value in completed_controls.items()}
    weakest = min((value, name) for name, value in leaders.items() if value is not None)
    strongest = max((value, name) for name, value in control_scores.items() if value is not None)
    gap = weakest[0] - strongest[0]

    triggers = ([f"correct leader {name} below T" for name, lift in correct_leaders.items()
                 if lift is not None and lift < initial]
                + [f"control {name} reached T" for name, lift in control_scores.items()
                   if lift is not None and lift >= initial])
    midpoint = (weakest[0] + strongest[0]) / 2 if triggers and gap >= 1 else None
    threshold = initial if midpoint is None else midpoint
    settings = prior | {"threshold": threshold}
    rows = {}
    for name, row in (plants | controls).items():
        if row["status"] == "COMPLETE":
            raw = read(checked(row["raw"]))
            choice, reason = panel.decide(raw, row["references"], settings)
        else:
            choice, reason = None, row["status"]
        rows[name] = dict(status=row["status"], accepted_at_1672=row["accepted"],
                          accepted=bool(choice), qualified_leader=name in plants and qualified(row),
                          reason=reason, lift=absolute(row))

    accepted = [name for name in PLANTS if (row := rows.get(name, {})).get("accepted")
                and row["qualified_leader"]]
    original = [name for name, row in plants.items() if row["accepted"] and qualified(row)]
    stop = []
    if len(accepted) < 3:
        stop.append(f"Only {len(accepted)} of four opened plants qualified at the freeze threshold")
    for name in FULL_SHUFFLES:
        status = rows.get(name, {}).get("status", "NOT_RUN")
        if status != "COMPLETE":
            stop.append(f"Full shuffle {name} unresolved ({status})")
    for name in controls:
        row = rows[name]
        if row["accepted"] or row["accepted_at_1672"]:
            stop.append(f"Control {name} accepted")
        if name not in FULL_SHUFFLES and row["status"] != "COMPLETE":
            stop.append(f"Matched shuffle {name} unresolved ({row['status']})")
    if gap < 1.0:
        stop.append("Absolute lift gap below 1.0 bit per letter")
    review = dict(utc=utc(), status="STOP" if stop else "READY", stop_reasons=stop,
                  original_threshold=initial, threshold=threshold, threshold_changed=threshold != initial,
                  midpoint_triggers=triggers, weakest_correct_leader=weakest, strongest_control=strongest,
                  gap_bits=gap, opened_leaders=leaders, completed_controls=control_scores,
                  qualified_at_1672=original, qualified_at_frozen_threshold=accepted, rows=rows,
                  development=pin(OUT / "DEVELOPMENT.json"), historical_receipts=receipts)
    write(OUT / "CALIBRATION.json", review)
    keep = ("stock", "decision", "absolute", "row_pool", "models", "versions", "removed_guard",
            "generator", "plant_order", "shuffle_order", "full_shuffle", "matched_nulls",
            "references", "null_order", "pass_rule", "answer_policy")
    reservations = prior["reservations"] + [previous.committed(HISTORY / "SOURCES.json")]
    scripts = [pin(ROOT / "scripts" / name) for name in (
        "rg1676_run.py", "rg1676_worker.py", "rg1676_panel.py", "lf1672_grade.py")]
    write(FREEZE, {key: prior[key] for key in keep} | dict(
        step=1676, utc=utc(), synthetic_only=True, status=review["status"], stop_reasons=stop,
        parent_freeze=pin(PARENT), precheck=pin(OUT / "PRECHECK.json"), start=pin(OUT / "START.json"),
        calibration=pin(OUT / "CALIBRATION.json"), development_inputs=pin(OUT / "DEV_INPUTS.json"),
        threshold=threshold, gap_bits=gap, native=precheck["native"], code=prior["code"]+scripts,
        law=prior["law"] | dict(supplied_cuts=CUTS, supplied_letters=800, hidden_letters=227),
        crop_rule="Largest remainder by body length; ties by body order.",
        reservations=reservations, source_candidates=CANDIDATES,
        shuffle_seeds={name: 1676250+i for i, name in enumerate(PLANTS)},
        null_seeds={name: [1676400+2*i, 1676401+2*i] for i, name in enumerate(PLANTS)},
        budgets=prior["budgets"] | {"stage1": 4500}))


def seeded_plant(text, seed, deadline):
    rng = Random(seed)
    windows = [rng.randrange(len(text)*b//9, len(text)*(b+1)//9-length)
               for b, length in enumerate(LENGTHS)]
    letters = [list(text[at:at+length]) for at, length in zip(windows, LENGTHS, strict=True)]
    truth = plant_key(letters, SITES, rng, min(deadline, awake()+60))
    packet = pack(letters) | dict(ciphertext=encrypt(letters, truth["q"], truth["T"], SITES))
    return packet, truth, windows


def draw(deadline):
    frozen = panel.git_published(FREEZE)
    assert frozen["status"] == "READY" and not INPUTS.exists()
    panel.assert_software(frozen)
    assert frozen["law"]["supplied_cuts"] == list(CUTS)
    with patch.object(sources, "WORK", WORK):
        chosen, attempts = sources.choose(frozen)
    packets, works = {}, {}
    for label in PLANTS:
        text, meta = chosen[label]
        works[label] = meta
        seed = randbits(128)
        packet, truth, windows = seeded_plant(text, seed, deadline)
        assert sum(map(len, crop(packet)["crib"])) == 800
        assert decrypt(packet["ciphertext"], truth["q"], truth["T"], SITES) == truth["plaintext"]
        assert legal_witness(packet, truth) == replay(packet, truth, "W4") == 9
        answer = WORK / "keys" / f"{label}.answer.json"
        assert not answer.exists()
        write(answer, truth | dict(seed=seed, windows=windows, source=meta))
        answer.chmod(0o400)
        shuffle, evidence = full_shuffle(packet, frozen["shuffle_seeds"][label], CUTS)
        assert crop(shuffle) == crop(packet)
        assert all(a != b for a, b in zip(packet["ciphertext"], shuffle["ciphertext"], strict=True))
        shelf = []
        with patch.multiple(shape, CUTS=CUTS, check_crop=crop):
            for body in range(len(LENGTHS)):
                branch = {}
                for role, null_seed in zip(ROLES, frozen["null_seeds"][label], strict=True):
                    control, proof = shape.shuffle_body(packet, body, null_seed)
                    branch[role] = dict(packet=panel.save_packet(f"{label}-b{body+1}-{role}", control),
                                        recipe=proof)
                shelf.append(branch)
        lang = label[:2]
        packets[label] = dict(packet=panel.save_packet(label, packet), answer=pin(answer),
                              language=lang, shelf=shelf, round_trips=9)
        name = label + "-shuffle"
        packets[name] = dict(packet=panel.save_packet(name, shuffle), language=lang, recipe=evidence)
    assert awake() < deadline
    write(OUT / "SOURCES.json", dict(works=works, prior=frozen["reservations"], attempts=attempts))
    write(INPUTS, dict(utc=utc(), freeze=pin(FREEZE), sources=pin(OUT / "SOURCES.json"), packets=packets))


def solve(deadline):
    assert panel.git_published(FREEZE)["status"] == "READY"
    panel.solve(deadline)


def replay_draw(name, inputs, answer, frozen, deadline):
    spec = inputs[name]
    meta = answer["source"]
    text, provenance = sources.stock.parse_text(meta["work"], spec["language"],
                                               checked(meta["raw"]), meta["catalog"], meta["fetch_url"])
    assert provenance == meta
    packet, truth, windows = seeded_plant(text, answer["seed"], deadline)
    assert answer == truth | dict(seed=answer["seed"], windows=windows, source=meta)
    assert packet == read(checked(spec["packet"]))
    shuffle, evidence = full_shuffle(packet, frozen["shuffle_seeds"][name], CUTS)
    shuffled = inputs[name+"-shuffle"]
    assert shuffle == read(checked(shuffled["packet"]))
    assert json.loads(json.dumps(evidence)) == shuffled["recipe"]
    with patch.multiple(shape, CUTS=CUTS, check_crop=crop):
        for body, branch in enumerate(spec["shelf"]):
            for role, seed in zip(ROLES, frozen["null_seeds"][name], strict=True):
                control, proof = shape.shuffle_body(packet, body, seed)
                assert control == read(checked(branch[role]["packet"]))
                assert json.loads(json.dumps(proof)) == branch[role]["recipe"]
    return 2 + sum(map(len, spec["shelf"]))


def grade(deadline):
    """Restore controller metadata, verify the seal, then add opened diagnostics."""
    from lf1672_grade import grade as grade_with_envelope

    with patch("lf1672_grade.OUT", OUT):
        grade_with_envelope(deadline)
    results = read(OUT / "GRADE.json")
    decisions = read(checked(results["sealed_decisions"]))
    inputs = read(INPUTS)["packets"]
    frozen = read(FREEZE)
    regenerated = {}
    for name, row in results["plants"].items():
        prefix = decisions["queries"].get(name, {}).get("prefix", {})
        truth = read(checked(inputs[name]["answer"]))
        regenerated[name] = replay_draw(name, inputs, truth, frozen, deadline)
        with patch.object(pilot, "CUTS", CUTS):
            row["prefix_rows"] = pilot.row_diagnostic(dict(prefix=prefix), truth) if prefix else None
        row["prefix_worker_awake_seconds"] = prefix.get("run", {}).get("awake_seconds")
        row["non_singleton_accept"] = bool(row["selection"]["exact_messages"]
                                           and row["metrics"]["legal_readings"] > 1)
    for name, row in results["controls"].items():
        if name in FULL_SHUFFLES:
            prefix = decisions["queries"].get(name, {}).get("prefix", {})
            row["prefix_worker_awake_seconds"] = prefix.get("run", {}).get("awake_seconds")
    results["non_singleton_accepts"] = [name for name, row in results["plants"].items()
                                        if row["non_singleton_accept"]]
    results["regenerated_packet_counts"] = regenerated
    # Leave the inherited exact grade and its replay pin intact.
    write(OUT / "SEALED_DIAGNOSTICS.json", results)


if __name__ == "__main__":
    configure()
    name, action, limit = {"freeze": ("Stage 2 freeze", freeze, None),
                           "inputs": ("Stage 3 sealed packet draw", draw, 1800),
                           "solve": ("Stage 4 sealed solver", solve, None),
                           "grade": ("Stage 4 post-seal evaluator", grade, None)}[sys.argv[1]]
    with patch.multiple(panel, WORK=WORK, OUT=OUT, FREEZE=FREEZE, INPUTS=INPUTS,
                        DECISIONS=DECISIONS, OUTPUT_SEAL=OUTPUT_SEAL, CUTS=CUTS, crop=crop):
        with previous.stages(name, limit) as deadline:
            action(deadline)
