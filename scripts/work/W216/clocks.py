"""W216 follow-up B: chart-independent raw-glyph bounds and DATUM anchors."""

from collections import Counter, defaultdict
from itertools import combinations, product
from random import Random
from time import perf_counter

from replay import HOLDOUT, LENGTHS, NAMES, RANKS, TRAIN, core_positions
from screen import MENU, ORDERS, OUT, PAIRS, assignment, fill_body, read_csv, without_frame, write_json


SHIFTS = tuple(range(-39, 40))
TRAILS = (0, 4, 8)


def outside_tail(body, core):
    return [i for i in range(40) if len(body) - 40 + i not in core]


def as_cells(mask):
    return tuple(i for i in range(40) if mask & (1 << i))


def upper_bounds(bodies, cores, replay=False):
    tails = {name: body[-40:] for name, body in bodies.items()}
    result = {}
    for hold in HOLDOUT:
        outside = outside_tail(bodies[hold], cores[hold])
        equality = {
            name: {
                shift: sum(1 << i for i in outside if 0 <= i + shift < 40
                           and tails[hold][i] == tails[name][i + shift])
                for shift in SHIFTS
            }
            for name in TRAIN
        }
        no_shift = offset = (0, (), (), ())
        for a, b in PAIRS:
            same_cells = as_cells(equality[a][0] | equality[b][0])
            no_shift = max(no_shift, (len(same_cells), (a, b), (0, 0), same_cells))
            for sa, sb in product(SHIFTS, repeat=2):
                cells_mask = equality[a][sa] | equality[b][sb]
                cells_count = bin(cells_mask).count("1")
                if cells_count >= offset[0]:
                    offset = max(offset, (cells_count, (a, b), (sa, sb), as_cells(cells_mask)))
        if replay:
            assert (no_shift, offset) == direct_bounds(tails, hold, outside)
        result[hold] = {"same_clock": no_shift, "shifted": offset, "outside": outside}
    return result


def direct_bounds(tails, hold, outside):
    """Independently join equal-glyph positions and count explicit offset sets."""
    target = tails[hold]
    rows = {}
    for train in TRAIN:
        coincidences = {shift: set() for shift in SHIFTS}
        for j, glyph in enumerate(tails[train]):
            for i in outside:
                if target[i] == glyph:
                    coincidences[j - i].add(i)
        rows[train] = coincidences
    maxima = {}
    for label, offsets in (("same", (0,)), ("shifted", SHIFTS)):
        def compare(a, b, sa, sb):
            cells = rows[a][sa].union(rows[b][sb])
            return len(cells), (a, b), (sa, sb), tuple(sorted(cells))

        maxima[label] = max(compare(a, b, sa, sb)
                            for a, b in combinations(sorted(TRAIN), 2)
                            for sa, sb in product(offsets, repeat=2))
    return maxima["same"], maxima["shifted"]


def possible_dates(tail):
    return {trailing: tail[35 - trailing:40 - trailing] for trailing in range(21)}


def date_checks(bodies, replay=True):
    dates = {name: possible_dates(body[-40:]) for name, body in bodies.items()}
    synchronized = set()
    dated = set()
    for a, b in combinations(sorted(NAMES), 2):
        for trailing in TRAILS:
            if dates[a][trailing] == dates[b][trailing]:
                synchronized.add((a, trailing, b, trailing))
        for ta, tb in product(range(21), repeat=2):
            if dates[a][ta] == dates[b][tb]:
                dated.add((a, ta, b, tb))
    if replay:
        by_date = defaultdict(list)
        by_date_and_clock = defaultdict(list)
        for name, intervals in dates.items():
            for trailing, window in intervals.items():
                by_date[window].append((name, trailing))
                if trailing in TRAILS:
                    by_date_and_clock[trailing, window].append((name, trailing))

        def pairs(groups):
            return {(*x, *y) for group in groups.values()
                    for x, y in combinations(sorted(group), 2) if x[0] != y[0]}

        assert synchronized == pairs(by_date_and_clock)
        assert dated == pairs(by_date)
    return {"same_body_end_clock": sorted(synchronized), "same_date_clock": sorted(dated)}


