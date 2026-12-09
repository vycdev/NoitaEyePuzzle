"""Check static homophones for the two fixed wall clauses without decoding a continuation."""

import argparse
import itertools
import json
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from time import perf_counter

from controls import PALETTE, fill_matched_background
from crib import ARM_NAMES, FORECAST_FLOOR, SEED_WIDTH, maximum_disjoint, sources
from layout import ROOT, chartless_row_render, physical_visits, read_eyes, short_name
from separate import RAILS, canonical_values, columns_orbit, rail_indices, swap_columns

OUT = ROOT / "results/work/W430"
SEED = 20261203432
CAPS = (2, 3, 4, 83)


@dataclass(frozen=True)
class Window:
    start: int
    labels: tuple
    counts: dict
    losses: int


@dataclass(frozen=True)
class SpanPair:
    windows: tuple
    rows: tuple
    inverse: dict
    cap: int


def windows(cells, rail, source):
    observed = tuple(cells[raw] for raw in rail)
    for i in range(len(rail) - len(source) + 1):
        labels = observed[i:i + len(source)]
        counts = defaultdict(Counter)
        for glyph, token in zip(labels, source):
            counts[glyph][token] += 1
        yield Window(i, labels, counts, len(source) - sum(max(column.values()) for column in counts.values()))


def joined_loss(a, b):
    excess = 0
    for glyph in a.counts.keys() & b.counts.keys():
        left, right = a.counts[glyph], b.counts[glyph]
        excess += max(left.values()) + max(right.values()) - max((left + right).values())
    return a.losses + b.losses + excess


def literal_inverse_loss(observations):
    # Tally the largest source class per glyph by explicitly sorting the positions.
    by_glyph = sorted(observations)
    return sum(len(group) - max(Counter(token for _, token in group).values())
               for _, group_items in itertools.groupby(by_glyph, key=lambda row: row[0])
               for group in (list(group_items),))


def required_cap(inverse):
    return max(Counter(inverse.values()).values(), default=0)


def verify_tiny(rng):
    for _ in range(128):
        count = rng.randint(2, 9)
        labels = tuple(rng.randrange(5) for _ in range(count))
        source = tuple((rng.choice("ABCD"),) for _ in range(count))
        mid = rng.randrange(1, count)
        a = next(windows(labels[:mid], tuple(range(mid)), source[:mid]))
        b = next(windows(labels[mid:], tuple(range(count - mid)), source[mid:]))
        observations = tuple(zip(labels, source))
        exact = next(k for k in range(count + 1) if any(
            all(a_glyph != b_glyph or a_token == b_token
                for (a_glyph, a_token), (b_glyph, b_token) in itertools.combinations(retain, 2))
            for retain in itertools.combinations(observations, count - k)
        ))
        assert exact == joined_loss(a, b) == literal_inverse_loss(observations)
    return 128


def make_span_pair(wins, rails, lines):
    rows = tuple(
        (raw - 1, lane, clock, token, glyph)
        for lane, (win, rail, line) in enumerate(zip(wins, rails, lines))
        for clock, (raw, token, glyph) in enumerate(zip(rail[win.start:], line, win.labels))
    )
    inverse = {glyph: token for _, _, _, token, glyph in rows}
    return SpanPair(tuple(win.start for win in wins), rows, inverse, required_cap(inverse))


def local_pairs(cells, rails, lines, verify):
    candidates = [list(windows(cells, rail, line)) for rail, line in zip(rails, lines)]
    local = []
    histogram = Counter()
    caps = Counter()
    for a, b in itertools.product(*candidates):
        loss = joined_loss(a, b)
        histogram[loss] += 1
        if verify:
            observations = tuple(zip(a.labels + b.labels, lines[0] + lines[1]))
            assert loss == literal_inverse_loss(observations)
        if loss == 0:
            fit = make_span_pair((a, b), rails, lines)
            if verify:
                assert all(fit.inverse[glyph] == token for _, _, _, token, glyph in fit.rows)
            local.append(fit)
            caps[fit.cap] += 1
    return local, {
        "one_rail_fit_counts": [sum(win.losses == 0 for win in rail) for rail in candidates],
        "pair_loss_histogram": histogram,
        "cap_histogram": caps,
    }


