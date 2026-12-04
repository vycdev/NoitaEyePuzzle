"""Exact number of disputed cell pairs needed to rescue a repeat-rich border."""

import argparse
import base64
import json
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from random import Random
from time import perf_counter

import relaxed
import replay
from screen import (CAP, LENGTHS, OUT, PANELS, geometry, load_atlas, qualifies, repeat_free, repeats,
                    synthetic_body, write_json)

NO_WITNESS = (35, 70, 0)


def disjoint(edges):
    return len({a for a, _ in edges}) == len(edges) == len({b for _, b in edges})


def max_matching(edges):
    options = defaultdict(list)
    for (a, b), weight in edges.items():
        options[a].append((b, weight))
    names = sorted(options, key=lambda a: (len(options[a]), a))
    names_on_right = sorted({b for _, b in edges})
    bits = {b: 1 << i for i, b in enumerate(names_on_right)}
    needed = [0] * (len(names) + 1)
    for i in range(len(names) - 1, -1, -1):
        needed[i] = needed[i + 1]
        for b, _ in options[names[i]]:
            needed[i] |= bits[b]

    @lru_cache(maxsize=None)
    def suffix(i, unavailable):
        if i == len(names):
            return 0, ()
        a = names[i]
        best = suffix(i + 1, unavailable & needed[i + 1])
        for b, weight in options[a]:
            if unavailable & bits[b] == 0:
                scored, rest = suffix(i + 1, (unavailable | bits[b]) & needed[i + 1])
                best = max(best, (scored + weight, ((a, b), *rest)))
        return best

    return suffix(0, 0)


def minimum(left, right, keep_at_least=12):
    counts = Counter(zip(left, right))
    repeats_in_alignment = sorted(edge for edge, count in counts.items() if count >= 2)
    if len(repeats_in_alignment) < 2:
        return None
    evidence = [pair for pair in combinations(repeats_in_alignment, 2)
                if sum(counts[edge] for edge in pair) >= 5 and disjoint(pair)]
    evidence.extend(triplet for triplet in combinations(repeats_in_alignment, 3) if disjoint(triplet))
    best = (0, ())
    for forced in evidence:
        source, target = map(set, zip(*forced))
        leftover = {edge: count for edge, count in counts.items() if edge[0] not in source and edge[1] not in target}
        extra, matching = max_matching(leftover)
        best = max(best, (sum(counts[edge] for edge in forced) + extra, tuple(sorted((*forced, *matching)))))
    retained, matching = best
    if retained < keep_at_least:
        return None
    chosen = set(matching)
    removed = [i for i, pair in enumerate(zip(left, right)) if pair not in chosen]
    h = [x for i, x in enumerate(left) if i not in removed]
    t = [x for i, x in enumerate(right) if i not in removed]
    assert len(removed) == len(left) - retained
    assert replay.equality_set(h) == replay.equality_set(t)
    assert qualifies(replay.repeated_metrics(h, replay.equality_set(h)))
    return removed


def literal_minimum(left, right, budget, min_keep):
    if not (qualifies(repeats(left)) and qualifies(repeats(right))):
        return None
    n = len(left)
    h, t = replay.equality_set(left), replay.equality_set(right)
    conflicts = h ^ t
    incidence = [set() for _ in range(n)]
    for x, y in conflicts:
        incidence[x].add((x, y))
        incidence[y].add((x, y))
    for k in range(min(budget, n - min_keep) + 1):
        for removed in combinations(range(n), k):
            if any(conflict not in set().union(*(incidence[j] for j in removed)) for conflict in conflicts):
                continue
            keep = set(range(n)).difference(removed)
            head_equal = {(a, b) for a, b in h if a in keep and b in keep}
            if qualifies(replay.repeated_metrics(left, head_equal)):
                return k
    return None


def tiny_audit():
    rng = Random(24707)
    results = Counter()
    for i in range(300):
        n = 5 + i % 7
        left = [rng.randrange(4)]
        for _ in range(n - 1):
            left.append(rng.choice([x for x in range(4) if x != left[-1]]))
        if i % 3:
            chart = rng.sample(range(8), 4)
            right = [chart[x] for x in left]
            for j in rng.sample(range(n), i % 5):
                forbid = right[max(0, j - 1):j] + right[j:j + 2]
                right[j] = rng.choice([x for x in range(8) if x not in forbid])
        else:
            right = [rng.randrange(4)]
            for _ in range(n - 1):
                right.append(rng.choice([x for x in range(4) if x != right[-1]]))
        assert repeat_free(left) and repeat_free(right)
        brute = literal_minimum(left, right, n, 5)
        checked = minimum(left, right, 5)
        assert brute == (None if checked is None else len(checked))
        results[brute if brute is not None else "unsupported"] += 1
    assert results[2] and results["unsupported"] and results[0]
    return dict(pairs=sum(results.values()), counts=sorted((str(k), count) for k, count in results.items()))


