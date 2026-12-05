"""Move a shared row clock while keeping all retained atlas edge positions fixed."""

import random
from collections import Counter, defaultdict
from itertools import combinations, product
from math import lcm
from time import perf_counter

import replay
import screen


PERIOD = 26
RADII = tuple(range(1, 9))
PANEL_RANK = {screen.short(name): i for i, name in enumerate(screen.PANELS)}


def canonical_edge(left, right, i):
    a, lo, _ = left
    b, start, _ = right
    return (a, lo + i, b, start + i) if PANEL_RANK[a] < PANEL_RANK[b] else (b, start + i, a, lo + i)


def edge_catalogue(geometry, eye):
    statuses = defaultdict(list)
    window_cells = {}
    for pid, row in geometry["passages"].items():
        repeats = set(eye["passages"][pid]["repeats"])
        window_cells[pid] = []
        for i in range(row["length"]):
            edge = canonical_edge(*row["legs"], i)
            statuses[edge].append((pid, i in repeats))
            window_cells[pid].append(edge)
    clean = {}
    disputed = {}
    for edge, witnesses in statuses.items():
        values = {status for _, status in witnesses}
        if len(values) == 1:
            clean[edge] = values.pop()
        else:
            disputed[edge] = witnesses
    return clean, disputed, window_cells


def split_edges(edges):
    strata = defaultdict(list)
    for (a, x, b, y), repeat in sorted(edges.items(), key=lambda item: (
            PANEL_RANK[item[0][0]], PANEL_RANK[item[0][2]], item[0][1], item[0][3])):
        strata[a, b].append((x, y, repeat))
    return dict(strata)


def components(strata):
    groups = []
    unseen = set(panel for pair in strata for panel in pair)
    while unseen:
        group = {min(unseen, key=PANEL_RANK.get)}
        while True:
            expanded = group | {end for pair in strata if group.intersection(pair) for end in pair}
            if expanded == group:
                break
            group = expanded
        groups.append(tuple(sorted(group, key=PANEL_RANK.get)))
        unseen -= group
    return groups


def distance(position, phase):
    residue = (position - 25 - phase) % PERIOD
    return min(residue, PERIOD - residue)


def mask(indices):
    return sum(1 << i for i in indices)


def count(bits):
    return bin(bits).count("1")


def compile_exposures(strata, geometry):
    exposures = {}
    finite_checks = 0
    for pair, edges in strata.items():
        phases = []
        for phase in range(PERIOD):
            distances = [max(distance(x, phase), distance(y, phase)) for x, y, _ in edges]
            row = []
            for r in RADII:
                exposed = mask(i for i, d in enumerate(distances) if d <= r)
                if phase == 0:
                    for x, y, _ in edges:
                        for index, panel in zip((x, y), pair):
                            finite = any(abs(index - seam) <= r for seam in geometry[panel]["starts"])
                            assert finite == (distance(index, 0) <= r), (panel, index, r)
                            finite_checks += 1
                row.append(exposed)
            phases.append(row)
        exposures[pair] = phases
    return exposures, finite_checks


def score_components(strata, exposures, groups, marks):
    scale = lcm(*(len(rows) for rows in strata.values()))
    components_ = []
    for group in groups:
        scores = [[0 for _ in RADII] for _ in range(PERIOD)]
        for pair, edges in strata.items():
            if pair[0] not in group:
                continue
            size = len(edges)
            marked = count(marks[pair])
            multiplier = scale // size
            for phase, masks in enumerate(exposures[pair]):
                for which, exposed in enumerate(masks):
                    h = count(exposed & marks[pair])
                    e = count(exposed)
                    scores[phase][which] += multiplier * (size * h - marked * e)
        components_.append(scores)
    return scale, components_


def phase_matrix(components_, shared):
    if shared:
        phases = [(p,) * len(components_) for p in range(PERIOD)]
    else:
        phases = list(product(range(PERIOD), repeat=len(components_)))
    scores = [[sum(component[p][i] for component, p in zip(components_, values))
               for i in range(len(RADII))] for values in phases]
    return phases, scores


def tail_counts(values):
    distribution = Counter(values)
    upper = {}
    seen = 0
    for score in sorted(distribution, reverse=True):
        seen += distribution[score]
        upper[score] = seen
    return [upper[score] for score in values]


def rank(scores):
    columns = list(zip(*scores))
    raw_tails = list(zip(*(tail_counts(values) for values in columns)))
    smallest = [min(values) for values in raw_tails]
    corrected = tail_counts([-value for value in smallest])
    return raw_tails, corrected


def summarize(phases, scores, true_phase=(0, 0), full=False):
    assert len(phases) == len(scores)
    i = phases.index(true_phase)
    raw_tails, corrected = rank(scores)
    observed = raw_tails[i]
    result = dict(
        phase=true_phase, scores=scores[i], tails=list(observed), corrected=corrected[i],
        denominator=len(phases), p=corrected[i] / len(phases),
        best_radii=[r for r, tail in zip(RADII, observed) if tail == min(observed)],
        min_attainable_tail=min(corrected), exact_null_calls=sum(100 * k <= len(phases) for k in corrected),
        calls=100 * corrected[i] <= len(phases),
    )
    if full:
        result.update(phase_scores=scores, phase_tails=raw_tails, phase_corrected=corrected)
    return result


