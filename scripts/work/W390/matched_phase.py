"""Hold pair exposure fixed, then also hold the single-leg repeat margins fixed."""

import random
from collections import Counter
from itertools import product
from math import prod
from time import perf_counter

import panel_phase
import phase_replay
import replay
import screen


PERIOD = 26


def masks_for_pair(rows):
    left = []
    right = []
    for phase in range(PERIOD):
        left.append(panel_phase.mask(i for i, (x, _, _) in enumerate(rows)
                                     if panel_phase.distance(x, phase) <= 2))
        right.append(panel_phase.mask(i for i, (_, y, _) in enumerate(rows)
                                      if panel_phase.distance(y, phase) <= 2))
    return left, right


def masks_by_projection(rows):
    left = [set() for _ in range(PERIOD)]
    right = [set() for _ in range(PERIOD)]
    for i, (x, y, _) in enumerate(rows):
        for delta in range(-2, 3):
            left[(x - 25 - delta) % PERIOD].add(i)
            right[(y - 25 - delta) % PERIOD].add(i)
    return left, right


def possible_tuples(panels, pairs, masks):
    counts = {}
    for pair in pairs:
        left, right = masks[pair]
        native = panel_phase.count(left[0] & right[0])
        counts[pair] = [[panel_phase.count(a & b) == native for b in right] for a in left]
    emitted = []
    pair_indices = {pair: tuple(panels.index(panel) for panel in pair) for pair in pairs}

    def extend(prefix):
        depth = len(prefix)
        if depth == len(panels):
            emitted.append(prefix)
            return
        relevant = [(i, counts[pair]) for pair, (i, j) in pair_indices.items() if j == depth]
        for phase in range(PERIOD):
            if all(grid[prefix[i]][phase] for i, grid in relevant):
                extend(prefix + (phase,))

    extend(())
    return emitted


def direct_tuples(panels, pairs, projected):
    constraints = []
    native_counts = {}
    for pair in pairs:
        first, second = projected[pair]
        native = len(first[0] & second[0])
        native_counts[pair] = native
        admitted = {(i, j) for i in range(PERIOD) for j in range(PERIOD)
                    if len(first[i] & second[j]) == native}
        a, b = [panels.index(panel) for panel in pair]
        constraints.append((a, b, admitted))
    phases = [
        phases for phases in product(range(PERIOD), repeat=len(panels))
        if all((phases[a], phases[b]) in admitted for a, b, admitted in constraints)
    ]
    return phases, native_counts


def make_reference(strata, groups):
    masks = {pair: masks_for_pair(rows) for pair, rows in strata.items()}
    profiles = {pair: masks_by_projection(rows) for pair, rows in strata.items()}
    for key, (left, right) in masks.items():
        left_set, right_set = profiles[key]
        assert left == list(map(panel_phase.mask, left_set))
        assert right == list(map(panel_phase.mask, right_set))
    references = []
    for group in groups:
        pairs = [pair for pair in masks if pair[0] in group]
        tuples = possible_tuples(group, pairs, masks)
        direct, opportunity = direct_tuples(group, pairs, profiles)
        assert tuples == direct
        references.append(dict(group=group, pairs=pairs, phases=tuples, opportunity=opportunity,
                               candidate_count=PERIOD ** len(group)))
    return references, masks, profiles


def scores(reference, masks, marked):
    assignment_scores = []
    panels = reference["group"]
    factors = []
    for pair in reference["pairs"]:
        left, right = masks[pair]
        left_hit = [region & marked[pair] for region in left]
        right_hit = [region & marked[pair] for region in right]
        factors.append((panels.index(pair[0]), panels.index(pair[1]),
                        list(map(panel_phase.count, left_hit)),
                        list(map(panel_phase.count, right_hit)),
                        [[panel_phase.count(a & b) for b in right_hit] for a in left_hit]))
    for phase in reference["phases"]:
        a_count = sum(left[phase[a]] for a, _, left, _, _ in factors)
        b_count = sum(right[phase[b]] for _, b, _, right, _ in factors)
        joint = sum(table[phase[a]][phase[b]] for a, b, _, _, table in factors)
        assignment_scores.append((a_count, b_count, joint))
    return assignment_scores


def replay_scores(reference, projected, marked):
    groups = reference["group"]
    profiles = []
    for pair in reference["pairs"]:
        left, right = projected[pair]
        selected = {i for i in range(marked[pair].bit_length()) if marked[pair] & (1 << i)}
        left_selected = [selected & positions for positions in left]
        right_selected = [selected & positions for positions in right]
        profiles.append((*[groups.index(panel) for panel in pair], left_selected, right_selected))
    result = []
    for phase in reference["phases"]:
        near = [(left[phase[a]], right[phase[b]]) for a, b, left, right in profiles]
        result.append(tuple(map(sum, zip(*[(len(x), len(y), len(x & y)) for x, y in near]))))
    return result


