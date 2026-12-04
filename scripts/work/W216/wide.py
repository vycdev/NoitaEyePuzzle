"""W216 follow-up E: source-attested spelling forms across the entire suffix."""

from collections import Counter, defaultdict
from itertools import combinations, product
from math import comb
from random import Random
from time import perf_counter

from replay import HOLDOUT, LENGTHS, NAMES, RANKS, TRAIN, core_positions, equality_kernel
from screen import OUT, fill_body, has_no_double, read_csv, shuffle_bodies, without_frame, write_json


CUT = 24
FIRST = ("NULLIERGO", "NULLIIGITUR")
SECOND = "SIQUIS"
DATES = ("DATUM", "DAT", "DATA")
FORMS = {
    (canonical, first, date): (first, SECOND, date) if canonical else (SECOND, first, date)
    for canonical, first, date in product((True, False), FIRST, DATES)
}


def chart_at(body, start, clause, slope):
    chart = {}
    seen = set()
    for i, letter in enumerate(clause, start):
        rank = (body[i] - slope * (i - len(body) + 1)) % 83
        if letter in chart:
            if chart[letter] != rank:
                return None
        elif rank in seen:
            return None
        else:
            chart[letter] = rank
            seen.add(rank)
    return chart


def joined(first, second):
    if any(letter in first and first[letter] != rank for letter, rank in second.items()):
        return None
    joined_chart = first | second
    return joined_chart if len(set(joined_chart.values())) == len(joined_chart) else None


def siquis_candidates(body):
    for start in range(CUT, len(body) - len(SECOND) + 1):
        slope = (body[start + 5] - body[start]) * pow(5, -1, 83) % 83
        if (body[start + 4] - body[start + 1]) % 83 != 3 * slope % 83:
            continue
        chart = chart_at(body, start, SECOND, slope)
        if chart is not None:
            yield start, slope, chart


def scan_form(body, siquis, form):
    canonical, first, date = form
    complete = []
    pair_rows = 0
    for si_at, slope, si_chart in siquis:
        starts = (range(CUT, si_at - len(first) + 1) if canonical
                  else range(si_at + len(SECOND), len(body) - len(first) - len(date) + 1))
        for nulli_at in starts:
            begin, middle = (nulli_at, si_at) if canonical else (si_at, nulli_at)
            date_min = middle + (len(SECOND) if canonical else len(first))
            if date_min > len(body) - len(date):
                continue
            nulli_chart = chart_at(body, nulli_at, first, slope)
            if nulli_chart is None:
                continue
            merged = joined(nulli_chart, si_chart)
            if merged is None:
                continue
            pair_rows += 1
            for final in range(date_min, len(body) - len(date) + 1):
                date_chart = chart_at(body, final, date, slope)
                if date_chart is not None:
                    combined = joined(merged, date_chart)
                    if combined is not None:
                        complete.append(((begin, middle, final), slope, combined))
    return pair_rows, complete


def independent_check(body, form):
    """Enumerate left-to-right placements using corrected equality kernels."""
    a, b, d = FORMS[form]
    n = len(body)
    canonical = form[0]
    possible_si = {}
    for i in range(CUT, n - 5):
        j = i + 1
        for step in RANKS:
            if (body[j + 3] - body[j] - 3 * step) % 83 == 0:
                if (body[i + 5] - body[i] - 5 * step) % 83 == 0:
                    values = tuple((body[k] + step * (n - 1 - k)) % 83 for k in range(i, i + 6))
                    if equality_kernel(SECOND, values):
                        possible_si[i] = step
                break

    pairs = 0
    full = {}
    total_shapes = 0
    for i in range(CUT, n - len(a) - len(b) - len(d) + 1):
        for j in range(i + len(a), n - len(b) - len(d) + 1):
            total_shapes += (n - len(d)) - (j + len(b)) + 1
            slope = possible_si.get(j if canonical else i)
            if slope is None:
                continue
            one_two = (*range(i, i + len(a)), *range(j, j + len(b)))
            xy = tuple((body[k] + slope * (n - 1 - k)) % 83 for k in one_two)
            if not equality_kernel(a + b, xy):
                continue
            pairs += 1
            for k in range(j + len(b), n - len(d) + 1):
                xyz = xy + tuple((body[z] + slope * (n - 1 - z)) % 83 for z in range(k, k + len(d)))
                if not equality_kernel(a + b + d, xyz):
                    continue
                chart = dict(zip(a + b + d, xyz))
                inverse = {value: name for name, value in chart.items()}
                for position, letter in zip((*one_two, *range(k, k + len(d))), a + b + d):
                    rank = (body[position] + slope * (n - 1 - position)) % 83
                    assert inverse[rank] == letter
                    assert (chart[letter] - slope * (n - 1 - position)) % 83 == body[position]
                full[(i, j, k), slope] = chart
    assert total_shapes == comb(n - CUT - len(a + b + d) + 3, 3)
    return pairs, full


