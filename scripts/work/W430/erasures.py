"""Certify held-out homophone compatibility after at most four erasures per panel."""

import argparse
import itertools
import json
import random
from collections import Counter, defaultdict
from time import perf_counter

from crib import FORECAST_FLOOR, SEED_WIDTH, maximum_disjoint, sources
from homophones import (OUT, check_transfer, joined_loss, key_name, literal_inverse_loss,
                        make_span_pair, plant_pair, settings, windows)
from layout import chartless_row_render, physical_visits, read_eyes, short_name
from separate import canonical_values, columns_orbit, is_legal, rail_indices, swap_columns

SEED = 20261203433
ERASURE_CAP = 4


def forecasts(train, target):
    support = [set(), set()]
    for body, lane, clock, token, glyph in target:
        if clock >= SEED_WIDTH and body >= 24 and any(
                previous != body and seed_clock < SEED_WIDTH and token == seed_token and glyph == seed_glyph
                for previous, _, seed_clock, seed_token, seed_glyph in train):
            support[lane].add(body)
    return support


def glyph_classes(train, target):
    classes = defaultdict(lambda: defaultdict(lambda: [[], []]))
    for side, observations in enumerate((train, target)):
        for row in observations:
            classes[row[4]][row[3]][side].append(row)
    return classes


def erasure_options(groups):
    choices = []
    for by_type in groups.values():
        counts = [sum(len(rows[side]) for rows in by_type.values()) for side in range(2)]
        glyph_choices = set()
        for retained_train, retained_target in by_type.values():
            saved = forecasts(retained_train, retained_target)
            glyph_choices.add((counts[0] - len(retained_train),
                               counts[1] - len(retained_target), len(saved[0]), len(saved[1])))
        choices.append(sorted(glyph_choices))
    return choices


def aggregate_lower_bound(groups):
    loss = 0
    for by_type in groups.values():
        sizes = [len(train) + len(target) for train, target in by_type.values()]
        loss += sum(sizes) - max(sizes)
    return loss


def dp_compatible(options, cap, floor):
    states = {(0, 0, 0, 0)}
    for glyph in options:
        states = {
            (a + x, b + y, min(c + z, floor), min(d + w, floor))
            for a, b, c, d in states for x, y, z, w in glyph
            if a + x <= cap and b + y <= cap
        }
        if not states:
            return False, False
    pass_forecasts = any(c and d and c + d >= floor for _, _, c, d in states)
    return True, pass_forecasts


def independent_choice_walk(groups, cap, floor):
    forced_train, forced_target = [], []
    ambiguous = []
    for by_type in groups.values():
        choices = list(by_type.values())
        if len(choices) == 1:
            a, b = choices[0]
            forced_train.extend(a)
            forced_target.extend(b)
        else:
            ambiguous.append(list(reversed(choices)))
    limit_a = sum(len(a) for options in ambiguous for a, _ in options) + len(forced_train)
    limit_b = sum(len(b) for options in ambiguous for _, b in options) + len(forced_target)
    any_legal = any_forecasts = False
    for kept in itertools.product(*reversed(ambiguous)):
        a = forced_train + [row for group_a, _ in kept for row in group_a]
        b = forced_target + [row for _, group_b in kept for row in group_b]
        if limit_a - len(a) > cap or limit_b - len(b) > cap:
            continue
        assert literal_inverse_loss((row[4], row[3]) for row in a + b) == 0
        any_legal = True
        support = forecasts(a, b)
        if all(support) and sum(map(len, support)) >= floor:
            any_forecasts = True
    return any_legal, any_forecasts


