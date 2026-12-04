"""Transfer the frozen four-binding selection to the separately attested 37-cell pair."""

import argparse
import hashlib
from collections import Counter
from pathlib import Path

from anchor_selection import compare, reenact, selection
from anchors import solve_window, stream
from common import HOLD, KNOWN, LENGTHS, SIZE, Budget, checked_load, codes, file_pin, load, oracle, save, verified_menu
from datasets import PRIOR, conditional_choices, prepare_packet
from evaluate import verify_supply
from packets import context_pool, index_book
from physical import audit
from replay import complete_deck
from study import BULK, NOTE, RESULTS, pins, time_fields


SOURCE = PRIOR / "supplied_schedule.json"
HORIZON = 37
DRAWS = 192
CAPS = {"prepare": 487, "seal": 520, "replay": 686, "score": 736}


def receipt(stage):
    return BULK / f"holdout-{stage}.json"


def rows_path(stage):
    return BULK / f"holdout-{stage}-rows.json.gz"


def stage_input(stage, prior):
    info = load(receipt(prior))
    return info, checked_load(rows_path(prior), info["rows"]), Budget(used=info["used_cpu_seconds"], limit=CAPS[stage])


def write(stage, utc, previous, rows, budget, extra=None):
    save(rows_path(stage), rows)
    save(receipt(stage), {"utc": utc, "previous": file_pin(receipt(previous)) if previous else None,
                         "rows": file_pin(rows_path(stage)), "completed": len(rows),
                         **time_fields(budget), **(extra or {})})
    print(f"Holdout {stage}: {len(rows)} packets, {budget.elapsed:.2f} CPU seconds", flush=True)


def documented_case(verse):
    prior = load(SOURCE)
    schedule = (25, 40, 2)
    witness, = [w for w in prior["witnesses"].values() if w and tuple(w["schedule"]) == schedule
                and w["actual_text"].startswith("ASTUI TIETÄ PIKKA")
                and w["alternative_text"].startswith("ASTUI TIETÄ PIKKU")]
    sites = [witness["actual_site"], witness["alternative_site"]]
    actual, wrong = [verse[site[2]:site[2] + LENGTHS[-1]] for site in sites]
    assert [actual, wrong] == [witness["actual_text"], witness["alternative_text"]]
    assert next(i for i, (a, b) in enumerate(zip(actual, wrong), 1) if a != b) == 17
    known, wire = witness["calibration_text_codes"], witness["calibration_wire"]
    plant = oracle.trace(codes(actual), range(SIZE), schedule)[0]
    historical = witness["alternative_deck"]
    assert all(oracle.trace(row, historical, schedule)[0] == emitted for row, emitted in zip(known, wire))
    assert oracle.trace(codes(wrong[:HORIZON]), historical, schedule)[0] == plant[:HORIZON]
    assert oracle.trace(codes(wrong[:HORIZON + 1]), historical, schedule)[0][-1] != plant[HORIZON]
    reverse_plant = oracle.trace(codes(wrong[:HORIZON]), range(SIZE), schedule)[0]
    fail, reverse = oracle.scan([*known, codes(actual[:HORIZON])], [*wire, reverse_plant], schedule, SIZE)
    assert fail is None
    reverse_deck = complete_deck(reverse)
    assert oracle.trace(codes(actual[:HORIZON]), reverse_deck, schedule)[0] == reverse_plant
    assert all(oracle.trace(row, reverse_deck, schedule)[0] == emitted for row, emitted in zip(known, wire))
    return schedule, sites, actual, wrong


def minimax_supply(packet, answer, menu):
    schedule = menu[answer["planted"]]
    implied = dict(answer["selection"]["fixed"])
    evidence = []
    for body, text in enumerate(answer["body_codes"][:-1]):
        ids = oracle.trace(text[:48], range(SIZE), schedule)[0]
        evidence.extend([body, cell, slot, answer["glyphs"][body][cell]]
                        for cell, slot in enumerate(ids[KNOWN:], KNOWN) if slot not in implied)
    return selection({idx: dict(v) for idx, v in packet["fits"]}, evidence)["minimax4"]


