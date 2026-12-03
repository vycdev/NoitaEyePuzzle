"""Register on the front and test the same coordinates on an unseen tail."""

import argparse
import json
import random
import signal
from collections import Counter
from pathlib import Path
from time import perf_counter

import aliases
import register as run
from phase import CUBE, TRACTS, literal_replay, phase_protocol, physical_wires, shifted_weave
from scripts.work.W154.replay import describe, replay_scores, within


TITLE = "### Follow-up 7 — Predict copy registration in an unopened continuation"
FRONTS = run.WORK / "continuation_fronts.json"
TAILS = run.WORK / "continuation_tails.json"
TRUTH = run.WORK / "continuation_truth.json"
SELECTED = run.WORK / "continuation_registrations.json"
SCORED = run.WORK / "continuation_scores.json"


def copy_both(source):
    for row, (a, b, width) in enumerate(TRACTS, 1):
        source[row][b:b + width] = source[0][a:a + width]


def draw(seed, absent, periods):
    rng = random.Random(seed)
    bank = rng.sample(CUBE, 27)
    front = [[rng.choice(bank) for _ in range(26)] for _ in range(3)]
    linked = [[rng.choice(bank) for _ in range(26)] for _ in range(3)]
    copy_both(front)
    copy_both(linked)
    one_copy = [row.copy() for row in linked]
    order = random.Random(seed + 400000).sample(bank, len(bank))
    cycle = dict(zip(order, order[1:] + order[:1]))
    a, b, width = TRACTS[absent - 1]
    one_copy[absent][b:b + width] = [cycle[cell] for cell in linked[0][a:a + width]]
    sources = (front, linked, one_copy)
    woven = [[shifted_weave(row, period, 0) for row, period in zip(source, periods)] for source in sources]
    used = set(cell for sheet in woven for row in sheet for cell in row)
    if len(used) > 83:
        return None, len(used)
    rng = random.Random(seed + 200000)
    chart = sorted(used) + rng.sample([cell for cell in CUBE if cell not in used], 83 - len(used))
    rng.shuffle(chart)
    codebook = {cell: label for label, cell in enumerate(chart)}
    cipher = [[[codebook[cell] for cell in row] for row in sheet] for sheet in woven]
    return (cipher, chart, sources), len(used)


def generate():
    data = []
    draws = []
    for setting, periods in enumerate(run.SETTINGS):
        accepted = 0
        low = 125
        high = 0
        largest_legal = 0
        for offset in range(5000):
            seed = 2026120319000 + setting * 10000 + offset
            absent = 2 - accepted % 2
            result, occupied = draw(seed, absent, periods)
            low = min(low, occupied)
            high = max(high, occupied)
            if result is None:
                continue
            cipher, chart, sources = result
            data.append((cipher, {"seed": seed, "period_idx": setting, "absent": absent,
                                  "chart": chart, "sources": sources, "used": occupied}))
            accepted += 1
            largest_legal = max(largest_legal, occupied)
            if accepted == 16:
                break
        draws.append({"period_idx": setting, "accepted": accepted, "attempts": offset + 1,
                      "min_used": low, "max_used": high, "largest_legal": largest_legal})
    random.Random(2026120318999).shuffle(data)
    run.write(FRONTS, [{"id": n, "rows": cipher[0]} for n, (cipher, _) in enumerate(data)])
    run.write(TAILS, [{"id": n, "rows": cipher[1:]} for n, (cipher, _) in enumerate(data)])
    run.write(TRUTH, {"draws": draws, "packets": [{"id": n, **truth} for n, (_, truth) in enumerate(data)]})
    return {"draws": draws}


def select():
    fronts = run.read(FRONTS)
    index = aliases.alias_index()
    index_replay = aliases.replay_alias_index(index)
    rows = [{"id": packet["id"], **aliases.seal_packet(packet["rows"], index)} for packet in fronts]
    run.write(SELECTED, {"front_sha256": run.digest(FRONTS), "protocol_sha256": phase_protocol(TITLE),
                         "index_replay": index_replay, "packets": rows})
    return {"registration_hypotheses": len(rows) * sum(map(len, index))}


def score():
    freeze = run.read(SELECTED)
    assert freeze["front_sha256"] == run.digest(FRONTS)
    assert freeze["protocol_sha256"] == phase_protocol(TITLE)
    results = []
    tails = run.read(TAILS)
    assert len(tails) == len(freeze["packets"])
    for forms, registration in zip(tails, freeze["packets"]):
        assert forms["id"] == registration["id"]
        windows = [choice[2] if choice else None for choice in registration["narrow"]]
        results.append({"id": forms["id"], "scores": [run.score_windows(rows, windows) for rows in forms["rows"]]})
    run.write(SCORED, {"tail_sha256": run.digest(TAILS), "selected_sha256": run.digest(SELECTED),
                       "packets": results})
    return {"tail_closure_stages": len(results) * 2 * len(run.SETTINGS) * 3}


