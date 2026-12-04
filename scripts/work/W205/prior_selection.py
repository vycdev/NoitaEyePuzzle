"""Fit binding priorities on disjoint Kalevala lines before testing long aliases."""

import argparse
import hashlib
import itertools
from collections import Counter, defaultdict
from pathlib import Path

from anchor_selection import compare, load_inputs, reenact
from anchors import extend, rejection_slots, solve_window, trace
from common import BOOK, HOLD, SIZE, Budget, checked_load, codes, file_pin, load, oracle, save, verified_menu
from datasets import WITNESSES
from packets import index_book
from physical import literal_map
from study import BULK, NOTE, RESULTS, pins, time_fields


CAPS = {"prepare": 49, "solve": 70, "replay": 116, "score": 136}


def pairs(tokens, breaks):
    buckets = defaultdict(list)
    for i, text in enumerate(tokens):
        for start, stop in breaks:
            buckets[start, text[start:stop]].append(i)
    return {(i, j) for members in buckets.values() for i, j in itertools.combinations(members, 2)
            if tokens[i][:17] != tokens[j][:17]
            and sum(a != b for a, b in zip(tokens[i], tokens[j])) <= 2}


def training_menu(schedules, budget):
    verse, locations, _ = index_book()
    strings = sorted({verse[at:at + 25] for runo, _, _, at in locations if 20 <= runo <= 27})
    assert all(len(entry) == 25 for entry in strings)
    close = sorted(pairs(strings, ((0, 8), (8, 16), (16, 25))))
    assert set(close) == pairs(strings, ((0, 6), (6, 15), (15, 25)))
    tokens = list(map(codes, strings))
    result = {}
    for schedule in schedules:
        counts = Counter()
        fast = [trace(text, schedule) for text in tokens]
        literal = [oracle.trace(text, range(SIZE), schedule)[0] for text in tokens]
        assert fast == literal
        for i, j in close:
            budget.check()
            main = extend({}, zip(fast[j], fast[i]))
            assert main == literal_map(literal[j], literal[i])
            if main is not None:
                mask = rejection_slots(main, range(SIZE))
                assert mask == {slot for a, b in zip(literal[i], literal[j]) if a != b for slot in (a, b)}
                counts[tuple(sorted(mask))] += 1
        result[schedule] = counts
    return result, {"distinct_25_token_lines": len(tokens), "paired_candidates": len(close)}


def greedy(evidence, training, known):
    remaining = [(slot, glyph) for slot, glyph, _, _ in evidence]
    unresolved = {mask: n for mask, n in training.items() if not (set(mask) & known)}
    before = sum(unresolved.values())
    covered = 0
    supply = []
    for _ in range(min(4, len(remaining))):
        weight = Counter()
        for mask, n in unresolved.items():
            for slot in mask:
                weight[slot] += n
        pair = max(remaining, key=lambda pair: weight[pair[0]])
        remaining.remove(pair)
        supply.append(pair)
        covered += weight[pair[0]]
        unresolved = {mask: n for mask, n in unresolved.items() if pair[0] not in mask}
    assert covered + sum(unresolved.values()) == before
    return supply, before, covered


def path_at(stage, what=""):
    return BULK / (f"prior-{stage}{what}.json" + (".gz" if what else ""))


def write(stage, utc, previous, rows, budget, extra=None):
    path = path_at(stage, "-rows")
    save(path, rows)
    save(path_at(stage), {
        "utc": utc, "previous": file_pin(path_at(previous)) if previous else None,
        "rows": file_pin(path), "completed": len(rows), **time_fields(budget), **(extra or {}),
    })
    print(f"Verse prior {stage}: {len(rows)} packets, {budget.elapsed:.2f} CPU seconds", flush=True)


def prior_stage(stage, previous):
    record = load(path_at(previous))
    rows = checked_load(path_at(previous, "-rows"), record["rows"])
    return rows, Budget(used=record["used_cpu_seconds"], limit=CAPS[stage])


