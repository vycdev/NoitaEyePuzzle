"""One shared pair of short cuts, optionally ignoring one disputed cell pair."""

import argparse
import base64
import json
from collections import Counter
from itertools import combinations, product
from random import Random
from time import perf_counter

import replay
from lag4_isomorph_precision import EulerSampler
from screen import (CAP, OUT, PANELS, LENGTHS, geometry, load_atlas, qualifies, read_eye_bodies,
                    repeat_free, repeats, synthetic_body, write_json)

ANCHORS = tuple(product(range(4), repeat=2))
WIDTHS = range(12, 35)
STEMS = ((3, 3), (4, 2), (3, 2, 2), (4, 3), (3, 3, 2))


def menu_for(lengths, plans):
    unique = []
    for t, s in ANCHORS:
        legs = []
        for n, plan in zip(lengths, plans):
            end = n - s
            lo, stop = plan[-1]
            assert stop == n
            legs.append([(w, slice(t, t + w), slice(end - w, end))
                         for w in WIDTHS if end - w >= max(lo, t + w)])
        unique.append(legs)
    return unique


def first_conflict(left, right, omit=-1):
    forward, inverse = {}, {}
    for i, (h, t) in enumerate(zip(left, right)):
        if i == omit:
            continue
        if h in forward and forward[h][0] != t:
            return forward[h][1], i
        if t in inverse and inverse[t][0] != h:
            return inverse[t][1], i
        forward.setdefault(h, (t, i))
        inverse.setdefault(t, (h, i))
    return None


def repair(left, right):
    """Return None for a miss, [] for exact, and all legal dropout positions otherwise."""
    if not (qualifies(repeats(left)) and qualifies(repeats(right))):
        return None
    witness = first_conflict(left, right)
    if witness is None:
        return []
    if len(left) <= 12:
        return None
    removals = [omit for omit in witness if first_conflict(left, right, omit) is None
                and qualifies(repeats(left[:omit] + left[omit + 1:]))]
    return sorted(removals) or None


def verify_repair(left, right):
    h, t = replay.equality_set(left), replay.equality_set(right)
    disagreements = h ^ t
    if not disagreements:
        links, labels = replay.repeated_metrics(left, h)
        return [] if links >= 3 and labels >= 2 else None
    if len(left) <= 12:
        return None
    removals = []
    for omit in range(len(left)):
        if all(omit in pair for pair in disagreements):
            kept_links = {(a, b) for a, b in h if omit not in (a, b)}
            links, labels = replay.repeated_metrics(left, kept_links)
            if links >= 3 and labels >= 2:
                removals.append(omit)
    return removals or None


def tiny_repairs():
    trials, contradictions = 0, 0
    for alphabet, maximum in ((2, 7), (3, 5)):
        for w in range(1, maximum + 1):
            words = [(word, replay.equality_set(word)) for word in product(range(alphabet), repeat=w)]
            for left, h in words:
                for right, t in words:
                    witness = first_conflict(left, right)
                    conflicts = h ^ t
                    assert bool(witness) == bool(conflicts)
                    if witness:
                        contradictions += 1
                        admitted = [i for i in witness if first_conflict(left, right, i) is None]
                        assert sorted(admitted) == [i for i in range(w) if all(i in pair for pair in conflicts)]
                    trials += 1
    return dict(paired_patterns=trials, conflicts=contradictions)


def score(bodies, menu, compare=repair):
    arm_scores = []
    exact_scores = []
    hits = []
    for (t, s), legs in zip(ANCHORS, menu):
        longest, exact_longest = [], []
        for panel, body, windows in zip(PANELS, bodies, legs):
            best, exact_best = 0, 0
            for width, h, v in windows:
                choices = compare(body[h], body[v])
                if choices is not None:
                    kept = width - bool(choices)
                    best = max(best, kept)
                    if not choices:
                        exact_best = max(exact_best, kept)
                    hits.append(dict(panel=panel, head_start=t, tail_trim=s, width=width,
                                     head_span=[h.start, h.stop], tail_span=[v.start, v.stop], omissions=choices))
            longest.append(best)
            exact_longest.append(exact_best)
        arm_scores.append([sum(k > 0 for k in longest), sum(longest)])
        exact_scores.append([sum(k > 0 for k in exact_longest), sum(exact_longest)])
    return dict(score=max(arm_scores), exact_score=max(exact_scores), scores=arm_scores,
                exact_scores=exact_scores, hits=hits)