def evaluate():
    fronts, tails, truth, freeze, scored = map(run.read, (FRONTS, TAILS, TRUTH, SELECTED, SCORED))
    assert freeze["front_sha256"] == run.digest(FRONTS)
    assert freeze["protocol_sha256"] == phase_protocol(TITLE)
    assert scored["tail_sha256"] == run.digest(TAILS)
    assert scored["selected_sha256"] == run.digest(SELECTED)
    index = aliases.alias_index()
    assert aliases.replay_alias_index(index) == freeze["index_replay"]
    records = []
    witnesses = []
    tally = {"front": Counter(), "linked": Counter(), "one_copy": Counter()}

    for front, tail, expected, proposal, result in zip(fronts, tails, truth["packets"],
                                                       freeze["packets"], scored["packets"]):
        i = front["id"]
        assert i == tail["id"] == expected["id"] == proposal["id"] == result["id"]
        periods = run.SETTINGS[expected["period_idx"]]
        setting = expected["period_idx"]
        wires = [physical_wires(period, 0) for period in periods]
        chart = list(map(tuple, expected["chart"]))
        assert len(chart) == len(set(chart)) == 83 and set(chart) <= set(CUBE)
        observed_sheets = [front["rows"], *tail["rows"]]
        used = set(label for sheet in observed_sheets for row in sheet for label in row)
        assert len(used) == expected["used"] <= 83
        for k, (rows, plain) in enumerate(zip(observed_sheets, expected["sources"])):
            literal_replay(rows, chart, plain, wires)
            for n, (a, b, width) in enumerate(TRACTS, 1):
                left = plain[0][a:a + width]
                right = plain[n][b:b + width]
                if k != 2 or n != expected["absent"]:
                    assert left == right
                else:
                    assert all(x != y for x, y in zip(left, right))
                    mapping = {tuple(x): tuple(y) for x, y in zip(left, right)}
                    assert len(set(mapping.values())) == len(set(map(tuple, left)))
                    assert [mapping[tuple(x)] for x in left] == list(map(tuple, right))
        aliases.verify_options(front["rows"], proposal, index)
        windows = [choice[2] if choice else None for choice in proposal["narrow"]]
        statuses = {}
        front_legs = [within(window, master) for window, master in zip(windows, TRACTS)]
        tally["front"]["packets"] += 1
        tally["front"]["both_selected"] += all(windows)
        tally["front"]["both_correct"] += all(front_legs)
        for k, (arm, observed) in enumerate(zip(("linked", "one_copy"), tail["rows"])):
            checks, paths = replay_scores(observed, windows, chart, expected=result["scores"][k])
            witnesses.extend({"id": i, "arm": arm, **path} for path in paths)
            status = describe(checks)
            statuses[arm] = status
            survived = status["union"]
            correct = [flag and (arm == "linked" or n != expected["absent"])
                       for n, flag in enumerate(front_legs, 1)]
            record = tally[arm]
            record["packets"] += 1
            record["qualified"] += all(correct) and survived == [setting]
            record["proper_subset"] += all(windows) and 0 < len(survived) < 3
            record["all_rejected"] += not survived
            record["unique_wrong"] += len(survived) == 1 and survived != [setting]
            record["true_survived"] += setting in survived
            record["row1_unique_true"] += status["row1"] == [setting]
            record["row2_unique_true"] += status["row2"] == [setting]
            new = (set(status["row1"]) - set(survived)) - {setting}
            record["linked_dual_and_new_rival"] += all(correct) and setting in survived and bool(new)
            for n, is_correct in enumerate(correct):
                if is_correct:
                    assert checks[setting]["mismatches"][n] == 0
                    record["correct_truth_exclusions"] += checks[setting]["reject"][n]
            if all(correct):
                record["correct_truth_exclusions"] += checks[setting]["reject"][2]
        records.append({"id": i, "seed": expected["seed"], "period": setting, "absent": expected["absent"],
                        "windows": windows, "correct_front": front_legs, "tail_survivors": statuses,
                        "shared_chart_used": len(used)})

    assert len(records) == len(fronts) == len(tails) == len(truth["packets"]) == len(freeze["packets"])
    qualified = (all(draw["accepted"] == 16 for draw in truth["draws"])
                 and tally["linked"]["qualified"] >= 44 and tally["one_copy"]["proper_subset"] <= 4
                 and not (tally["linked"]["correct_truth_exclusions"]
                          or tally["one_copy"]["correct_truth_exclusions"]))
    report = {"qualified": qualified, "summary": tally, "draws": truth["draws"],
              "positions_reencoded": len(records) * 3 * 3 * 26,
              "records": records, "path_certificates": witnesses,
              "protocol_sha256": phase_protocol(TITLE), "pins": {path.name: run.digest(path) for path in
                       (FRONTS, TAILS, TRUTH, SELECTED, SCORED, Path(__file__))}}
    run.write(run.ROOT / "results/work/W154/continuation.json", report)
    return {key: report[key] for key in ("qualified", "summary", "draws", "positions_reencoded")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "select", "score", "evaluate"))
    args = parser.parse_args()
    signal.alarm(300)
    started = perf_counter()
    tasks = {"generate": generate, "select": select, "score": score, "evaluate": evaluate}
    result = tasks[args.stage]()
    print(json.dumps({**result, "seconds": perf_counter() - started}, indent=2))


if __name__ == "__main__":
    main()