def compatible(train, target, verify, cap=ERASURE_CAP, floor=FORECAST_FLOOR):
    groups = glyph_classes(train, target)
    lower_bound = aggregate_lower_bound(groups)
    if verify:
        assert lower_bound == literal_inverse_loss((row[4], row[3]) for row in train + target)
    if lower_bound > 2 * cap:
        return "aggregate erasure bound"
    legal, predictive = dp_compatible(erasure_options(groups), cap, floor)
    if verify:
        assert (legal, predictive) == independent_choice_walk(groups, cap, floor)
    if not legal:
        return "per-panel erasure cap"
    if not predictive:
        return "insufficient retained forecasts"
    return "transfer"


def exhaustive_tiny(rng):
    histogram = Counter()
    for _ in range(128):
        sizes = (rng.randint(2, 6), rng.randint(2, 6))
        regions = [tuple((24 + i + side, i % 2, rng.randint(6, 11),
                          (rng.choice("ABC"),), rng.randrange(4)) for i in range(size))
                   for side, size in enumerate(sizes)]
        cap = rng.randint(0, 2)
        floor = rng.randint(2, 3)
        stage = compatible(*regions, verify=True, cap=cap, floor=floor)
        retained = [
            [chosen for n in range(size - cap, size + 1) for chosen in itertools.combinations(region, n)]
            for region, size in zip(regions, sizes)
        ]
        verified = False
        for a, b in itertools.product(*retained):
            if any(row[4] == other[4] and row[3] != other[3] for row, other in itertools.combinations(a + b, 2)):
                continue
            support = forecasts(a, b)
            if all(support) and sum(map(len, support)) >= floor:
                verified = True
                break
        assert verified == (stage == "transfer")
        histogram[stage] += 1
    return histogram


def filter_local(cells, rails, lines):
    prepared = [list(windows(cells, rail, line)) for rail, line in zip(rails, lines)]
    found = []
    for a, b in itertools.product(*prepared):
        if a.losses + b.losses <= ERASURE_CAP and joined_loss(a, b) <= ERASURE_CAP:
            found.append(make_span_pair((a, b), rails, lines))
    return found


def analyze(packet, indices, source_by_arm, verify):
    names = list(packet)
    results = {}
    for arm, assignment in settings():
        lines = source_by_arm[arm]
        local = {name: filter_local(packet[name], tuple(indices[name][rail] for rail in assignment), lines)
                 for name in names}
        histogram = Counter()
        edges = set()
        for i, j in itertools.permutations(range(len(names)), 2):
            for train, target in itertools.product(local[names[i]], local[names[j]]):
                status = compatible(train.rows, target.rows, verify)
                histogram[status] += 1
                if status == "transfer":
                    edges.add((min(i, j), max(i, j)))
        results[key_name(arm, assignment)] = {
            "local_counts": {short_name(name): len(rows) for name, rows in local.items()},
            "stages": histogram,
            "disjoint": maximum_disjoint(edges, len(names)),
            "edges": sorted((short_name(names[i]), short_name(names[j])) for i, j in edges),
        }
    return max(row["disjoint"] for row in results.values()), results


def planted_span(packet, name, rails, lines, gaps):
    chosen = tuple(list(windows(packet[name], rail, line))[i] for rail, line, i in zip(rails, lines, gaps))
    return make_span_pair(chosen, rails, lines)