def check_transfer(train, target, verify):
    consistent = all(train.inverse[glyph] == target.inverse[glyph]
                     for glyph in train.inverse.keys() & target.inverse.keys())
    common_cap = required_cap(train.inverse | target.inverse) if consistent else None
    seed_clocks = defaultdict(set)
    for body, _, clock, _, glyph in train.rows:
        if clock < SEED_WIDTH:
            seed_clocks[glyph].add(body)
    predictions = [0, 0]
    for body, track, clock, token, glyph in target.rows:
        if (clock >= SEED_WIDTH and body >= 24 and train.inverse.get(glyph) == token
                and seed_clocks[glyph] - {body}):
            predictions[track] += 1
    if verify:
        observations = tuple((glyph, token) for _, _, _, token, glyph in train.rows + target.rows)
        assert (literal_inverse_loss(observations) == 0) == consistent
        if consistent:
            distinct = {(token, glyph) for glyph, token in observations}
            literal_cap = max(Counter(token for token, _ in distinct).values())
            assert literal_cap == common_cap
            assert all((train.inverse | target.inverse)[glyph] == token for glyph, token in observations)
        result = [0, 0]
        for body, track, clock, token, glyph in target.rows:
            result[track] += (clock >= SEED_WIDTH and body >= 24 and any(
                previous != body and seed_clock < SEED_WIDTH and seed_token == token and seed_glyph == glyph
                for previous, _, seed_clock, seed_token, seed_glyph in train.rows
            ))
        assert result == predictions
    return common_cap, predictions


def settings():
    return itertools.product(ARM_NAMES, (RAILS, RAILS[::-1]))


def key_name(arm, assignment):
    return f"{arm}/{'A-up' if assignment == RAILS else 'B-up'}"


def analyze(packet, indices, source_by_arm, verify=False):
    names = list(packet)
    table = {}
    for arm, assignment in settings():
        local, counts = {}, {}
        for name in names:
            rails = tuple(indices[name][rail] for rail in assignment)
            local[name], counts[short_name(name)] = local_pairs(packet[name], rails, source_by_arm[arm], verify)
        edges = {cap: set() for cap in CAPS}
        checked = legal = accepted = 0
        max_forecasts = 0
        for left, right in itertools.permutations(range(len(names)), 2):
            for train, target in itertools.product(local[names[left]], local[names[right]]):
                checked += 1
                cap_req, forecasts = check_transfer(train, target, verify)
                if cap_req is None:
                    continue
                legal += 1
                max_forecasts = max(max_forecasts, sum(forecasts))
                if sum(forecasts) < FORECAST_FLOOR or not all(forecasts):
                    continue
                accepted += 1
                for cap in CAPS:
                    if cap >= cap_req:
                        edges[cap].add((min(left, right), max(left, right)))
        table[key_name(arm, assignment)] = {
            "panel": counts,
            "directed_transfers_examined_after_local_filter": checked,
            "directed_transfers_with_common_inverse": legal,
            "max_forecasts_among_common_inverses": max_forecasts,
            "directed_transfers_with_enough_forecasts": accepted,
            "edges": {cap: sorted((short_name(names[i]), short_name(names[j])) for i, j in group)
                      for cap, group in edges.items()},
            "disjoint": {cap: maximum_disjoint(group, len(names)) for cap, group in edges.items()},
        }
    best_hit = max(max(item["disjoint"].values()) for item in table.values())
    min_loss = min(min(row["pair_loss_histogram"]) for item in table.values() for row in item["panel"].values())
    return best_hit, min_loss, table


def plant_values(axes, starts, lines, chart, length):
    slots = sorted((raw, token) for rail, start, line in zip(axes, starts, lines)
                   for raw, token in zip(rail[start:], line))
    values = [None] * length
    values[1] = 66
    used = Counter()
    for raw, token in slots:
        first, second = chart[token]
        primary = second if used[token] == 1 else first
        secondary = first if primary == second else second
        values[raw] = secondary if values[raw - 1] == primary else primary
        used[token] += 1
    return values


def plant_pair(seed, arm, assignment, wrong_kind, template, indices, widths, lines):
    rng = random.Random(seed)
    types = sorted(set(lines[0] + lines[1]))
    labels = rng.sample(PALETTE, 4 * len(types))
    chart = {token: tuple(labels[2 * i:2 * i + 2]) for i, token in enumerate(types)}
    wrong_chart = {token: tuple(labels[2 * (i + len(types)):2 * (i + len(types)) + 2])
                   for i, token in enumerate(types)}
    gaps = [tuple(rng.sample(range(3, 19), 2)) for _ in range(2)]
    while gaps[1] == gaps[0]:
        gaps[1] = tuple(rng.sample(range(3, 19), 2))
    left = tuple(indices["east1"][rail] for rail in assignment)
    right = tuple(indices["west1"][rail] for rail in assignment)
    a = plant_values(left, gaps[0], lines, chart, len(template))
    b = plant_values(right, gaps[1], lines, chart, len(template))
    if wrong_kind == "switched chart":
        bad = plant_values(right, gaps[1], lines, wrong_chart, len(template))
    else:
        bad = list(b)
        learned = [(a[raw], token) for rail, gap, line in zip(left, gaps[0], lines)
                   for raw, token in zip(rail[gap:gap + SEED_WIDTH], line[:SEED_WIDTH])]
        swaps = [(raw, glyph) for rail, gap, line in zip(right, gaps[1], lines)
                 for raw, token in zip(rail[gap + SEED_WIDTH:], line[SEED_WIDTH:])
                 for glyph, other in learned if other != token and glyph not in (bad[raw - 1], bad[raw + 1])]
        raw, glyph = rng.choice(swaps)
        bad[raw] = glyph
    fill_matched_background((a,), rng)
    fill_matched_background((b, bad), rng)
    for values in (a, b, bad):
        generated = physical_visits(chartless_row_render(widths, values))
        assert tuple(visit.glyph for visit in generated) == tuple(values)
    return ({name: tuple(values) for name, values in zip(indices, (a, b))},
            {name: tuple(values) for name, values in zip(indices, (a, bad))}, gaps)