def native_opportunity(strata, exposures, marks):
    return [{
        "pair": pair, "edges": len(edges), "repeat_edges": count(marks[pair]),
        "exposed": [count(exposed) for exposed in exposures[pair][0]],
        "hits": [count(exposed & marks[pair]) for exposed in exposures[pair][0]],
    } for pair, edges in strata.items()]


def plant_masks(rng, phase, strata, exposures, groups, concentrated):
    in_group = {panel: j for j, group in enumerate(groups) for panel in group}
    marks = {}
    for pair, edges in strata.items():
        required = sum(repeat for _, _, repeat in edges)
        eligible = set(range(len(edges)))
        if concentrated:
            at_phase = exposures[pair][phase[in_group[pair[0]]]][RADII.index(2)]
            near = {i for i in eligible if at_phase & (1 << i)}
            close = rng.sample(sorted(near), min(required, len(near)))
            far = rng.sample(sorted(eligible - near), required - len(close))
            marks[pair] = mask(close + far)
        else:
            marks[pair] = mask(rng.sample(sorted(eligible), required))
        assert count(marks[pair]) == required
    return marks


def controls(strata, exposures, groups):
    by_arm = []
    for positive, base in [(True, 3905100), (False, 3905200)]:
        packets = []
        for seed in range(base + 1, base + 17):
            rng = random.Random(seed)
            phase = tuple(rng.randrange(PERIOD) for _ in groups)
            marks = plant_masks(rng, phase, strata, exposures, groups, positive)
            _, partials = score_components(strata, exposures, groups, marks)
            phases, scores = phase_matrix(partials, shared=False)
            info = summarize(phases, scores, true_phase=phase)
            assignments = [[*pair, [i for i in range(len(strata[pair])) if bits & (1 << i)]]
                           for pair, bits in marks.items()]
            packets.append(dict(seed=seed, marks=assignments, **info))
        by_arm.append(dict(positive=positive, packets=packets,
                           calls=sum(packet["calls"] for packet in packets)))
    return dict(arms=by_arm, qualified=by_arm[0]["calls"] >= 12 and by_arm[1]["calls"] <= 1)


def hit_support(edges, windows, geometry):
    output = []
    for r in RADII:
        exposure = {}
        for pid, aligned in windows.items():
            exposure[pid] = [i for i, (a, x, b, y) in enumerate(aligned)
                             if edges.get((a, x, b, y), False)
                             and max(distance(x, 0), distance(y, 0)) <= r]
        supporting = [screen.Passage(pid, geometry["passages"][pid]["legs"],
                                     geometry["passages"][pid]["length"],
                                     geometry["passages"][pid]["repeats"])
                      for pid, positions in exposure.items() if positions]
        if supporting:
            maximum, _, _ = screen.maximum_sets(supporting)
        else:
            maximum = [[]]
        output.append(dict(radius=r, local_hits=exposure, max_disjoint=len(maximum[0]),
                           first_disjoint_witness=maximum[0]))
    return output


def run():
    started = perf_counter()
    geometry = screen.load("geometry.json")
    eye = screen.load("eye.json")
    clean, disputed, windows = edge_catalogue(geometry, eye)
    strata = split_edges(clean)
    groups = components(strata)
    assert len(groups) == 2
    exposures, finite_checks = compile_exposures(strata, geometry["geometry"])
    marks = {pair: mask(i for i, (_, _, repeat) in enumerate(edges) if repeat)
             for pair, edges in strata.items()}
    scale, partials = score_components(strata, exposures, groups, marks)
    component_ref = summarize(*phase_matrix(partials, shared=False), full=True)
    shared_ref = summarize(*phase_matrix(partials, shared=True), full=True)
    control = controls(strata, exposures, groups)
    support = hit_support(clean, windows, geometry)
    corroborates = control["qualified"] and component_ref["calls"] and any(
        support[r - 1]["max_disjoint"] >= 3 for r in component_ref["best_radii"])
    screen.dump("phase.json", dict(
        period=PERIOD, radii=RADII, groups=groups, scale=scale,
        unique_edge_count=len(clean) + len(disputed), retained_edge_count=len(clean),
        raw_edge_count=sum(map(len, windows.values())), finite_exposure_checks=finite_checks,
        ambiguous_edges=[[edge, witnesses] for edge, witnesses in sorted(disputed.items())],
        strata=[[*pair, records] for pair, records in strata.items()],
        native=native_opportunity(strata, exposures, marks), component_scores=partials,
        component_reference=component_ref, global_reference=shared_ref,
        controls=control, support=support, corroborates=corroborates,
    ), started)
    print("Component-corrected p =", component_ref["p"], "global p =", shared_ref["p"])
    print("Controls:", [arm["calls"] for arm in control["arms"]])


if __name__ == "__main__":
    run()
