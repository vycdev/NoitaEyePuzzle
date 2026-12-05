"""Exact and independently replayed glyph-replacement distances for W325."""

import json
import math
import random
from collections import Counter
from itertools import permutations, product
from time import perf_counter

from scripts.work.W306 import distance as assignment
from scripts.work.W325 import replay, screen


SEED = 3257000


def minimum(text, observed, start):
    """Optimize each phase independently and return the exact distance and witness."""
    assert len(text) == len(observed)
    repaired = list(observed)
    total = 0
    for phase in (0, 1):
        begin = (phase - start) % 2
        indices = tuple(range(begin, len(text), 2))
        letters = {char: i for i, char in enumerate(sorted(set(text[begin::2])))}
        counts = Counter((letters[text[k]], observed[k]) for k in indices)
        retained, chart = assignment.match(len(letters), counts)
        assert retained == assignment.independent_match(counts, len(letters))
        total += len(indices) - retained
        for k in indices:
            repaired[k] = chart[letters[text[k]]]
    changed = [i + start for i, (a, b) in enumerate(zip(observed, repaired)) if a != b]
    assert total == len(changed)
    return total, repaired, changed


def small_matrices():
    cases = 0
    for values in product(range(3), repeat=6):
        weights = {(i, j): values[3 * i + j] for i, j in product(range(2), range(3))
                   if values[3 * i + j] > 0}
        answer = max(values[j] + values[3 + k] for j, k in permutations(range(3), 2))
        primary, _ = assignment.match(2, weights)
        assert primary == answer == assignment.independent_match(weights, 2)
        cases += 1
    return cases


def supplied_cases(head, tails):
    rng = random.Random(SEED)
    cases = []
    for v, edits, draw in product(range(3), range(4), range(2)):
        text = head + "".join(tails[v])
        start = rng.randrange(120)
        ranks = sorted(set(text))
        charts = [dict(zip(ranks, rng.sample(screen.LABELS, len(ranks)))) for _ in range(2)]
        original = screen.encode(text, charts, start, 2)
        groups = {}
        for i, letter in enumerate(text, start):
            groups.setdefault((i % 2, letter), []).append(i)
        choices = [indices for indices in groups.values() if len(indices) >= edits + 2]
        changed = sorted(rng.sample(rng.choice(choices), edits))
        damaged = list(original)
        fresh = sorted(set(screen.LABELS) - {g for table in charts for g in table.values()})
        for i, glyph in zip(changed, rng.sample(fresh, edits)):
            damaged[i - start] = glyph
        cost, repaired, found = minimum(text, damaged, start)
        assert cost == edits and found == changed and tuple(repaired) == original
        replay.read_exact(text, repaired, 2, start)
        cases.append((v, edits, draw, start, changed))
    return cases


def independent_triple(legs):
    """Min-plus dynamic programming with one optional placement per body."""
    dp = {0: (0, 1)}
    for panel in replay.BODY_ORDER:
        next_panel = dp.copy()
        for (body, _, variant), edit in legs.items():
            if body != panel:
                continue
            bit = 1 << variant
            for mask, (cost, count) in dp.items():
                if bit & mask:
                    continue
                dest = mask | bit
                total = cost + edit
                previous = next_panel.get(dest)
                if previous is None or total < previous[0]:
                    next_panel[dest] = (total, count)
                elif total == previous[0]:
                    next_panel[dest] = (previous[0], previous[1] + count)
        dp = next_panel
    return dp[7]


def triple(legs):
    pools = {}
    for key, cost in legs.items():
        panel, start, variant = key
        bucket = pools.get((panel, variant))
        if bucket is None or cost < bucket[0]:
            pools[panel, variant] = (cost, [start])
        elif cost == bucket[0]:
            bucket[1].append(start)
    costs = []
    for panels in permutations(replay.BODY_ORDER, 3):
        if not all((panel, v) in pools for v, panel in enumerate(panels)):
            continue
        subtotal = [pools[panel, v] for v, panel in enumerate(panels)]
        score = sum(cost for cost, _ in subtotal)
        ways = math.prod(len(starts) for _, starts in subtotal)
        witness = [(panel, min(starts), v) for v, (panel, (_, starts)) in
                   enumerate(zip(panels, subtotal))]
        costs.append((score, ways, witness))
    best = min(row[0] for row in costs)
    winners = [row for row in costs if row[0] == best]
    ties = sum(row[1] for row in winners)
    assert (best, ties) == independent_triple(legs)
    return best, ties, winners[0][2]


def witness(legs, head, tails, stage, bodies, frames, minima):
    records = []
    for panel, start, v in legs:
        text = head if stage == "head" else head + "".join(tails[v])
        glyphs = bodies[panel][start:start + len(text)]
        distance, repaired, changed = minimum(text, glyphs, start)
        assert distance == minima[panel, start, v]
        assert [frames[panel][i + 1]["value"] for i in range(start, start + len(text))] == list(glyphs)
        assert replay.read_exact(text, repaired, 2, start) == len(text)
        changes = [{"cell": i, "before": frames[panel][i + 1]["value"],
                    "triad": frames[panel][i + 1]["coordinates"], "after": repaired[i - start]}
                   for i in changed]
        assert all(g["after"] != g["before"] for g in changes)
        records.append(dict(panel=panel, start=start, variant=v, distance=distance,
                            changes=changes, would_have_adjacent_double=any(
                                a == b for a, b in zip(repaired, repaired[1:]))))
    return records


def main():
    started = perf_counter()
    matrices = small_matrices()
    primary = json.loads((screen.OUT / "SCREEN.json").read_text(encoding="utf-8"))
    head, tails, _ = replay.book_text(primary["source"])
    controls = supplied_cases(head, tails)
    bodies, frames = replay.physical_data()
    registered = {tuple(key) for key, _ in primary["registrations"]}
    results = {}
    for stage in ("head", "full"):
        minima = {}
        cache = {}
        for panel, body in bodies.items():
            for v, tail in enumerate(tails):
                whole = head + "".join(tail)
                for start in range(len(body) - len(whole) + 1):
                    text = head if stage == "head" else whole
                    key = (panel, start, text)
                    if key not in cache:
                        cache[key] = minimum(text, body[start:start + len(text)], start)[0]
                    minima[panel, start, v] = cache[key]
        for scope in ("registered", "all"):
            subset = {key: value for key, value in minima.items()
                      if scope == "all" or key[:2] in registered}
            d, ties, closest = triple(subset)
            singles = []
            for v in range(3):
                counts = Counter(cost for key, cost in subset.items() if key[2] == v)
                singles.append(dict(min_edit=min(counts), ties=counts[min(counts)],
                                    counts=sorted(counts.items())))
            results[stage + "/" + scope] = dict(min_edit=d, minimizers=ties,
                                                eligible_legs=len(subset), single_minima=singles,
                                                witness=witness(closest, head, tails, stage, bodies,
                                                                frames, minima))
            print(stage, scope, d, ties, len(subset), [x["min_edit"] for x in singles], flush=True)
    receipt = dict(small_exhaustive=matrices, edit_controls=controls, results=results,
                   wall_seconds=perf_counter() - started)
    screen.dump(screen.OUT / "EDIT_BOUND.json", receipt)
    print(receipt["wall_seconds"])


if __name__ == "__main__":
    main()
