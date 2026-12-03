"""Verify minimal same-cut alias caps and adjudicate relaxed-cap exceptions."""

import argparse
from collections import Counter
from itertools import product

from common import GEN, RESULTS, STARTS, TRAIN, answer_path, digest, input_path, native, output_path
from common import read, relaxed_capacity, utc, w150, write
from fit import meet, native_windows, options
from verify import reverse_support
import hall_search
import shadows

FIXED_CPU = 12.0
WIDE_CPU = 20.0


def build():
    hall_search.NATIVE = GEN / "hall"
    hall_search.RESULTS = RESULTS
    hall_search.build()


def register():
    native.NATIVE["hall_primary"] = GEN / "hall/solve"
    native.NATIVE["hall_audit"] = GEN / "hall/audit"


def same_cuts(edition, packet):
    observed = packet["windows"]
    through = shadows.domains(observed)
    caps = w150.capacity(edition)
    limit = Counter()
    halls = []
    for increment in range(84):
        quota = dict(zip(w150.ALPHABET[edition], (value + increment for value in caps)))
        fit = shadows.matching(through, quota)
        if fit["status"] == "SAT":
            key = fit["key"]
            break
        proof = fit["hall"]
        allowed = set().union(*(set(through[glyph]) for glyph in proof["glyphs"]))
        assert allowed == set(proof["letters"])
        assert sum(quota[letter] for letter in allowed) == proof["capacity"] < len(proof["glyphs"])
        halls.append(proof)
    alias_count = Counter(key.values())
    assert set(key) == set(through)
    assert all(assigned <= quota[letter] for letter, assigned in alias_count.items())
    selector = {}
    for row in observed:
        for glyph, unit in zip(row["glyphs"], row["blocks"]):
            selection = key[glyph], glyph
            assert unit not in selector or selection == selector[unit]
            assert key[glyph] in unit
            selector[unit] = selection
    for row in observed:
        predicted = [selector[unit][1] for unit in row["blocks"]]
        assert predicted == row["glyphs"]
        cropped = row["field"][:2] + predicted + row["field"][22:]
        assert cropped[row["crop"]:row["crop"] + 22] == row["view"]
        limit["blocks"] += len(predicted)
    return dict(case=packet["case"], minimum_increment=increment, chart=key, hall=halls,
                occupied=len(key), max_occupied_per_letter=max(alias_count.values()), replayed=limit["blocks"])


def fit(windows, units, capacity, seconds):
    before = native.cpu()
    first = native.invoke("hall_primary", "feasible", "omission", units, capacity, windows, seconds / 2)
    fit1 = first["results"][0]
    routes = [fit1["status"]]
    if fit1["status"] == "SAT":
        return "SAT", fit1["key"], routes
    second = native.invoke("hall_audit", "feasible", "omission", units, capacity, windows,
                           seconds - native.cpu() + before)
    fit2 = second["results"][0]
    assert not (fit1["status"] == "UNSAT" and fit2["status"] == "SAT")
    routes.append(fit2["status"])
    if fit2["status"] == "SAT":
        return "SAT", fit2["key"], routes
    return ("UNSAT" if routes == ["UNSAT", "UNSAT"] else "UNKNOWN"), None, routes


def replay_key(windows, units, capacity, key):
    journeys = native.key_witness("omission", units, capacity, windows, key)
    rule = {}
    pools = {v: {g for g, label in enumerate(key) if label == v} for v in range(len(capacity))}
    assert all(len(pools[value]) <= count for value, count in enumerate(capacity))
    conflicts = 0
    for row, path in zip(windows, journeys):
        cursor = 0
        previous = -1
        assert len(row["glyphs"]) == len(path)
        for (block, emitted), glyph in zip(path, row["glyphs"]):
            assert block == row["source"][cursor:cursor + len(block)]
            cursor += len(block)
            label = key[glyph]
            assert 0 < len(block) <= 3 and units[label] == block[emitted]
            assert glyph in pools[label] - {previous}
            point = (block, previous)
            step = (label, glyph)
            if point in rule and step != rule[point]:
                conflicts += 1
            rule[point] = step
            previous = glyph
        assert cursor == len(row["source"])
    if not conflicts:
        for window, path in zip(windows, journeys):
            state = -1
            emitted = []
            for block, _ in path:
                letter, state = rule[block, state]
                assert units[letter] in block
                emitted.append(state)
            assert emitted == window["glyphs"]
    return dict(conflicts=conflicts, widths=[list(len(block) for block, _ in path) for path in journeys])