def synthetic_leg(rng, n, t, s, w, counts):
    counts = (*counts, *([1] * (w - sum(counts))))
    labels = rng.sample(range(83), len(counts))
    head = [value for value, count in zip(labels, counts) for _ in range(count)]
    for head_attempt in range(1, CAP + 1):
        rng.shuffle(head)
        if repeat_free(head):
            break
    else:
        raise RuntimeError("relaxed positive head cap")
    stop, start = n - s, n - s - w
    for leg_attempt in range(1, CAP + 1):
        body = synthetic_body(rng, n)
        chart = dict(zip(labels, rng.sample(range(83), len(labels))))
        clean = [chart[value] for value in head]
        if clean == head:
            continue
        where = rng.choice([i for i, x in enumerate(head) if x == labels[0]])
        damaged = clean.copy()
        damaged[where] = rng.choice([v for v in range(83) if v not in clean and v not in head])
        body[t:t + w] = head
        body[start:stop] = damaged
        extended_clean = body[start - 1:start] + clean + body[stop:stop + 1]
        if repeat_free(extended_clean) and repeat_free(body):
            break
    else:
        raise RuntimeError("relaxed positive joins cap")
    links = replay.equality_set(damaged)
    moved = damaged.copy()
    proxy = body.copy()
    for negative_attempt in range(1, CAP + 1):
        rng.shuffle(moved)
        if links.isdisjoint(replay.equality_set(moved)) and repeat_free(body[start - 1:start] + moved + body[stop:stop + 1]):
            proxy[start:stop] = moved
            break
    else:
        raise RuntimeError("relaxed moved links cap")
    return body, proxy, dict(chart=sorted(chart.items()), clean=clean, changed_relative_cell=where,
                             attempts=[head_attempt, leg_attempt, negative_attempt])


def plant_packet(rng, index, plans):
    t, s = ANCHORS[index % len(ANCHORS)]
    available = [i for i, spans in enumerate(plans) if LENGTHS[i] - spans[-1][0] >= 16]
    pairs = list(combinations(available, 2))
    pair = pairs[index % len(pairs)]
    planted = [synthetic_body(rng, n) for n in LENGTHS]
    matched = planted.copy()
    legs = []
    for leg, j in enumerate(pair):
        n = LENGTHS[j]
        largest = min(n - s - plans[j][-1][0], 34)
        width = rng.randint(13, largest)
        planted[j], matched[j], receipt = synthetic_leg(rng, n, t, s, width, STEMS[(2 * index + leg) % len(STEMS)])
        legs.append(dict(panel=PANELS[j], width=width, **receipt))
    return planted, matched, t, s, legs


def validate_plant(planted, matched, t, s, legs, masks):
    for leg in legs:
        j = PANELS.index(leg["panel"])
        body, proxy = planted[j], matched[j]
        w, stop = leg["width"], len(body) - s
        start = stop - w
        head = body[t:t + w]
        actual, moved = body[start:stop], proxy[start:stop]
        chart = dict(leg["chart"])
        assert len(set(chart.values())) == len(chart) and set(chart) == set(head)
        assert list(map(chart.__getitem__, head)) == leg["clean"]
        assert [i for i, values in enumerate(zip(actual, leg["clean"])) if values[0] != values[1]] == [leg["changed_relative_cell"]]
        assert leg["changed_relative_cell"] in verify_repair(head, actual)
        assert all(x == y for i, (x, y) in enumerate(zip(body, proxy)) if not start <= i < stop)
        assert all(body[i] == proxy[i] for i in masks[j] | set(range(24)))
        assert Counter(actual) == Counter(moved) and replay.equality_set(actual).isdisjoint(replay.equality_set(moved))
        assert replay.no_double(body) and replay.no_double(proxy)


def plants(plans, masks, menu):
    rng = Random(24703)
    cases = []
    for index in range(24):
        planted, proxy, t, s, legs = plant_packet(rng, index, plans)
        validate_plant(planted, proxy, t, s, legs, masks)
        yes, no = score(planted, menu), score(proxy, menu)
        assert yes == score(planted, menu, verify_repair) and no == score(proxy, menu, verify_repair)
        hit_keys = {(hit["panel"], hit["head_start"], hit["tail_trim"], hit["width"]) for hit in yes["hits"]}
        local = all((leg["panel"], t, s, leg["width"]) in hit_keys for leg in legs)
        cases.append(dict(t=t, s=s, legs=legs, planted=planted, matched=proxy, positive_score=yes["score"],
                          matched_score=no["score"], both_nominated_detected=local,
                          positive_hits=yes["hits"], matched_hits=no["hits"]))
    positive = sum(case["both_nominated_detected"] for case in cases)
    false = sum(case["matched_score"][0] >= 2 for case in cases)
    return dict(seed=24703, passed=positive >= 18 and false <= 2, positive_detected=positive,
                matched_detected=false, cases=cases, **tiny_repairs())


