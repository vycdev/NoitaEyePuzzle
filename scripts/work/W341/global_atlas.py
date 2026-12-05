"""Calibrate replication on atlas-preserving carriers and test pooled held-out order."""

from __future__ import annotations

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, permutations, product
from random import Random
from time import perf_counter

import conditioning as structure
import expand
import replay
import screen

ORDER_SEED = 20261203346
ATLAS_SEED = 20261203347
ARMS = ("letters", "syllables")


def with_shared_order(text, order):
    hawk = list(text.hawk)
    for position, unit in zip(text.held, order):
        hawk[position] = unit
    return screen.Text(text.eagle, tuple(hawk), text.shared_ranges)


def order_support(texts):
    rng = Random(ORDER_SEED)
    controls = {}
    letters = texts["letters"]
    source = [letters.hawk[i] for i in letters.held]
    controls["letters"] = []
    for _ in range(399):
        order = source.copy()
        rng.shuffle(order)
        controls["letters"].append(with_shared_order(letters, order))
    syllables = texts["syllables"]
    units = [syllables.hawk[i] for i in syllables.held]
    assert len(set(units)) == 5
    controls["syllables"] = [with_shared_order(syllables, order) for order in permutations(units)]
    assert len({expand.source_labels(t) for t in controls["syllables"]}) == 120
    return controls


def alias_proof():
    syllables = screen.original_texts()["syllables"]
    original = screen.FORMS["syllables"]
    first = set()
    for words in product(permutations(original[1][1]), permutations(original[1][3])):
        first.add(expand.source_labels(with_shared_order(syllables, words[0] + words[1])))
    whole_words = set()
    for move_e, move_h in product((False, True), repeat=2):
        eagle, hawk = map(list, original)
        if move_e:
            eagle[1], eagle[2] = eagle[2], eagle[1]
        if move_h:
            hawk[1], hawk[2] = hawk[2], hawk[1]
        whole_words.add(expand.labels(replay.flatten(eagle) + replay.flatten(hawk)))
    assert len(first) == 12 and len(whole_words) == 4
    return dict(independent_within_word=len(first), shared_whole_word=len(whole_words))


def canonical(rels):
    return tuple(sorted({(i, j, d) if i < j else (j, i, -d % 83) for i, j, d in rels}))


def outline(atlas, bodies):
    cells = sorted({(panel, i) for regions in atlas.values() for panel, start, stop in regions
                    for i in range(start, stop)})
    positions = {cell: i for i, cell in enumerate(cells)}
    equal, unequal = [], []
    masks, kernels = {}, {}
    for row, regions in atlas.items():
        raw = []
        columns = []
        for panel, start, stop in regions:
            raw.append(bodies[panel][start:stop])
            columns.append([positions[panel, i] for i in range(start, stop)])
            pairs = zip(raw[-1], ((i, 0) for i in columns[-1]))
            same, different = structure.split_by_names(pairs)
            equal.extend(same)
            unequal.extend(different)
        agreement = tuple(a == b for a, b in zip(*raw))
        masks[row] = agreement
        kernels[row] = tuple(replay.kernel(leg) for leg in raw)
        assert kernels[row][0] == kernels[row][1]
        for same, (i, j) in zip(agreement, zip(*columns)):
            (equal if same else unequal).append((i, j, 0))
    for (p, i), (q, j) in zip(cells, cells[1:]):
        if p == q and j - i == 1:
            unequal.append((positions[p, i], positions[q, j], 0))
    base = structure.Constraints(len(cells), canonical(equal), canonical(unequal))
    assert structure.check([bodies[p][i] for p, i in cells], base)
    return cells, positions, base, kernels, masks


def location_from_receipt(entry, atlas):
    regions = atlas[entry["row"]]
    if entry["swap"]:
        regions = regions[::-1]
    return expand.Placement(
        entry["row"], entry["swap"],
        (regions[0][0], regions[0][1] + entry["offsets"][0]),
        (regions[1][0], regions[1][1] + entry["offsets"][1]),
        tuple(entry["offsets"]),
    )