def eligible_choices(group):
    for name in HOLDOUT:
        available = [row for row in group.get(name, ()) if row["outside"] >= 8]
        if available:
            yield available


def joint_grade(groups):
    best = training_groups = qualified = 0
    for group in groups.values():
        members = set(TRAIN).intersection(group)
        pair_count = comb(len(members), 2)
        if not pair_count:
            continue
        training_groups += pair_count
        choices = tuple(eligible_choices(group))
        score = max(len({row["tail"] for row in selection}) for selection in product(*choices))
        best = max(best, score)
        if score >= 2:
            qualified += pair_count
    return {"max": best, "training_pair_charts": training_groups, "qualified": qualified}


def scan(bodies, cores, audit=False):
    all_siquis = {name: tuple(siquis_candidates(body)) for name, body in bodies.items()}
    detailed = {}
    for form, clauses in FORMS.items():
        local = []
        pair_rows = {}
        cases = []
        common, private = (defaultdict(lambda: defaultdict(list)) for _ in range(2))
        for name, body in bodies.items():
            n = len(body)
            count, hits = scan_form(body, all_siquis[name], form)
            pair_rows[name] = count
            if audit:
                reference_count, reference = independent_check(body, form)
                assert count == reference_count
                assert {(placement, slope): chart for placement, slope, chart in hits} == reference
            for starts, slope, chart in hits:
                tail = body[starts[0]:]
                terms = tuple(n - i for i in starts)
                corrected = tuple(sorted(chart.items()))
                normalized = tuple((letter, (r - chart["D"]) % 83) for letter, r in corrected)
                outside = sum(i not in cores[name] for start, cue in zip(starts, clauses)
                              for i in range(start, start + len(cue)))
                row = {"name": name, "starts": starts, "advance": slope, "chart": chart,
                       "outside": outside}
                local.append(row)
                witness = {"tail": tail, "outside": outside}
                common[slope, terms, corrected][name].append(witness)
                private[slope, normalized][name].append(witness)
            cases.append(comb(n - CUT - sum(map(len, clauses)) + 3, 3))
        detailed[form] = {"two_cue_rows": pair_rows, "local": local,
                          "common": joint_grade(common), "private": joint_grade(private),
                          "placement_count": sum(cases)}
    return {name: len(marks) for name, marks in all_siquis.items()}, detailed