def prepare(utc):
    budget = Budget(limit=CAPS["prepare"])
    schedule_menu = verified_menu("FI30")
    verse, sites, _ = index_book()
    options = list(context_pool(sites, len(verse)))
    schedule, locations, actual, wrong = documented_case(verse)
    rows, answers, design = [], [], []
    for idx, (left, right) in enumerate(((actual, wrong), (wrong, actual))):
        case = {"index": idx, "seed": idx, "planted": schedule, "planted_index": schedule_menu.index(schedule),
                "horizon": HORIZON, "actual": left, "wrong": right}
        try:
            pools, conditional = conditional_choices(case, verse, options, budget)
            design.append(conditional)
            if not all(pools):
                continue
            for draw in range(DRAWS):
                budget.check()
                name = f"holdout:{idx}:{draw}"
                choose = stream(f"{name}:context")
                calibration = [verse[at:at + length]
                               for pool, length in zip(pools, LENGTHS) for at in [choose.choice(pool)]]
                deck = list(range(SIZE))
                stream(f"{name}:deck").shuffle(deck)
                packet, answer = prepare_packet(name, case, calibration, deck, [HORIZON], schedule_menu, budget)
                packet["minimax"] = minimax_supply(packet, answer, schedule_menu)
                rows.append(packet)
                answers.append(answer)
                if len(rows) % 96 == 0:
                    print(f"Holdout prepared {len(rows)}/{DRAWS * 2}", flush=True)
        except TimeoutError:
            break
    reveal = BULK / "holdout-reveal.json.gz"
    save(reveal, answers)
    protocol = NOTE.read_text().split("### Follow-up 10", 1)[1].split("\n### Follow-up 8", 1)[0]
    write("prepare", utc, None, rows, budget, {
        "protocol": hashlib.sha256(protocol.encode()).hexdigest(), "expected": DRAWS * 2,
        "conditional": design, "schedule": schedule, "sites": locations, "reveal": file_pin(reveal),
        "code": file_pin(Path(__file__)), "inputs": pins(), "prior_receipt": file_pin(SOURCE),
    })


def seal(utc):
    info, packets, budget = stage_input("seal", "prepare")
    assert info["code"] == file_pin(Path(__file__)) and info["inputs"] == pins()
    menu = verified_menu("FI30")
    rows = {}
    for packet in packets:
        try:
            budget.check()
            fits = {idx: dict(v) for idx, v in packet["fits"]}
            usual = solve_window(packet["candidates"], packet["targets"], fits, menu, packet, budget)[str(HORIZON)]
            alternative = solve_window(packet["candidates"], packet["targets"], fits, menu,
                                       {"chron": packet["minimax"], "uniform": []}, budget)[str(HORIZON)]
            rows[packet["id"]] = {"regular": usual, "minimax4": alternative["chron4"]}
        except TimeoutError:
            break
    write("seal", utc, "prepare", rows, budget)


def replay(utc):
    info, predictions, budget = stage_input("replay", "seal")
    assert info["previous"] == file_pin(receipt("prepare"))
    packets = checked_load(rows_path("prepare"), load(receipt("prepare"))["rows"])
    menu = verified_menu("FI30")
    checked = {}
    for packet in packets:
        name = packet["id"]
        if name not in predictions:
            continue
        try:
            budget.check()
            row = predictions[name]
            counts = Counter()
            audit(packet, {str(HORIZON): row["regular"]}, menu, budget, counts)
            counts.update(reenact(packet, {"minimax4": row["minimax4"]}, {"minimax4": packet["minimax"]}, menu, budget))
            checked[name] = counts
            if len(checked) % 96 == 0:
                print(f"Holdout independently replayed {len(checked)}", flush=True)
        except TimeoutError:
            break
    write("replay", utc, "seal", checked, budget)


def score(utc):
    audited, checks, budget = stage_input("score", "replay")
    sealed = load(receipt("seal"))
    prep = load(receipt("prepare"))
    assert audited["previous"] == file_pin(receipt("seal")) and sealed["previous"] == file_pin(receipt("prepare"))
    rows = checked_load(rows_path("seal"), sealed["rows"])
    packets = {p["id"]: p for p in checked_load(rows_path("prepare"), prep["rows"])}
    answers = checked_load(BULK / "holdout-reveal.json.gz", prep["reveal"])
    by_direction = {str(i): {k: Counter() for k in ("uniform4", "minimax4", "independent_replay")} for i in range(2)}
    menu = verified_menu("FI30")
    completed = set()
    for answer in answers:
        name = answer["id"]
        if name not in checks:
            continue
        try:
            budget.check()
        except TimeoutError:
            break
        verify_supply(packets[name], answer, menu)
        true, planted = answer["actual_index"], answer["planted"]
        both = rows[name]["regular"]
        assert planted in both["base"]["schedules"][1 - true]
        hold = answer["glyphs"][-1][HORIZON:HORIZON + HOLD]
        counts = by_direction[str(answer["case"])]
        counts["independent_replay"].update(checks[name])
        for label, projected in (("uniform4", both["uniform4"]), ("minimax4", rows[name]["minimax4"])):
            if both["chron4"] is None or projected is None:
                counts[label]["dose_unavailable"] += 1
                continue
            assert planted in projected["schedules"][true]
            counts[label].update(compare(projected, both["chron4"], true, hold))
        completed.add(name)
    save(RESULTS / "holdout.json", {"utc": utc, "prepare": prep, "seal": sealed, "replay": audited,
                                    "scored": len(completed), "by_direction": by_direction,
                                    "unknown": sorted(set(packets) - completed), **time_fields(budget)})
    print(f"Holdout scored {len(completed)} packets", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "seal", "replay", "score"))
    parser.add_argument("--utc", required=True)
    args = parser.parse_args()
    globals()[args.stage](args.utc)
