"""Exhaust residual training charts to certify target rate and placement bounds."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from math import prod

from common import GEN, RESULTS, STARTS, TRAIN, WIDTH, digest, input_path, native, output_path, read, utc, w150, write

PRODUCT_CAP = 65_536
EDITION_CPU = 150.0


def train_matches(rows, starts, key, units):
    for row, start in zip(rows, starts):
        source = "".join(units[key[glyph]] for glyph in row["view"][start:start + WIDTH])
        if source != row["source"]:
            return False
    return True


def key_space(rows, cell, units, deadline):
    domains = {int(glyph): mask for glyph, mask in cell["domains"].items()}
    order = sorted(domains)
    choices = [[i for i in range(len(units)) if domains[glyph] & (1 << i)] for glyph in order]
    space = prod(map(len, choices))
    if space > PRODUCT_CAP:
        return None, space, 0
    keys = []
    for count, values in enumerate(product(*choices), 1):
        if count % 256 == 0 and native.cpu() >= deadline:
            return None, space, count
        if len(set(values)) < len(values):
            continue
        key = dict(zip(order, values))
        if train_matches(rows, cell["starts"], key, units):
            keys.append(key)
    assert keys and train_matches(rows, cell["starts"], dict(zip(order, (cell["key"][g] for g in order))), units)
    return keys, space, space


def complete(key, view, sizes, descending=False):
    counts = Counter(view)
    available = sorted(set(range(len(sizes))) - set(key.values()),
                       key=lambda value: (-sizes[value] if descending else sizes[value], value))
    unbound = sorted(set(range(len(sizes))) - key.keys(), key=lambda g: (-counts[g], g))
    filled = dict(key)
    filled.update(zip(unbound, available))
    return [filled[glyph] for glyph in range(len(sizes))]


def seal_path(edition):
    return GEN / f"attainable_{edition}_sealed.json"


def run(edition):
    began = native.cpu()
    deadline = began + EDITION_CPU - 0.1
    path = output_path(edition, "uncertain")
    assert digest(path) == read(RESULTS / "seal.json")["sha256"][path.name]
    public = read(input_path(edition))
    sealed = read(path)
    assert sealed["input_sha"] == digest(input_path(edition))
    units = public["units"]
    sizes = [len(unit) for unit in units]
    results = []
    for packet, recorded in zip(public["packets"], sealed["rows"]):
        assert packet["id"] == recorded["id"]
        rows = packet["windows"][:TRAIN]
        relevant = recorded["models"]["variable"]
        target = [[view["view"][start:start + WIDTH] for start in STARTS] for view in packet["windows"][TRAIN:]]
        state = "UNSAT"
        count = examined = 0
        cap = False
        bounds = [[[None, None] for _ in STARTS] for _ in target]
        for cell in relevant["cells"]:
            if cell["status"] == "UNSAT":
                continue
            if cell["status"] == "UNKNOWN":
                cap = True
                continue
            state = "SAT"
            if native.cpu() < deadline:
                keys, _, scans = key_space(rows, cell, units, deadline)
                examined += scans
            else:
                keys = None
            if keys is None:
                cap = True
                keys = [{g: value for g, value in enumerate(cell["key"]) if value >= 0}]
            for i, key in enumerate(keys):
                if i and i % 64 == 0 and native.cpu() >= deadline:
                    cap = True
                    break
                count += 1
                assert train_matches(rows, cell["starts"], key, units)
                for windows, known in zip(target, bounds):
                    for glyphs, extrema in zip(windows, known):
                        for k in (0, 1):
                            chart = complete(key, glyphs, sizes, bool(k))
                            width = sum(sizes[chart[g]] for g in glyphs)
                            if extrema[k] is None or (-1) ** k * width < (-1) ** k * extrema[k]["letters"]:
                                extrema[k] = dict(letters=width, key=chart, training_starts=cell["starts"])
        results.append(dict(id=packet["id"], state=state if state == "SAT" or not cap else "UNKNOWN",
                            capped=cap, assignments_scanned=examined, keys=count, bounds=bounds))
    write(seal_path(edition), dict(time=utc(), source_sha=digest(path), rows=results, cpu=native.cpu() - began))


def seal():
    paths = [seal_path(edition) for edition in w150.ALPHABET]
    write(RESULTS / "attainable_seal.json", dict(time=utc(), sha256={path.name: digest(path) for path in paths}))


def contrast(extrema):
    ranges = defaultdict(list)
    for head, formula, regular in extrema:
        lower = Fraction(20, regular[1]) - Fraction(20, formula[0])
        upper = Fraction(20, regular[0]) - Fraction(20, formula[1])
        ranges[head].append((lower, upper))
    per_head = [(sum(row[0] for row in same) / len(same), sum(row[1] for row in same) / len(same))
                for same in ranges.values()]
    return dict(heads=len(per_head), positive=sum(lower > 0 for lower, _ in per_head),
                negative=sum(upper < 0 for _, upper in per_head),
                crossing=sum(lower <= 0 <= upper for lower, upper in per_head),
                mean_interval=[float(sum(row[j] for row in per_head) / len(per_head)) for j in (0, 1)]
                if per_head else None)


def grade(edition):
    began = native.cpu()
    path = seal_path(edition)
    assert digest(path) == read(RESULTS / "attainable_seal.json")["sha256"][path.name]
    sealed = read(path)
    public = read(input_path(edition))
    primary = read(RESULTS / f"primary_{edition}.json")
    correlated = []
    all_starts = []
    aggregate = Counter()
    per_case = []
    for packet, scored, event in zip(public["packets"], primary["rows"], sealed["rows"]):
        assert event["id"] == packet["id"]
        if scored["arm"] != "variable":
            continue
        independent = []
        primary_bounds = scored["modes"]["uncertain"]["variable"]["rates"]
        for windows, original, band in zip(packet["windows"][TRAIN:], primary_bounds, event["bounds"]):
            ends = []
            for start, witnesses in enumerate(band):
                letters = []
                physical = windows["view"][start:start + WIDTH]
                for endpoint in witnesses:
                    assert endpoint is not None
                    chart = public["units"]
                    inverse = {chart[value]: label for label, value in enumerate(endpoint["key"])}
                    assert set(inverse.values()) == set(range(83))
                    reverse = {label: unit for unit, label in inverse.items()}
                    for row, left in zip(packet["windows"][:TRAIN], endpoint["training_starts"]):
                        sequence = row["view"][left:left + WIDTH]
                        pieces = [reverse[g] for g in sequence]
                        assert "".join(pieces) == row["source"]
                        assert [inverse[piece] for piece in pieces] == sequence
                    cut = [reverse[glyph] for glyph in physical]
                    assert [inverse[unit] for unit in cut] == physical
                    count = len("".join(cut))
                    assert count == endpoint["letters"]
                    letters.append(count)
                    aggregate["exact_replays"] += 1
                envelope = original["by_start"][str(start)]
                assert envelope[0] <= letters[0] <= letters[1] <= envelope[1]
                if not event["capped"]:
                    aggregate["candidate_rates_exact"] += 1
                    aggregate["candidate_rates_equal"] += envelope == letters
                    aggregate["candidate_width_shrink"] += (envelope[1] - envelope[0]) - (letters[1] - letters[0])
                ends.append(letters)
            actual = original["actual_start"]
            if not event["capped"]:
                assert ends[actual][0] <= original["actual"] <= ends[actual][1]
            assert len(ends) == 3
            aggregate["all_start_targets"] += 1
            independent.append(dict(true_start=actual, extrema=ends))
        if not event["capped"]:
            for i, observation in enumerate(scored["contrasts"]):
                a, b = independent[2 * i:2 * i + 2]
                correlated.append((observation["head"], a["extrema"][a["true_start"]],
                                   b["extrema"][b["true_start"]]))
                all_starts.append((observation["head"],
                                   [min(x[0] for x in a["extrema"]), max(x[1] for x in a["extrema"])],
                                   [min(x[0] for x in b["extrema"]), max(x[1] for x in b["extrema"])]))
        per_case.append(dict(case=scored["case"], keys=event["keys"], examined=event["assignments_scanned"],
                             capped=event["capped"], rates=independent))
    write(RESULTS / f"attainable_{edition}.json", dict(
        time=utc(), fit_cpu=sealed["cpu"], audit_cpu=native.cpu() - began, total=dict(aggregate),
        true_start_contrast=contrast(correlated), all_start_contrast=contrast(all_starts), cases=per_case,
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("run", "seal", "grade"))
    parser.add_argument("edition", nargs="?", choices=w150.ALPHABET)
    args = parser.parse_args()
    if args.stage == "seal":
        seal()
    else:
        {"run": run, "grade": grade}[args.stage](args.edition)