def make_plant(rng, index, private, form):
    clauses = FORMS[form]
    train_pairs = tuple(combinations(("E2", "E3", "W3"), 2))
    training = train_pairs[index % len(train_pairs)]
    planted = (*training, *HOLDOUT)
    expected = {}
    letters = sorted(set("".join(clauses)))
    phase = dict(zip(planted, rng.sample(RANKS, len(planted)))) if private else dict.fromkeys(planted, 0)
    slope = rng.randint(2, 82)
    for k, name in enumerate(planted):
        n = LENGTHS[NAMES.index(name)]
        wiggle = k % 3 if private else 0
        expected[name] = (n - 89 + wiggle, n - 30 + wiggle, n - len(clauses[-1]))
        assert expected[name][0] >= CUT
    for _ in range(10_000):
        chart = dict(zip(letters, rng.sample(RANKS, len(letters))))
        outlines = {}
        for name, starts in expected.items():
            n = LENGTHS[NAMES.index(name)]
            outlines[name] = {i: (chart[letter] + phase[name] + slope * (i - n + 1)) % 83
                              for start, clause in zip(starts, clauses)
                              for i, letter in enumerate(clause, start)}
        if all(all(outline.get(i + 1) != glyph for i, glyph in outline.items()) for outline in outlines.values()):
            break
    else:
        raise RuntimeError("no supplied wide-crib chart")
    # Use a gap far from the cue boundaries for fixed distinct strings.
    for name, marker in zip(planted, rng.sample(RANKS, len(planted))):
        outlines[name][expected[name][0] + 30] = marker
    bodies = {}
    for name, n in zip(NAMES, LENGTHS):
        bodies[name] = fill_body(rng, n, outlines.get(name, {}) | {0: 66})
        assert has_no_double(bodies[name])
    return bodies, training, expected, slope, chart, phase


def test_plants(cores):
    rng = Random(2161215)
    results = []
    for index, form in enumerate(FORMS):
        for private in (False, True):
            bodies, training, expected, slope, chart, phase = make_plant(rng, index, private, form)
            _, scan_result = scan(bodies, cores)
            result = scan_result[form]
            for name, starts in expected.items():
                reference = independent_check(bodies[name], form)[1][starts, slope]
                shifted = {letter: (r + phase[name]) % 83 for letter, r in chart.items()}
                assert reference == shifted
                assert any(row["name"] == name and row["starts"] == starts and row["chart"] == shifted
                           for row in result["local"])
            law = "private" if private else "common"
            assert result[law]["max"] >= 2
            results.append({"form": form, "law": law, "training": training, "slope": slope,
                            "positions": expected, "max": result[law]["max"]})
    return results


def relabel_packet(bodies, rng):
    for attempt in range(1, 10_001):
        forward = rng.sample(RANKS, len(RANKS))
        if all(forward[body[CUT]] != body[CUT - 1] for body in bodies.values()):
            return {name: body[:CUT] + tuple(forward[g] for g in body[CUT:])
                    for name, body in bodies.items()}, attempt
    raise RuntimeError("no joint rank relabelling within rejection cap")


def maximum(details, documented_only=False):
    return max(row[law]["max"] for form, row in details.items() for law in ("common", "private")
               if form[0] or not documented_only)


def evaluation(bodies, cores, eye_score, seed, relabel):
    rng = Random(seed)
    scores = Counter()
    complete = Counter()
    attempts_max = 0
    for _ in range(399):
        if relabel:
            packet, attempts = relabel_packet(bodies, rng)
        else:
            packet, attempts = shuffle_bodies(bodies, rng, False)
        attempts_max = max(attempts_max, attempts)
        _, details = scan(packet, cores)
        scores[maximum(details)] += 1
        complete[tuple(sum(len(row["local"]) for form, row in details.items() if form[0] == flag)
                       for flag in (True, False))] += 1
    return {"scores": dict(scores), "local_rows": [[key, value] for key, value in sorted(complete.items())],
            "p_numerator": 1 + sum(n for k, n in scores.items() if k >= eye_score),
            "p_denominator": 400, "attempts_max": attempts_max}


def main():
    start = perf_counter()
    cores = core_positions()
    plants = test_plants(cores)
    print("Wide packet controls passed", flush=True)
    bodies = without_frame(read_csv(False))
    windows, details = scan(bodies, cores, audit=True)
    eye = maximum(details, documented_only=True)
    print(f"Wide Eye SIQUIS windows {windows}; {sum(len(row['local']) for row in details.values())} full placements; max {eye}",
          flush=True)
    controls = {
        "histogram": evaluation(bodies, cores, eye, 2161216, False),
        "relabel": evaluation(bodies, cores, eye, 2161217, True),
    }
    write_json(OUT / "wide.json", {"plants": plants, "eye": [[form, details[form]] for form in FORMS],
                                   "windows": windows, "nulls": controls, "seconds": perf_counter() - start})


if __name__ == "__main__":
    main()