def calibrate(rng, source_by_arm):
    controls = []
    widths = (26, 26, 26, 26, 26, 9)
    template = physical_visits(chartless_row_render(widths, [0] * sum(widths)))
    indices = rail_indices({"east1": template, "west1": template})
    for arm, assignment in settings():
        lines = source_by_arm[arm]
        rails_a, rails_b = (tuple(indices[name][rail] for rail in assignment) for name in indices)
        for replicate in range(6):
            seed = rng.getrandbits(64)
            trials = random.Random(seed)
            for attempt in range(1, 21):
                trial_seed = trials.getrandbits(64)
                correct, wrong, gaps = plant_pair(trial_seed, arm, assignment, "switched chart",
                                                  template, indices, widths, lines)
                train = planted_span(correct, "east1", rails_a, lines, gaps[0])
                target = planted_span(correct, "west1", rails_b, lines, gaps[1])
                cap, counts = check_transfer(train, target, verify=True)
                if cap is not None and sum(counts) >= FORECAST_FLOOR and all(counts):
                    break
            else:
                raise RuntimeError("no qualifying clean seed within 20 plant layouts")
            correct_support = forecasts(train.rows, target.rows)
            candidates = [row for row in target.rows if row[2] >= SEED_WIDTH and row[0] not in correct_support[row[1]]]
            trials.shuffle(candidates)
            count = 1 + replicate % ERASURE_CAP
            selected = set()
            faulty = list(correct["west1"])
            for body, _, _, token, _ in candidates[:count]:
                raw = body + 1
                options = sorted({row[4] for row in train.rows
                                  if row[3] != token and row[4] not in (faulty[raw - 1], faulty[raw + 1])})
                faulty[raw] = trials.choice(options)
                selected.add(body)
            assert len(selected) == count and is_legal(faulty)
            geometry = physical_visits(chartless_row_render(widths, faulty))
            assert tuple(visit.glyph for visit in geometry) == tuple(faulty)
            altered = planted_span({"west1": tuple(faulty)}, "west1", rails_b, lines, gaps[1])
            retained_target = tuple(row for row in altered.rows if row[0] not in selected)
            assert forecasts(train.rows, retained_target) == correct_support
            assert literal_inverse_loss((row[4], row[3]) for row in train.rows + retained_target) == 0
            positive = compatible(train.rows, altered.rows, verify=True)
            alternate = planted_span(wrong, "west1", rails_b, lines, gaps[1])
            negative = compatible(train.rows, alternate.rows, verify=True)
            controls.append({
                "seed": seed, "attempt": attempt, "child_seed": trial_seed, "setting": key_name(arm, assignment),
                "gaps": gaps, "erased_target_body": sorted(selected), "retained_seed_support": counts,
                "positive": positive, "wrong": negative,
            })
    return controls


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="start timestamp reported by date -u")
    parser.add_argument("--controls-only", action="store_true")
    args = parser.parse_args()
    started = perf_counter()
    source_by_arm = sources()
    rng = random.Random(SEED)
    tiny = exhaustive_tiny(rng)
    controls = calibrate(rng, source_by_arm)
    positives = sum(row["positive"] == "transfer" for row in controls)
    wrong = sum(row["wrong"] == "transfer" for row in controls)
    print(f"tiny {dict(tiny)}, plants {positives}/24, wrong {wrong}/24", flush=True)
    if args.controls_only:
        return
    assert positives >= 18 and wrong <= 2
    eyes = read_eyes()
    packet, indices = canonical_values(eyes), rail_indices(eyes)
    observed, table = analyze(packet, indices, source_by_arm, verify=True)
    count = sum(sum(row["stages"].values()) for row in table.values())
    print(f"Eye matching size {observed}, {count} ordered pairs after local filtering", flush=True)
    _, legal_swaps = columns_orbit(packet, indices)
    nulls = Counter()
    for use_swap in itertools.product((False, True), repeat=len(legal_swaps)):
        shuffled = {name: list(values) for name, values in packet.items()}
        for active, (x, y) in zip(use_swap, legal_swaps):
            if active:
                for values in shuffled.values():
                    swap_columns(values, x, y)
        score, _ = analyze(shuffled, indices, source_by_arm, verify=False)
        nulls[score] += 1
    receipt = {
        "utc_start": args.utc, "seed": SEED, "small_exhaustive": tiny, "controls": controls,
        "eye_matching_size": observed, "eye_settings": table,
        "column_orbit_distribution": nulls,
        "inclusive_tail": [sum(n for val, n in nulls.items() if val >= observed), sum(nulls.values())],
        "seconds": perf_counter() - started,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "erasures.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({key: receipt[key] for key in ("inclusive_tail", "seconds")}))


if __name__ == "__main__":
    main()