def results_for_cohort(references, masks, projected, marked, designated):
    components_ = []
    total_observed = 0
    for reference, phase in zip(references, designated):
        triples = scores(reference, masks, marked)
        assert triples == replay_scores(reference, projected, marked)
        index = reference["phases"].index(phase)
        a, b, joint = triples[index]
        total_observed += joint
        full = Counter(hits for _, _, hits in triples)
        margins = Counter(hits for left, right, hits in triples if (left, right) == (a, b))
        assert len(triples) == sum(full.values())
        components_.append(dict(phase=phase, left=a, right=b, joint=joint,
                                opportunity_only=dict(sorted(full.items())),
                                fixed_margins=dict(sorted(margins.items()))))
    pooled = {}
    for name in ("opportunity_only", "fixed_margins"):
        factors = [record[name] for record in components_]
        hist = screen.convolve(factors)
        # Compare by score-frequency products without expanding the full phase grid.
        score_products = Counter()
        for left, right in product(*factors):
            score_products[left + right] += factors[0][left] * factors[1][right]
        assert hist == [score_products[i] for i in range(max(score_products) + 1)]
        assert sum(hist) == prod(sum(table.values()) for table in factors)
        total = sum(hist)
        at_least = sum(hist[total_observed:])
        pooled[name] = dict(
            histogram=hist, numerator=at_least, denominator=total, p=at_least / total,
            min_p=hist[-1] / total, underexposed=100 * hist[-1] > total,
            calls=100 * at_least <= total,
        )
    return dict(observed=total_observed, components=components_, references=pooled)


def control(strata, references, masks, projected, positive, seed):
    rng = random.Random(seed)
    designated = [rng.choice(reference["phases"]) for reference in references]
    phase = {panel: p for reference, assignment in zip(references, designated)
             for panel, p in zip(reference["group"], assignment)}
    marked = {}
    for pair, rows in strata.items():
        left, right = masks[pair]
        count = sum(status for _, _, status in rows)
        domain = set(range(len(rows)))
        if positive:
            a, b = map(phase.get, pair)
            near = projected[pair][0][a] & projected[pair][1][b]
            assert panel_phase.mask(near) == left[a] & right[b]
            close = rng.sample(sorted(near), min(count, len(near)))
            far = rng.sample(sorted(domain - near), count - len(close))
            marked[pair] = panel_phase.mask(close + far)
        else:
            marked[pair] = panel_phase.mask(rng.sample(sorted(domain), count))
        assert panel_phase.count(marked[pair]) == count
    result = results_for_cohort(references, masks, projected, marked, designated)
    return dict(seed=seed, marks=[[*pair, bits] for pair, bits in marked.items()], **result)


def run():
    began = perf_counter()
    geometry = screen.load("geometry.json")
    receipt = screen.load("phase.json")
    body, _ = replay.rebuild_panels(geometry["geometry"])
    strata, _, _, _ = phase_replay.collect_edges(replay.printed_atlas(), body)
    assert [[*pair, [list(row) for row in rows]] for pair, rows in strata.items()] == receipt["strata"]
    groups = receipt["groups"]
    references, masks, projected = make_reference(strata, groups)
    marked = {pair: panel_phase.mask(i for i, (_, _, status) in enumerate(rows) if status)
              for pair, rows in strata.items()}
    eyes = results_for_cohort(references, masks, projected, marked, [(0,) * len(g) for g in groups])
    assert eyes["observed"] == sum(row["hits"][1] for row in receipt["native"])
    arms = []
    for positive, base in [(True, 3906100), (False, 3906200)]:
        packets = [control(strata, references, masks, projected, positive, seed)
                   for seed in range(base + 1, base + 17)]
        calls = sum(packet["references"]["opportunity_only"]["calls"] for packet in packets)
        arms.append(dict(positive=positive, calls=calls, packets=packets))
    reference_log = [dict(group=r["group"], candidate_count=r["candidate_count"],
                          accepted=len(r["phases"]),
                          opportunity=[[list(pair), total] for pair, total in r["opportunity"].items()])
                     for r in references]
    screen.dump("matched_phase.json", dict(
        phase_frames=reference_log, observed=eyes, controls=arms,
        qualified=arms[0]["calls"] >= 12 and arms[1]["calls"] <= 1,
    ), began)
    print("Matched p-values:", {k: v["p"] for k, v in eyes["references"].items()})
    print("Controls:", [arm["calls"] for arm in arms])


if __name__ == "__main__":
    run()
