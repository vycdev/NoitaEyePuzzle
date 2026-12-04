"""Explain same-source period-nine matches with exact source counts and tied charts."""

from collections import Counter, defaultdict
from itertools import combinations, permutations, product
import json
from math import factorial, prod
from random import Random
from time import perf_counter

import geometry_control as geo
import geometry_replay as projected
import phase_charts
import replay
import screen

PERIOD = 9
MOD = 83
H = 21
CONTROL_SEED = 2990909


def phase_kernel(sequence, period):
    seen = {}
    return tuple(seen.setdefault((i % period, value), i) for i, value in enumerate(sequence))


def multinomial(histogram):
    return factorial(sum(histogram.values())) // prod(factorial(n) for n in histogram.values())


def phase_options(head, shape, available, period, phase):
    blocks = defaultdict(list)
    for i in range(phase, len(shape), period):
        blocks[shape[i]].append(i)
    pins, delayed = {}, []
    for leader, cells in blocks.items():
        known = {head[i] for i in cells if i < len(head)}
        if len(known) > 1:
            return {}
        occurrences = sum(i >= len(head) for i in cells)
        if known:
            pins[leader] = (known.pop(), occurrences)
        else:
            delayed.append(occurrences)
    pinned_characters = {c for c, _ in pins.values()}
    if len(pinned_characters) != len(pins):
        return {}
    mandatory = Counter()
    for character, n in pins.values():
        if n:
            mandatory[character] += n
    if any(n > available.get(c, 0) for c, n in mandatory.items()):
        return {}
    options = Counter()
    untrained = set(available) - pinned_characters
    for assigned in permutations(sorted(untrained), len(delayed)):
        total = mandatory.copy()
        for c, appearances in zip(assigned, delayed):
            total[c] += appearances
        if all(n <= available[c] for c, n in total.items()):
            options[tuple(total[c] for c in available)] += 1
    return options


def kernel_mass(head, shape, histogram, period):
    if phase_kernel(head, period) != shape[:len(head)]:
        return 0
    available = dict(sorted(histogram.items()))
    options = [phase_options(head, shape, available, period, phase) for phase in range(period)]
    states = Counter({tuple(available.values()): 1})
    for distribution in sorted(options, key=len):
        new = Counter()
        for remaining, ways in states.items():
            for use, count in distribution.items():
                rest = tuple(a - b for a, b in zip(remaining, use))
                if min(rest, default=0) >= 0:
                    new[rest] += ways * count
        states = new
    return states.get((0,) * len(available), 0)


def block_cover_mass(head, shape, histogram, period):
    # Independent counting direction: cover all unpinned equality blocks by
    # allocating their cells to one held letter at a time.
    by_shape = defaultdict(list)
    for i, representative in enumerate(shape):
        by_shape[representative].append(i)
    pinned = defaultdict(set)
    needed = histogram.copy()
    open_blocks = []
    for root, positions in by_shape.items():
        labels = {head[i] for i in positions if i < len(head)}
        phase = root % period
        size = sum(i >= len(head) for i in positions)
        if not labels:
            open_blocks.append((phase, size))
        elif len(labels) == 1:
            label = labels.pop()
            if label in pinned[phase]:
                return 0
            pinned[phase].add(label)
            needed[label] -= size
        else:
            return 0
    if any(n < 0 for n in needed.values()):
        return 0
    choices = []
    for label, amount in sorted(needed.items()):
        available = [i for i, (phase, _) in enumerate(open_blocks) if label not in pinned[phase]]
        bundles = []
        for width in range(amount + 1):
            for subset in combinations(available, width):
                if sum(open_blocks[i][1] for i in subset) != amount:
                    continue
                if len({open_blocks[i][0] for i in subset}) != width:
                    continue
                bundles.append(sum(1 << i for i in subset))
        choices.append(bundles)
    covers = Counter({0: 1})
    for bundles in sorted(choices, key=len):
        new = Counter()
        for assigned, multiplicity in covers.items():
            for bundle in bundles:
                if not assigned & bundle:
                    new[assigned | bundle] += multiplicity
        covers = new
    return covers[(1 << len(open_blocks)) - 1]


def small_exact_check():
    checks = 0
    for head, held, period in product(("AB", "AA", "ABC", "CAAB"), ("AABC", "AABB", "ABCC", "ABCD"), (2, 3)):
        variants = sorted(set(permutations(held)))
        shapes = Counter(phase_kernel(head + "".join(text), period) for text in variants)
        assert len(variants) == multinomial(Counter(held))
        for signature, n in shapes.items():
            assert kernel_mass(head, signature, Counter(held), period) == n
            assert block_cover_mass(head, signature, Counter(held), period) == n
            checks += 1
    return checks


