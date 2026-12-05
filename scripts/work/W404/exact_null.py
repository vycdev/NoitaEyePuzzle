"""Count the full two-arm conditional tail-class null without Monte Carlo."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from itertools import permutations, product
import json
from random import Random
from time import perf_counter

import closing_controls as controls
import replay
import screen


@dataclass(frozen=True)
class Spec:
    arm: str
    head: int
    start: int
    end: int
    head_text: str
    tail_text: str
    minimum: int
    last_width: int


class CountCap(Exception):
    pass


def add_votes(a, b, caps):
    return tuple(min(x + y, maximum) for x, y, maximum in zip(a, b, caps))


def group_distribution(group, boundaries, events, caps):
    # Columns with identical edge contributions are interchangeable. Keep their
    # distinct labels in the count by multiplying by the remaining capacity.
    def edge(source, target):
        if target in boundaries.get(source, ()):
            return None
        votes = []
        for head, requirements in events:
            known = head.get(target)
            wants = requirements.get(source)
            if known is None or wants is None:
                votes.extend((0, 0))
            elif known == wants[0]:
                votes.extend(wants[1:])
            else:
                return None
        return tuple(votes)

    signatures = Counter(tuple(edge(source, target) for source in group) for target in group)
    columns = tuple(signatures)
    capacities = tuple(signatures.values())
    choices = [tuple((i, column[j]) for i, column in enumerate(columns) if column[j] is not None)
               for j in range(len(group))]
    choices.sort(key=lambda row: sum(capacities[column] for column, _ in row))
    states = 0

    @lru_cache(maxsize=None)
    def count(i, remaining):
        nonlocal states
        states += 1
        if states > 250000:
            raise CountCap("group assignment DP exceeded 250,000 states")
        if i == len(group):
            return {tuple(0 for _ in caps): 1}
        counts = Counter()
        for column, votes in choices[i]:
            possible = remaining[column]
            if possible:
                rest = remaining[:column] + (possible - 1,) + remaining[column + 1:]
                for later, multiplicity in count(i + 1, rest).items():
                    counts[add_votes(votes, later, caps)] += possible * multiplicity
        return counts

    result = count(0, capacities)
    count.cache_clear()
    return result, states


def invariant_events(wire, specs):
    events = []
    for spec in specs:
        head = {}
        close = {}
        if not screen.bind(wire[spec.head : spec.head + len(spec.head_text)], spec.head_text, head):
            continue
        tail = wire[spec.start : spec.end]
        if not screen.bind(tail, spec.tail_text, close):
            continue
        totals = Counter(tail)
        terminal = set(tail[-spec.last_width:])
        events.append((spec, head, {g: (c, totals[g], int(g in terminal)) for g, c in close.items()}))
    return events


def assignments(wire, movable, groups, events):
    active = {g for group in groups for g in group}
    forbidden = defaultdict(set)
    for i, (a, b) in enumerate(zip(wire, wire[1:])):
        if (i in movable) != (i + 1 in movable):
            changed, fixed = (a, b) if i in movable else (b, a)
            forbidden[changed].add(fixed)
    bounds = tuple(limit for spec, _, _ in events for limit in (spec.minimum, 1))
    fixed_votes = []
    for _, head, closing in events:
        forecasts = 0
        terminal = 0
        for glyph in (closing.keys() & head.keys()) - active:
            letter, votes, last = closing[glyph]
            if head[glyph] != letter:
                return 0, 0
            forecasts += votes
            terminal |= last
        fixed_votes.extend((forecasts, terminal))
    total = {add_votes(fixed_votes, (0,) * len(bounds), bounds): 1}
    states_max = 0
    for group in groups:
        counts, states = group_distribution(group, forbidden, [(h, c) for _, h, c in events], bounds)
        states_max = max(states_max, states)
        combined = Counter()
        for prefix, before in total.items():
            for suffix, after in counts.items():
                combined[add_votes(prefix, suffix, bounds)] += before * after
        total = combined
    return total.get(bounds, 0), states_max


def panel_distribution(wire, movable, groups, specs):
    events = invariant_events(wire, specs)
    if len(events) > 4:
        raise CountCap("more than four invariant-eligible placements on a panel")
    masks = range(1 << len(events))
    intersect = {}
    high_water = 0
    for mask in masks:
        subset = [row for i, row in enumerate(events) if (mask >> i) & 1]
        intersect[mask], states = assignments(wire, movable, groups, subset)
        high_water = max(high_water, states)
    counts = Counter()
    for mask in masks:
        exactly = sum(intersect[superset] * (-1 if bin(superset ^ mask).count("1") % 2 else 1)
                      for superset in masks if (superset & mask) == mask)
        assert exactly >= 0
        present = {row[0].arm for i, row in enumerate(events) if (mask >> i) & 1}
        if exactly:
            counts[(int("linked" in present), int("crossed" in present))] += exactly
    assert sum(counts.values()) == intersect[0] and intersect[0] > 0
    return counts, len(events), high_water


def concrete_hit(wire, spec):
    head = wire[spec.head : spec.head + len(spec.head_text)]
    tail = wire[spec.start : spec.end]
    head_tail = head + tail
    literal = spec.head_text + spec.tail_text
    labels = {(g, c) for g, c in zip(head_tail, literal)}
    if len(labels) != len(set(head_tail)):
        return False
    matches = tuple(i for i, glyph in enumerate(tail) if glyph in head)
    return len(matches) >= spec.minimum and any(i >= len(tail) - spec.last_width for i in matches)


def brute_panel(wire, blocks, union, specs):
    equality = controls.partition(wire[i] for i in union)
    choices = [set(permutations(wire[a:b])) for a, b in blocks]
    votes = Counter()
    for draw in product(*choices):
        candidate = list(wire)
        for (start, end), permuted in zip(blocks, draw):
            candidate[start:end] = permuted
        if screen.has_double(candidate) or controls.partition(candidate[i] for i in union) != equality:
            continue
        present = {spec.arm for spec in specs if concrete_hit(candidate, spec)}
        votes[(int("linked" in present), int("crossed" in present))] += 1
    return votes


def tiny():
    rng = Random(4047266399)
    stats = Counter()
    for case in range(66):
        wire = [rng.randrange(6)]
        for _ in range(8):
            wire.append(rng.choice([g for g in range(6) if g != wire[-1]]))
        blocks = ((4, 5), (5, 8), (8, 9))
        if case < 64:
            specs = tuple(Spec(arm, 0, start, start + 4, "ABC", "".join(rng.choices("ABCD", k=4)), 2, 1)
                          for arm, start in (("linked", 4), ("crossed", 5)))
        else:
            wire = [0, 1, 2, 3, 0, 1, 2, (4 if case == 64 else 5), 0]
            specs = (Spec("linked", 0, 4, 8, "ABC", "ABCD", 2, 2),
                     Spec("crossed", 0, 5, 9, "ABC", "BCDA", 2, 1))
        union = tuple(range(4, 9))
        groups = controls.shape_groups(wire, blocks, union)
        actual, _, _ = panel_distribution(wire, set(union), groups, specs)
        brute = brute_panel(wire, blocks, union, specs)
        assert actual == brute, (case, actual, brute)
        if case >= 64:
            assert actual[(1, 1)] > 0 and actual[(0, 0)] > 0
        stats.update(brute.keys())
    return [[*votes, count] for votes, count in sorted(stats.items())]


def packet_distribution(packet, menu, blocks):
    plan = controls.plans(packet, menu, blocks)
    counts = {(0, 0): 1}
    census = []
    for i, (panel, (_, movable, groups)) in enumerate(zip(packet, plan)):
        specs = [Spec(row.arm, row.head, row.start, row.end, screen.HEAD, screen.TAILS[row.arm], 10, 13)
                 for row in menu if row.panel == i]
        local, candidate_count, high_water = panel_distribution(panel.glyphs, set(movable), groups, specs)
        combined = Counter()
        for before, previous in counts.items():
            for now, multiplicity in local.items():
                combined[add_votes(before, now, (2, 2))] += previous * multiplicity
        counts = combined
        census.append({"panel": screen.NAMES[i], "eligible": candidate_count, "dp_states_max": high_water,
                       "counts": [[*k, n] for k, n in sorted(local.items())]})
    numerator = sum(count for score, count in counts.items() if max(score) >= 2)
    denominator = sum(counts.values())
    probability = Fraction(numerator, denominator)
    return {"q": float(probability), "exact_counts": [probability.numerator, probability.denominator],
            "panels": census}


def main(utc):
    started = perf_counter()
    checked = tiny()
    eye, records = screen.load_csv()
    replay.audit_carriers(records, eye)
    menu = screen.placements(eye)
    blocks = screen.null_blocks(eye, menu)
    palette = sorted({g for panel in eye for g in panel.glyphs})
    prior = json.loads((screen.ROOT / "results/work/W404/closing_controls.json").read_text(encoding="utf-8"))
    rows = []
    for case in prior["case_receipts"]:
        index = case["case"]
        (plant, exact, keys), _ = screen.generate_pair(eye, menu, palette, index)
        crossed, _, _ = controls.matched_cross(plant, exact, keys, menu, palette, Random(404626600 + index))
        row = {"case": index}
        for arm, packet in (("linked", plant), ("crossed", crossed)):
            try:
                row[arm] = packet_distribution(packet, menu, blocks)
            except CountCap as ex:
                row[arm] = {"unknown": str(ex)}
            row[arm]["monte_carlo_exceed"] = case[arm + "_null"]["exceed"]
        rows.append(row)
    receipt = {"utc": utc, "tiny_fixtures": 66, "tiny_patterns": checked, "rows": rows,
               "runtime_seconds": perf_counter() - started}
    output = screen.ROOT / "results/work/W404/exact_null.json"
    output.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    for arm in ("linked", "crossed"):
        q = [row[arm]["q"] for row in rows if "q" in row[arm]]
        print(arm, "completed", len(q), "conditional tail range", (min(q), max(q)) if q else None)
    print("runtime", receipt["runtime_seconds"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="UTC timestamp from date -u")
    main(parser.parse_args().utc)