def score_controls(rng, source_by_arm):
    widths = (26, 26, 26, 26, 26, 9)
    template = physical_visits(chartless_row_render(widths, [0] * sum(widths)))
    indices = rail_indices({"east1": template, "west1": template})
    controls = []
    for arm, assignment in settings():
        lines = source_by_arm[arm]
        rails_a, rails_b = (tuple(indices[name][rail] for rail in assignment) for name in indices)
        for j in range(6):
            seed = rng.getrandbits(64)
            kind = "switched chart" if j % 2 == 0 else "crossed suffix cell"
            correct, wrong, gaps = plant_pair(seed, arm, assignment, kind, template, indices, widths, lines)
            exact = make_span_pair(
                tuple(list(windows(correct["east1"], rail, line))[i] for rail, line, i in zip(rails_a, lines, gaps[0])),
                rails_a, lines)
            actual = []
            for packet in (correct, wrong):
                target = make_span_pair(
                    tuple(list(windows(packet["west1"], rail, line))[i] for rail, line, i in zip(rails_b, lines, gaps[1])),
                    rails_b, lines)
                target_loss = literal_inverse_loss((glyph, token) for _, _, _, token, glyph in target.rows)
                if target_loss:
                    actual.append({"target_loss": target_loss, "pass": False})
                    continue
                cap, forecasts = check_transfer(exact, target, verify=True)
                actual.append({"cap": cap, "forecasts": forecasts,
                               "pass": cap is not None and cap <= 2 and sum(forecasts) >= FORECAST_FLOOR and all(forecasts)})
            assert actual[0]["cap"] == 2
            full_positive, _, _ = analyze(correct, indices, source_by_arm)
            full_wrong, _, _ = analyze(wrong, indices, source_by_arm)
            assert not actual[0]["pass"] or full_positive == 1
            controls.append({
                "seed": seed, "setting": key_name(arm, assignment), "wrong_kind": kind, "gaps": gaps,
                "positive": actual[0], "wrong": actual[1], "alternative_wrong": full_wrong != 0,
            })
    return controls


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="start timestamp reported by date -u")
    parser.add_argument("--controls-only", action="store_true")
    args = parser.parse_args()
    start = perf_counter()
    source_by_arm = sources()
    rng = random.Random(SEED)
    tiny = verify_tiny(rng)
    controls = score_controls(rng, source_by_arm)
    positive = sum(row["positive"]["pass"] for row in controls)
    wrong = sum(row["wrong"]["pass"] for row in controls)
    alt_wrong = sum(row["alternative_wrong"] for row in controls)
    print(f"tiny {tiny}, plants {positive}/24, wrong {wrong}/24, alternate wrong packets {alt_wrong}/24", flush=True)
    if args.controls_only:
        return
    assert positive >= 18 and wrong <= 2
    eyes = read_eyes()
    packet, indices = canonical_values(eyes), rail_indices(eyes)
    hit, loss, table = analyze(packet, indices, source_by_arm, verify=True)
    print(f"eye matching size {hit}, minimal inverse erasure count {loss}", flush=True)
    _, legal_swaps = columns_orbit(packet, indices)
    results = Counter()
    losses = Counter()
    for bits in itertools.product((False, True), repeat=len(legal_swaps)):
        perturbed = {name: list(values) for name, values in packet.items()}
        for use_swap, (x, y) in zip(bits, legal_swaps):
            if use_swap:
                for values in perturbed.values():
                    swap_columns(values, x, y)
        control_hit, control_loss, _ = analyze(perturbed, indices, source_by_arm)
        results[control_hit] += 1
        losses[control_loss] += 1
    denominator = sum(results.values())
    receipt = {
        "utc_start": args.utc, "seed": SEED, "small_exact_replays": tiny, "controls": controls,
        "eye_matching_size": hit, "eye_minimum_erasure": loss, "eye_settings": table,
        "orbit_size": denominator, "null_matching_size_hist": results, "null_inverse_loss_hist": losses,
        "exact_hit_tail": [sum(n for value, n in results.items() if value >= hit), denominator],
        "descriptive_inverse_loss_tail": [sum(n for value, n in losses.items() if value <= loss), denominator],
        "seconds": perf_counter() - start,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "homophones.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({key: receipt[key] for key in ("exact_hit_tail", "descriptive_inverse_loss_tail", "seconds")}))


if __name__ == "__main__":
    main()