def clock_plant(rng, index, private):
    gaps = (index + 1, index % 4, 0)
    points = assignment(ORDERS["documented"], *gaps)
    training = PAIRS[index]
    shifts = (-5, -2) if private else (0, 0)
    source = {}
    for clock, letter in points:
        previous = source.get(clock - 1, ("", None))[1]
        chart = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", rng.sample([g for g in RANKS if g != previous], 26)))
        source[clock] = letter, chart[letter]
    groups = dict(zip(training, shifts)) | dict.fromkeys(HOLDOUT, 0)
    bodies = {}
    for name, length in zip(NAMES, LENGTHS):
        prescribed = {0: 66}
        if name in groups:
            prescribed |= {length - 40 + clock + groups[name]: glyph
                           for clock, (_, glyph) in source.items()}
        bodies[name] = fill_body(rng, length, prescribed)
    return bodies, training, shifts, source


def test_plants(cores):
    rng = Random(2161210)
    cases = []
    for private, index in product((False, True), range(12)):
        bodies, training, shifts, source = clock_plant(rng, index, private)
        scores = upper_bounds(bodies, cores)
        counts = {}
        for hold in HOLDOUT:
            outside = outside_tail(bodies[hold], cores[hold])
            target = bodies[hold][-40:]
            checked = []
            for clock, (letter, glyph) in source.items():
                assert letter in "NULLIERGOSIQDATM"
                assert target[clock] == glyph
                assert all(bodies[name][-40:][clock + s] == glyph
                           for name, s in zip(training, shifts))
                if clock in outside:
                    checked.append(clock)
            bound = "shifted" if private else "same_clock"
            assert len(checked) <= scores[hold][bound][0]
            counts[hold] = len(checked)
        assert sum(count >= 8 for count in counts.values()) >= 2
        dates = date_checks(bodies)
        assert all((a, 0, b, 0) in dates["same_body_end_clock"] for a, b in combinations(sorted(HOLDOUT), 2))
        expected = sorted({(name, -s) for name, s in zip(training, shifts)} | {(name, 0) for name in HOLDOUT})
        assert all((*a, *b) in dates["same_date_clock"] for a, b in combinations(expected, 2))
        cases.append({"private": private, "training": training, "shifts": shifts, "true_counts": counts,
                      "proved_max": {name: [scores[name][arm][0] for arm in ("same_clock", "shifted")]
                                     for name in HOLDOUT}})
    return cases


def mask_opportunities(cores):
    results = {}
    for order, settings in MENU.items():
        by_trail = Counter()
        patterns = Counter()
        distinct_geometries = 0
        all_positions_outside = 0
        for step, g1, g2, trailing, points, _ in settings:
            if step:
                continue
            counts = {name: sum(LENGTHS[NAMES.index(name)] - 40 + i not in cores[name] for i, _ in points)
                      for name in HOLDOUT}
            eligible = tuple(name for name, n in counts.items() if n >= 8)
            patterns[eligible] += 1
            if len(eligible) >= 2:
                by_trail[trailing] += 1
                distinct_geometries += bool(g1 or g2 or trailing)
            all_positions_outside += sum(n == 20 for n in counts.values())
        results[order] = {"by_trailing": dict(by_trail), "distinct_capable": distinct_geometries,
                          "patterns": [[names, n] for names, n in sorted(patterns.items())],
                          "body_placements_without_any_overlap": all_positions_outside}
    return results


def main():
    start = perf_counter()
    cores = core_positions()
    plants = test_plants(cores)
    bodies = without_frame(read_csv(False))
    bounds = upper_bounds(bodies, cores, replay=True)
    dates = date_checks(bodies)
    geometry = mask_opportunities(cores)
    write_json(OUT / "clocks.json", {
        "plants": plants, "eye": bounds, "dates": dates, "geometry": geometry,
        "outside_coordinates_are_final40_clocks": True,
        "seconds": perf_counter() - start,
    })
    print(bounds, dates, geometry, flush=True)


if __name__ == "__main__":
    main()