def add_pair(base, positions, site, text, clock):
    symbols = []
    for (panel, start), tokens in zip((site.eagle, site.hawk), (text.eagle, text.hawk)):
        for t, token in enumerate(tokens, start):
            symbols.append((token, (positions[panel, t], clock * t)))
    same, distinct = structure.split_by_names(symbols)
    return base.add(same, distinct)


def opportunity(rows, atlas, positions, base, texts, rng):
    arms = defaultdict(list)
    for row in rows:
        if row["with_count"] == "feasible" and row["offsets"][0] == row["offsets"][1]:
            arms[row["arm"]].append(location_from_receipt(row, atlas))
    details = {}
    feasible = defaultdict(list)
    for unit, clock in screen.ARMS:
        name = screen.arm_name(unit, clock)
        sites = arms[name]
        lookup = {site: add_pair(base, positions, site, texts[unit], clock) for site in sites}
        records = []
        for a, b in combinations(sites, 2):
            if len(set(a.edge + b.edge)) != 4:
                continue
            system = add_pair(lookup[a], positions, b, texts[unit], clock)
            result = structure.solve(system, rng)
            state = result["state"]
            if state == "feasible":
                feasible[name].append((a, b, system))
            else:
                assert state == "unknown" or result["reason"] in ("cycle", "forced_equality")
            record = {key: value for key, value in result.items() if key != "ranks"}
            records.append(dict(first=vars(a), second=vars(b), **record))
        details[name] = dict(candidates=len(sites), outcomes=Counter(r["state"] for r in records),
                             pairs=records)
    return details, feasible


def build_bodies(cells, ranks, sizes, rng):
    by_position = dict(zip(cells, ranks))
    out = {}
    for panel, size in sizes.items():
        body = [66]
        for i in range(1, size):
            if (panel, i) in by_position:
                body.append(by_position[panel, i])
            else:
                forbidden = {body[-1], by_position.get((panel, i + 1))}
                body.append(rng.choice([value for value in range(83) if value not in forbidden]))
        assert replay.has_no_double(body)
        out[panel] = body
    assert {v for body in out.values() for v in body} == set(range(83))
    return out


def verify_atlas(bodies, atlas, kernels, masks):
    for identifier, regions in atlas.items():
        left, right = (bodies[p][start:stop] for p, start, stop in regions)
        assert (replay.kernel(left), replay.kernel(right)) == kernels[identifier]
        assert tuple(a == b for a, b in zip(left, right)) == masks[identifier]


class Menu:
    """Index only equality signatures requested by the frozen order diagnostic."""

    def __init__(self, rows, texts, nulls, kernel):
        self.kernel = kernel
        self.lengths = {unit: (len(text.eagle), len(text.hawk)) for unit, text in texts.items()}
        self.source = {unit: kernel(text.eagle + text.hawk) for unit, text in texts.items()}
        self.nulls = {unit: [kernel(text.eagle + text.hawk) for text in twists]
                      for unit, twists in nulls.items()}
        self.targets = {u: {*signatures, self.source[u]} for u, signatures in self.nulls.items()}
        self.geometry = {unit: tuple(expand.placements(rows, texts[unit])) for unit in ARMS}
        self.settings = 2 * sum(map(len, self.geometry.values()))

    def grade(self, bodies, scorer):
        results = {}
        for unit in ARMS:
            records = {clock: defaultdict(set) for clock in (0, 1)}
            eagle_len, hawk_len = self.lengths[unit]
            shifted = {panel: [(raw - clock) % 83 for clock, raw in enumerate(line)]
                       for panel, line in bodies.items()}
            for clock, view in enumerate((bodies, shifted)):
                for site in self.geometry[unit]:
                    ep, es = site.eagle
                    hp, hs = site.hawk
                    signature = self.kernel(view[ep][es:es + eagle_len] + view[hp][hs:hs + hawk_len])
                    if signature in self.targets[unit]:
                        records[clock][signature].add(site.edge)

            def score(signature):
                return scorer({clock: arms.get(signature, set()) for clock, arms in records.items()})

            observed = score(self.source[unit])
            counts = Counter(score(variant) for variant in self.nulls[unit])
            exceed = sum(count for number, count in counts.items() if number >= observed)
            extra = int(unit == "letters")
            p_value = (exceed + extra) / (len(self.nulls[unit]) + extra)
            adjusted = min(1.0, 2 * p_value)
            results[unit] = dict(score=observed, hist=counts, tail=p_value, adjusted_tail=adjusted,
                                 signal=observed >= 2 and adjusted <= 0.05)
        return results