def packet(bodies, menu, check_eyes=False):
    certificates = []
    best, best_anchor, best_legs = NO_WITNESS, None, []
    for anchor, legs in zip(relaxed.ANCHORS, menu):
        per_panel = []
        for name, body, windows in zip(PANELS, bodies, legs):
            by_panel = None
            for width, h, t in windows:
                left, right = body[h], body[t]
                removed = minimum(left, right)
                distance = None if removed is None else len(removed)
                if check_eyes:
                    assert (distance if distance is not None and distance <= 2 else None) == literal_minimum(left, right, 2, 12)
                if distance is None:
                    continue
                retained = width - distance
                candidate = (distance, -retained, name, width, removed)
                if by_panel is None or candidate < by_panel:
                    by_panel = candidate
                certificates.append(dict(anchor=anchor, panel=name, width=width, kept=retained, removed=removed,
                                         head_span=[h.start, h.stop], tail_span=[t.start, t.stop]))
            if by_panel is not None:
                per_panel.append(by_panel)
        if len(per_panel) >= 2:
            a, b = sorted(per_panel)[:2]
            result = (b[0], a[0] + b[0], a[1] + b[1])
            if result < best:
                best, best_anchor, best_legs = result, anchor, [a, b]
    return dict(score=best, anchor=best_anchor, winning_legs=best_legs, certificates=certificates)


def second_substitution(rng, plant, receipt, head_start, tail_end, width):
    head = plant[head_start:head_start + width]
    tail_start = tail_end - width
    damaged = plant[tail_start:tail_end]
    first = receipt["changed_relative_cell"]
    # The size-three class is distinct from the first edit's size-four class.
    size_three = {value for value, count in Counter(head).items() if count == 3}
    assert len(size_three) == 1 and head[first] not in size_three
    second = rng.choice([i for i, v in enumerate(head) if v in size_three])
    excluded = set(head + damaged + plant[tail_start - 1:tail_start] + plant[tail_end:tail_end + 1])
    damaged[second] = rng.choice([x for x in range(83) if x not in excluded])
    plant[tail_start:tail_end] = damaged
    assert replay.no_double(plant)
    moved = damaged.copy()
    links = replay.equality_set(damaged)
    for attempt in range(1, CAP + 1):
        rng.shuffle(moved)
        joined = plant[tail_start - 1:tail_start] + moved + plant[tail_end:tail_end + 1]
        if replay.no_double(joined) and links.isdisjoint(replay.equality_set(moved)):
            break
    else:
        raise RuntimeError("two-dispute plant control cap")
    proxy = plant.copy()
    proxy[tail_start:tail_end] = moved
    return proxy, dict(omissions=sorted([first, second]), moved_control_proposals=attempt)


def plant_summaries(plans, menu):
    rng = Random(24706)
    chosen = [PANELS.index(panel) for panel in ("E1", "E2", "W2", "E3", "W3")]
    pairs = list(combinations(chosen, 2))
    cases = []
    for i in range(24):
        t, s = relaxed.ANCHORS[i % len(relaxed.ANCHORS)]
        planted = [synthetic_body(rng, n) for n in LENGTHS]
        matched = planted.copy()
        nominated_hits, legs = [], []
        for j in pairs[i % len(pairs)]:
            n = LENGTHS[j]
            stop = n - s
            width = rng.randint(14, min(34, stop - plans[j][-1][0]))
            planted[j], _, witness = relaxed.synthetic_leg(rng, n, t, s, width, (4, 3, 2))
            matched[j], omitted = second_substitution(rng, planted[j], witness, t, stop, width)
            left, right = planted[j][t:t + width], planted[j][stop - width:stop]
            chart = dict(witness["chart"])
            assert all(chart[x] == y for k, (x, y) in enumerate(zip(left, right)) if k not in omitted["omissions"])
            assert Counter(right) == Counter(matched[j][stop-width:stop])
            assert literal_minimum(left, right, 2, 12) == 2
            found = minimum(left, right)
            nominated_hits.append(found is not None and len(found) == 2)
            legs.append(dict(panel=PANELS[j], width=width, head=left, end=right,
                             proxy=matched[j][stop-width:stop], **omitted))
        yes, no = packet(planted, menu), packet(matched, menu)
        cases.append(dict(anchor=[t, s], nominated_success=all(nominated_hits), legs=legs,
                          positive_score=yes["score"], matched_score=no["score"]))
    hits = sum(case["nominated_success"] and case["positive_score"][0] <= 2 for case in cases)
    false = sum(case["matched_score"][0] <= 2 for case in cases)
    return dict(positive_detected=hits, matched_detected=false, passed=hits >= 18 and false <= 2,
                tiny_audit=tiny_audit(), cases=cases)


def eye_trial(plans, menu):
    eyes, _ = replay.physical()
    original = json.loads((OUT / "eyes.json").read_text(encoding="utf-8"))
    euler = json.loads((OUT / "relaxed_eyes.json").read_text(encoding="utf-8"))
    observed = packet(eyes, menu, check_eyes=True)
    values = {}
    for label, bank in (("histogram", [x["moves"] for x in original["nulls"]]), ("euler", euler["euler_draws"])):
        scores = []
        for coded in bank:
            values_i = relaxed.decode_surrogate(eyes, plans, base64.b64decode(coded, validate=True))
            scores.append(packet(values_i, menu)["score"])
        values[label] = dict(tail=(1 + sum(score <= observed["score"] for score in scores)) / 400,
                             score_distribution=[[*k, v] for k, v in sorted(Counter(scores).items())])
    return dict(observed=observed, nulls=values)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("plants", "eyes"))
    choice = parser.parse_args().stage
    start = perf_counter()
    _, _, plans = geometry(load_atlas())
    menu = relaxed.menu_for(LENGTHS, plans)
    if choice == "plants":
        result = plant_summaries(plans, menu)
    else:
        assert json.loads((OUT / "minimum_plants.json").read_text(encoding="utf-8"))["passed"]
        result = eye_trial(plans, menu)
    result["seconds"] = perf_counter() - start
    write_json(OUT / f"minimum_{choice}.json", result)
    print({k: v for k, v in result.items() if k != "cases"})


if __name__ == "__main__":
    main()