def corrected_segment(bodies, panel, anchor, length, arm):
    return tuple((glyph - arm * i) % MOD for i, glyph in enumerate(bodies[panel][anchor:anchor + length], anchor))


def score_catalogue(atlas, bodies, orientations, baseline, draws):
    head = screen.HEADS["SILMÄ"]["B"]
    held = screen.HOLDS["B"]
    literal = phase_kernel(head + held, PERIOD)
    catalogue = defaultdict(list)
    for row, offset, arm in product(atlas, (0, 4), (0, 1)):
        if not phase_charts.fit_in_bounds(atlas, bodies, row, offset, "BB"):
            continue
        left, right = [phase_kernel(corrected_segment(bodies, p, a + offset, H + len(held), arm), PERIOD)
                       for p, a, _ in atlas[row]]
        if left == right and left[:H] == literal[:H]:
            catalogue[left].append((row, offset, PERIOD, "SILMÄ", arm, "BB"))
    assert tuple(sorted(catalogue[literal])) == tuple(sorted(tuple(hit) for hit in baseline["eye_grade"]["exact"]))
    by_count = Counter()
    descriptions = []
    for shape, menus in sorted(catalogue.items()):
        mass = kernel_mass(head, shape, Counter(held), PERIOD)
        assert mass == block_cover_mass(head, shape, Counter(held), PERIOD)
        by_count[len(menus)] += mass
        descriptions.append({"shape": shape, "assignments": menus, "exact_mass": mass})
    total = multinomial(Counter(held))
    by_count[0] = total - sum(by_count.values())
    assert by_count[0] >= 0
    all_menu, _ = phase_charts.roster(atlas, bodies, orientations)
    selected = [case for case in all_menu if case[0][2] == PERIOD and case[0][3] == "SILMÄ" and case[0][-1] == "BB"]
    sampled = Counter()
    for draw in draws:
        shape = phase_kernel(head + draw["B"], PERIOD)
        expected = set(catalogue.get(shape, ()))
        selected_result = phase_charts.menu(selected, draw, detailed=True)
        assert expected == set(selected_result["exact"])
        sampled[len(expected)] += 1
    eye_exact = len(catalogue[literal])
    total_exceeding = sum(count for n, count in by_count.items() if n >= eye_exact)
    full_menu_inc = 1 + sum(n["same_exact_count"] >= eye_exact for n in baseline["null_grades"])
    return {"definitions": descriptions, "denominator": total, "exact_match_distribution": by_count,
            "observed_exact": eye_exact, "exact_tail_numerator": total_exceeding,
            "sampled_subset_counts": sampled, "descriptive_whole_menu_tail": [full_menu_inc, len(draws) + 1],
            "most_disjoint": replay.matching([tuple(p for p, _, _ in atlas[row]) for row, *_ in catalogue[literal]])}


def fit_tied(word, start, corrected):
    keys = [("letter", c) for c in sorted(set(word))]
    phases = [("phase", (i + start) % PERIOD) for i in range(len(word))]
    phase_nodes = sorted(set(phases))
    equations = [(phase, ("letter", c), g) for phase, c, g in zip(phases, word, corrected)]
    status, chart, branches = geo.solve(keys + phase_nodes, equations, geo.inequality_pairs(keys, "letter_collision"))
    by_phase = defaultdict(list)
    for phase, letter, observed in zip(phases, word, corrected):
        by_phase[phase].append((letter, -observed))
    projected_chart, _ = projected.eliminate(word, by_phase)
    if projected_chart is None:
        assert status == "inconsistent_cycle"
    elif len(set(projected_chart.values())) != len(projected_chart):
        assert status == "letter_collision"
    else:
        assert status == "feasible" or status in geo.UNKNOWN
    if chart is not None:
        assert len({chart[key] for key in keys}) == len(keys)
        assert all((chart[c] - chart[p]) % MOD == g for p, c, g in equations)
    return status, chart, branches, equations


def tied_forecasts(full, start, corrected, head_fit):
    if head_fit[0] != "feasible":
        return []
    chart, equations = head_fit[1], head_fit[-1]
    components = geo.geometry.components_bfs(sorted(chart), equations, MOD)
    result = []
    for i, c in enumerate(full[H:], start=H):
        letter = ("letter", c)
        phase = ("phase", (start + i) % PERIOD)
        if letter in components and phase in components:
            a_root, a_value = components[letter]
            b_root, b_value = components[phase]
            if a_root == b_root:
                result.append((i, (a_value - b_value) % MOD, corrected[i]))
    return result