def decode_surrogate(original, plans, raw):
    body_pack = []
    offset = 0
    for base, spans in zip(original, plans):
        body = base.copy()
        for start, stop in spans:
            count = stop - start
            body[start:stop] = raw[offset:offset + count]
            offset += count
        body_pack.append(body)
    assert offset == len(raw)
    return body_pack


def edges(body):
    return Counter(zip(body, body[1:]))


def make_samplers(bodies, plans):
    samplers = []
    for body, spans in zip(bodies, plans):
        strata = []
        for start, stop in spans:
            mid = min(stop, max(start, len(body) - 34))
            for a, b in ((start, mid), (mid, stop)):
                if a < b:
                    strata.append((a, b, EulerSampler(body[a:b])))
        samplers.append(strata)
    return samplers


def eye_trial(plans, menu):
    primary = json.loads((OUT / "eyes.json").read_text(encoding="utf-8"))
    bodies = read_eye_bodies()
    start_cells, _ = replay.physical()
    assert start_cells == bodies
    observed = score(bodies, menu)
    assert observed == score(start_cells, menu, verify_repair)
    histogram_scores = []
    euler_scores = []
    euler_records = []
    euler_changes = [0] * len(PANELS)
    euler_terminal_sequences = [set() for _ in PANELS]
    audited = Counter()
    rng = Random(24704)
    samplers = make_samplers(bodies, plans)
    base_edges = [edges(body) for body in bodies]
    for i, draw in enumerate(primary["nulls"]):
        histogram_surrogate = decode_surrogate(bodies, plans, base64.b64decode(draw["moves"], validate=True))
        histogram = score(histogram_surrogate, menu)
        histogram_scores.append(histogram["score"])
        if i < 12 or histogram["score"][0] > 0:
            assert histogram == score(histogram_surrogate, menu, verify_repair)
            audited["histogram"] += 1

        euler_surrogate = []
        for j, (original, panel_plan, bigrams) in enumerate(zip(bodies, samplers, base_edges)):
            trial = original.copy()
            for start, stop, sampler in panel_plan:
                trial[start:stop] = sampler.draw(rng)
            assert edges(trial) == bigrams
            assert replay.no_double(trial) and Counter(trial[-34:]) == Counter(original[-34:])
            terminal_start = plans[j][-1][0]
            terminal = bytes(trial[terminal_start:])
            euler_changes[j] += terminal != bytes(original[terminal_start:])
            euler_terminal_sequences[j].add(terminal)
            euler_surrogate.append(trial)

        euler = score(euler_surrogate, menu)
        euler_scores.append(euler["score"])
        if i < 12 or euler["score"][0] > 0:
            assert euler == score(euler_surrogate, menu, verify_repair)
            audited["euler"] += 1
        moved = bytes(cell for trial, spans in zip(euler_surrogate, plans) for a, b in spans for cell in trial[a:b])
        euler_records.append(base64.b64encode(moved).decode("ascii"))

    return dict(anchor_pairs=ANCHORS, comparisons_per_packet=sum(len(windows) for legs in menu for windows in legs),
                observed=observed, hist_scores=histogram_scores, euler_scores=euler_scores, euler_draws=euler_records,
                euler_seed=24704, independently_audited=audited, euler_changed_terminal_blocks=euler_changes,
                euler_distinct_terminal_blocks=list(map(len, euler_terminal_sequences)),
                hist_tail=(1 + sum(value >= observed["score"] for value in histogram_scores)) / 400,
                euler_tail=(1 + sum(value >= observed["score"] for value in euler_scores)) / 400)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("plants", "eyes"))
    stage = parser.parse_args().stage
    start = perf_counter()
    masks, _, slices = geometry(load_atlas())
    menu = menu_for(LENGTHS, slices)
    if stage == "plants":
        data = plants(slices, masks, menu)
    else:
        assert json.loads((OUT / "relaxed_plants.json").read_text(encoding="utf-8"))["passed"]
        data = eye_trial(slices, menu)
    data["seconds"] = perf_counter() - start
    write_json(OUT / f"relaxed_{stage}.json", data)
    print({k: v for k, v in data.items() if isinstance(v, (int, float, bool))})
    if stage == "eyes":
        print(data["observed"])


if __name__ == "__main__":
    main()