def arbitrary(packet, training, units, capacity):
    began = native.cpu()
    rows = [dict(view=window["view"], source="".join(window["blocks"])) for window in packet["windows"]]
    fixed = tuple(2 - row["crop"] for row in packet["windows"])
    windows = native_windows(rows, fixed)
    result, key, info = fit(windows, units, capacity, FIXED_CPU)
    recorded = dict(status=result, starts=fixed, routes=info, cpu=native.cpu() - began)
    if key:
        recorded.update(key=key, replay=replay_key(windows, units, capacity, key))
        return dict(case=packet["case"], fixed=recorded, wide=None)

    before = native.cpu()
    trained = {tuple(row["starts"]) for row in training["cells"] if row["status"] != "UNSAT"}
    local = [{start: options("omission", units, capacity, row, start) for start in STARTS} for row in rows]
    menu = sorted(product(STARTS, repeat=len(rows)),
                  key=lambda cell: (sum(a != b for a, b in zip(cell, fixed)), cell))
    counts = Counter()
    found = None
    for starts in menu:
        if native.cpu() - before > WIDE_CPU - 0.1:
            break
        if starts[:TRAIN] not in trained:
            counts["training_rejection"] += 1
            continue
        if starts == fixed:
            counts[recorded["status"]] += 1
            continue
        if meet(table[start] for table, start in zip(local, starts)) is None:
            assert reverse_support("omission", units, capacity, rows, starts) is None
            counts["local_rejection"] += 1
            continue
        words = native_windows(rows, starts)
        spent = native.cpu() - before
        outcome, chart, current = fit(words, units, capacity, min(0.60, WIDE_CPU - spent))
        counts[outcome] += 1
        if chart:
            found = dict(starts=starts, key=chart, routes=current,
                         replay=replay_key(words, units, capacity, chart))
            break
    examined = sum(counts.values())
    finish = "SAT" if found else "UNKNOWN" if examined < len(menu) or counts["UNKNOWN"] else "UNSAT"
    return dict(case=packet["case"], fixed=recorded, wide=dict(
        status=finish, found=found, candidate_count=len(menu), counted=examined, counters=dict(counts),
        cpu=native.cpu() - before,
    ))


def run():
    register()
    began = native.cpu()
    data = {}
    for edition in w150.ALPHABET:
        cases = [row for row in read(answer_path(edition)) if row["arm"] == "variable"]
        public = read(input_path(edition))
        sealed = output_path(edition, "uncertain")
        assert digest(sealed) == read(RESULTS / "seal.json")["sha256"][sealed.name]
        models = {row["id"]: row["models"]["omission"] for row in read(sealed)["rows"]}
        minima = []
        wider = []
        for packet in cases:
            result = same_cuts(edition, packet)
            assert (result["minimum_increment"] <= 1) == packet["shadow"]["within_cap"]
            minima.append(result)
            if not packet["shadow"]["within_cap"]:
                outcome = arbitrary(packet, models[packet["id"]], public["units"], relaxed_capacity(edition))
                wider.append(outcome)
                print(edition, packet["case"], outcome["fixed"]["status"],
                      outcome["wide"]["status"] if outcome["wide"] else "witness at fixed starts", flush=True)
        data[edition] = dict(minimum_counts=dict(Counter(row["minimum_increment"] for row in minima)),
                             exact=minima, revised=wider)
    write(RESULTS / "alias_limits.json", dict(time=utc(), editions=data, cpu=native.cpu() - began))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("build", "run"))
    {"build": build, "run": run}[parser.parse_args().stage]()