def main():
    start = perf_counter()
    rng = Random(ATLAS_SEED)
    aliases = alias_proof()
    atlas = replay.read_atlas()
    ranks, _ = replay.physical_bodies()
    sizes = {p: len(body) for p, body in ranks.items()}
    texts = screen.original_texts()
    words = replay.sources()
    cells, positions, base, kernels, masks = outline(atlas, ranks)
    receipt = replay.load("atlas_feasibility.json")
    details, feasible = opportunity(receipt["rows"], atlas, positions, base, texts, rng)
    menu_rows = screen.framing.passages({})
    nulls = order_support(texts)
    menu = Menu(menu_rows, texts, nulls, expand.labels)
    oracle = Menu(menu_rows, texts, nulls, replay.kernel)
    prior = replay.load("expanded.json")
    assert menu.settings == oracle.settings == prior["raw_settings"]
    eye = menu.grade(ranks, expand.best_matching)
    assert eye == oracle.grade(ranks, replay.exact_score)
    assert max(case["score"] for case in eye.values()) == prior["eye_score"]

    plants, backgrounds, tallies = [], [], defaultdict(Counter)
    for unit, clock in screen.ARMS:
        name = screen.arm_name(unit, clock)
        options = feasible[name]
        if not options:
            continue
        for index in range(12):
            a, b, system = rng.choice(options)
            solved = structure.solve(system, rng)
            assert solved["state"] == "feasible"
            bodies = build_bodies(cells, solved["ranks"], sizes, rng)
            verify_atlas(bodies, atlas, kernels, masks)
            for site in (a, b):
                check, forecasts, _ = replay.site_result(vars(site), words[unit], clock, bodies)
                assert check == "pass" and len(forecasts) in (5, 12)
            grade = menu.grade(bodies, expand.best_matching)
            assert grade == oracle.grade(bodies, replay.exact_score)
            assert grade[unit]["score"] >= 2
            tallies[name]["replicated"] += 1
            tallies[name]["diagnostic"] += grade[unit]["signal"]
            plants.append(dict(arm=name, index=index, first=vars(a), second=vars(b),
                               evaluation=grade, gauge_sha256=sha256(bytes(solved["ranks"])).hexdigest()))
    for index in range(24):
        solved = structure.solve(base, rng)
        assert solved["state"] == "feasible"
        bodies = build_bodies(cells, solved["ranks"], sizes, rng)
        verify_atlas(bodies, atlas, kernels, masks)
        grade = menu.grade(bodies, expand.best_matching)
        assert grade == oracle.grade(bodies, replay.exact_score)
        backgrounds.append(dict(index=index, evaluation=grade,
                                gauge_sha256=sha256(bytes(solved["ranks"])).hexdigest()))
    background_calls = sum(any(arm["signal"] for arm in item["evaluation"].values())
                           for item in backgrounds)
    screen.dump("global_atlas.json", dict(
        order_seed=ORDER_SEED, atlas_seed=ATLAS_SEED, settings=menu.settings,
        cells=len(cells), required_equations=len(base.equals), forbidden_equalities=len(base.unequal),
        old_syllable_null_pattern_counts=aliases, new_syllable_patterns=len(menu.nulls["syllables"]),
        eye=eye, opportunity=details, plant_tally=tallies, plants=plants,
        background_calls=background_calls, backgrounds=backgrounds,
        seconds=perf_counter() - start,
    ))
    print("Atlas replica opportunity", {arm: x["outcomes"] for arm, x in details.items()})
    print("Plant calls", dict(tallies), "background calls", background_calls, "Eye arms", eye)


if __name__ == "__main__":
    main()