def prepare(utc):
    budget = Budget(limit=CAPS["prepare"])
    schedules = {tuple(row["plant_schedule"]) for row in load(WITNESSES)["records"]}
    training, census = training_menu(sorted(schedules), budget)
    menu = verified_menu("FI30")
    rows = {}
    for kind in ("history", "transfer"):
        prepared, _, audited, packets = load_inputs(kind)
        answers = checked_load(BULK / f"{kind}-reveal.json.gz", prepared["reveal"])["answers"]
        for answer in answers:
            name = answer["id"]
            if name not in audited:
                continue
            try:
                budget.check()
            except TimeoutError:
                break
            planted = answer["planted"]
            calibration = dict(dict(packets[name]["fits"])[planted])
            supplied, possible, covered = greedy(answer["selection"]["reachable"],
                                                   training[menu[planted]], set(calibration))
            rows[name] = {"supplied": supplied, "opportunity": possible, "covered": covered}
    fixed = NOTE.read_text().split("### Follow-up 8", 1)[1].split("\n## Limits", 1)[0]
    write("prepare", utc, None, rows, budget, {
        "protocol": hashlib.sha256(fixed.encode()).hexdigest(),
        "training": {**census, "supports": [{"schedule": schedule, "legal_pairs": sum(counts.values()),
                     "masks": [[mask, n] for mask, n in sorted(counts.items())]}
                    for schedule, counts in sorted(training.items())]},
        "source": file_pin(BOOK), "program": file_pin(Path(__file__)), "shared": pins(),
    })


def solve(utc):
    choices, budget = prior_stage("solve", "prepare")
    menu = verified_menu("FI30")
    rows = {}
    for kind in ("history", "transfer"):
        _, _, _, packets = load_inputs(kind)
        for name, packet in packets.items():
            if name not in choices:
                continue
            try:
                budget.check()
                horizon, wire = packet["targets"][-1]
                result = solve_window(packet["candidates"], [(horizon, wire)],
                                      {idx: dict(v) for idx, v in packet["fits"]}, menu,
                                      {"chron": choices[name]["supplied"], "uniform": []}, budget)
                rows[name] = result[str(horizon)]["chron4"]
            except TimeoutError:
                break
    write("solve", utc, "prepare", rows, budget)


def replay(utc):
    rows, budget = prior_stage("replay", "solve")
    prep = load(path_at("prepare"))
    assert load(path_at("solve"))["previous"] == file_pin(path_at("prepare"))
    candidates = checked_load(path_at("prepare", "-rows"), prep["rows"])
    menu = verified_menu("FI30")
    audited = {}
    for kind in ("history", "transfer"):
        _, _, _, packets = load_inputs(kind)
        for name, packet in packets.items():
            if name not in rows:
                continue
            try:
                budget.check()
                audited[name] = reenact(packet, {"learned4": rows[name]},
                                        {"learned4": candidates[name]["supplied"]}, menu, budget)
            except TimeoutError:
                break
    write("replay", utc, "solve", audited, budget)


def score(utc):
    audited, budget = prior_stage("score", "replay")
    prep = load(path_at("prepare"))
    cases = checked_load(path_at("prepare", "-rows"), prep["rows"])
    sealed = load(path_at("solve"))
    forecasts = checked_load(path_at("solve", "-rows"), sealed["rows"])
    completed = set()
    totals = {}
    for kind in ("history", "transfer"):
        made, saved, _, packets = load_inputs(kind)
        original = checked_load(BULK / f"{kind}-sealed.json.gz", saved["seal"])
        answers = checked_load(BULK / f"{kind}-reveal.json.gz", made["reveal"])["answers"]
        totals[kind] = {"matched": Counter(), "with_training_opportunities": Counter(), "replay": Counter(),
                        "planned": len(answers)}
        for answer in answers:
            name = answer["id"]
            if name not in audited:
                continue
            try:
                budget.check()
            except TimeoutError:
                break
            horizon, _ = packets[name]["targets"][-1]
            hold = answer["glyphs"][-1][horizon:horizon + HOLD]
            old = original[name][str(horizon)]["chron4"]
            now = forecasts[name]
            totals[kind]["replay"].update(audited[name])
            if now is not None:
                assert old is not None and answer["planted"] in now["schedules"][answer["actual_index"]]
                result = compare(now, old, answer["actual_index"], hold)
                totals[kind]["matched"].update(result)
                if cases[name]["opportunity"]:
                    totals[kind]["with_training_opportunities"].update(result)
            completed.add(name)
    save(RESULTS / "prior_selection.json", {
        "utc": utc, "prepare": prep, "solve": sealed, "replay": load(path_at("replay")),
        "by_panel": totals, "scored": len(completed), "unknown": sorted(set(audited) - completed),
        **time_fields(budget),
    })
    print(f"Verse prior scored {len(completed)} packets")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "solve", "replay", "score"))
    parser.add_argument("--utc", required=True)
    args = parser.parse_args()
    globals()[args.stage](args.utc)