def tied_replay(result, word, start, arm, frame):
    chart = result[1]
    a = {name: key for (kind, key), name in chart.items() if kind == "letter"}
    assert len(a) == len(set(word))
    decoded = []
    for i, c in enumerate(word, start):
        observed = replay.read_observed(frame[i + 1])
        phase = ("phase", i % PERIOD)
        expected = (chart["letter", c] - chart[phase] + arm * i) % MOD
        assert observed == expected
        decoded.append(a[(observed + chart[phase] - arm * i) % MOD])
    assert "".join(decoded) == word


def tied_target(baseline, atlas, bodies, frames):
    records = []
    for row, offset, tag, spelling, arm, order in baseline["eye_grade"]["exact"]:
        assert tag == PERIOD and order == "BB"
        head = screen.HEADS[spelling]["B"]
        word = head + screen.HOLDS["B"]
        for panel, begin, _ in atlas[row]:
            start = begin + offset
            corrected = corrected_segment(bodies, panel, start, len(word), arm)
            head_fit = fit_tied(head, start, corrected[:H])
            full = fit_tied(word, start, corrected)
            if full[0] == "feasible":
                tied_replay(full, word, start, arm, frames[panel])
                assert head_fit[0] == "feasible"
            forecasts = tied_forecasts(word, start, corrected, head_fit)
            records.append({"row": row, "panel": panel, "start": start, "arm": arm,
                            "head": head_fit[0], "full": full[0], "forecasts": forecasts})
    return records


def tied_controls():
    rng = Random(CONTROL_SEED)
    records = []
    for spelling, arm, repeat in product(screen.SPELLINGS, (0, 1), range(6)):
        head = screen.HEADS[spelling]["B"]
        word = head + screen.HOLDS["B"]
        letters = sorted(set(word))
        start = rng.randrange(20, 66)
        chart = dict(zip(letters, rng.sample(range(MOD), len(letters))))
        phase = [rng.randrange(MOD) for _ in range(PERIOD)]
        tied = tuple((chart[c] + phase[i % PERIOD]) % MOD for i, c in enumerate(word, start))
        loose = {}
        for p in range(PERIOD):
            names = sorted({c for i, c in enumerate(word, start) if i % PERIOD == p})
            loose.update({(p, c): g for c, g in zip(names, rng.sample(range(MOD), len(names)))})
        detached = tuple(loose[i % PERIOD, c] for i, c in enumerate(word, start))
        assert phase_kernel(detached, PERIOD) == phase_kernel(word, PERIOD)
        tied_fit = fit_tied(word, start, tied)
        assert tied_fit[0] == "feasible"
        emitted = [(v + arm * i) % MOD for i, v in enumerate(tied, start)]
        physical = replay.reverse_build({"T": [0] * start + emitted})["T"]
        tied_replay(tied_fit, word, start, arm, physical)
        detached_fit = fit_tied(word, start, detached)
        if detached_fit[0] == "feasible":
            emitted = [(v + arm * i) % MOD for i, v in enumerate(detached, start)]
            physical = replay.reverse_build({"T": [0] * start + emitted})["T"]
            tied_replay(detached_fit, word, start, arm, physical)
        records.append((spelling, arm, repeat, tied_fit[0], detached_fit[0]))
    return {"seed": CONTROL_SEED, "controls": records}


def main():
    started = perf_counter()
    tiny = small_exact_check()
    controls = tied_controls()
    baseline = replay.load("phase_charts.json")
    atlas, bodies, frames = replay.physical.load_frames()
    orientations = phase_charts.physical_tags(frames)
    draws = list(replay.null_words(screen.HOLDS))
    probability = score_catalogue(atlas, bodies, orientations, baseline, draws)
    tied = tied_target(baseline, atlas, bodies, frames)
    result = {"tiny_exact_checks": tiny, "catalogue": probability, "tied_controls": controls,
              "matched_legs": tied, "wall_seconds": perf_counter() - started}
    (replay.OUT / "period9.json").write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n")
    print({"exact_distribution": probability["exact_match_distribution"],
           "sampled_distribution": probability["sampled_subset_counts"],
           "exact_tail": (probability["exact_tail_numerator"], probability["denominator"]),
           "descriptive_tail": probability["descriptive_whole_menu_tail"],
           "tied_eye_status": Counter((leg["head"], leg["full"]) for leg in tied),
           "tied_control_status": Counter(case[-1] for case in controls["controls"]),
           "seconds": result["wall_seconds"]})


if __name__ == "__main__":
    main()
