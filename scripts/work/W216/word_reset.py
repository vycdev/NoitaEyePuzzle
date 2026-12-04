"""W216 follow-up F: independent cue advances and zero-based word clocks."""

from collections import Counter, defaultdict
from itertools import product
from math import comb
from random import Random
from time import perf_counter

from replay import HOLDOUT, LENGTHS, NAMES, RANKS, TRAIN, core_positions, equality_kernel
from screen import OUT, fill_body, has_no_double, read_csv, shuffle_bodies, without_frame, write_json
from wide import CUT, joined, joint_grade, relabel_packet


FIRST = (("NULLI", "ERGO"), ("NULLI", "IGITUR"))
SECOND = ("SI", "QUIS")
DATE = ("DATUM",)
ORDERS = {
    (canonical, words[-1]): (words, SECOND, DATE) if canonical else (SECOND, words, DATE)
    for canonical, words in product((True, False), FIRST)
}


def lettering(words):
    return tuple((letter, clock) for word in words for clock, letter in enumerate(word))


def corrected(body, start, specs, step):
    values = tuple((body[start + i] - step * clock) % 83
                   for i, (_, clock) in enumerate(specs))
    chart = dict(zip((letter for letter, _ in specs), values))
    if len(set(chart.values())) != len(chart):
        return None
    if any(chart[letter] != raw for (letter, _), raw in zip(specs, values)):
        return None
    return chart


def atoms(body, words):
    specs = lettering(words)
    for i in range(CUT, len(body) - len(specs) + 1):
        if words == SECOND:
            step = (body[i + 4] - body[i + 1]) % 83
            if (body[i + 5] - body[i]) % 83 != 3 * step % 83:
                continue
        else:
            step = (body[i + 3] - body[i + 2]) % 83
        chart = corrected(body, i, specs, step)
        if chart is not None:
            yield i, step, chart


def scan_form(body, form, cached):
    ordered = ORDERS[form]
    a_w, b_w, _ = ordered
    a, b = [sum(map(len, words)) for words in (a_w, b_w)]
    pairs = 0
    complete = []
    for i, slope_a, chart_a in cached[a_w]:
        for j, slope_b, chart_b in cached[b_w]:
            if j < i + a or j + b + len(DATE[0]) > len(body):
                continue
            chart_ab = joined(chart_a, chart_b)
            if chart_ab is None:
                continue
            pairs += 1
            for k in range(j + b, len(body) - len(DATE[0]) + 1):
                slope_d = (body[k + 3] - chart_ab["U"]) * pow(3, -1, 83) % 83
                chart_d = corrected(body, k, lettering(DATE), slope_d)
                if chart_d is None:
                    continue
                chart_full = joined(chart_ab, chart_d)
                if chart_full is not None:
                    slopes = (slope_a, slope_b, slope_d) if form[0] else (slope_b, slope_a, slope_d)
                    complete.append(((i, j, k), slopes, chart_full))
    return pairs, complete


def oracle_atoms(body, words):
    text = "".join(words)
    clocks = tuple(k for word in words for k in range(len(word)))
    first, second = (0, 5) if words == SECOND else (2, 3)
    strong = []
    for start in range(CUT, len(body) - len(text) + 1):
        raw = body[start:start + len(text)]
        options = [step for step in RANKS
                   if (raw[first] - step * clocks[first]) % 83 == (raw[second] - step * clocks[second]) % 83]
        for step in options:
            tape = tuple((glyph - step * clock) % 83 for glyph, clock in zip(raw, clocks))
            if equality_kernel(text, tape):
                strong.append((start, step, tape))
    return strong


def oracle(body, form):
    ordered = ORDERS[form]
    a, b, d = map("".join, ordered)
    starts_a = oracle_atoms(body, ordered[0])
    starts_b = oracle_atoms(body, ordered[1])
    i_u = (a + b).index("U")
    pairs = 0
    all_hits = {}
    for (i, sa, ra), (j, sb, rb) in product(starts_a, starts_b):
        if i + len(a) > j or j + len(b + d) > len(body):
            continue
        left = ra + rb
        if not equality_kernel(a + b, left):
            continue
        pairs += 1
        for k in range(j + len(b), len(body) - len(d) + 1):
            raw = body[k:k + len(d)]
            for sd in RANKS:
                if raw[3] % 83 != (left[i_u] + sd * 3) % 83:
                    continue
                slots = left + tuple((glyph - sd * clock) % 83 for clock, glyph in enumerate(raw))
                if not equality_kernel(a + b + d, slots):
                    continue
                chart = dict(zip(a + b + d, slots))
                inverse = {rank: letter for letter, rank in chart.items()}
                for start, step, words in zip((i, j, k), (sa, sb, sd), ordered):
                    observed = body[start:start + sum(map(len, words))]
                    produced = []
                    for word in words:
                        produced.extend((chart[letter] + step * clock) % 83 for clock, letter in enumerate(word))
                    assert observed == tuple(produced)
                    for glyph, (letter, clock) in zip(observed, lettering(words)):
                        assert inverse[(glyph - step * clock) % 83] == letter
                slopes = (sa, sb, sd) if form[0] else (sb, sa, sd)
                all_hits[(i, j, k), slopes] = chart
    return pairs, all_hits


def score(bodies, cores, audit=False):
    atoms_by_body = {name: {words: tuple(atoms(body, words)) for words in (*FIRST, SECOND)}
                     for name, body in bodies.items()}
    packet = {}
    for form, order in ORDERS.items():
        local = []
        counts = {}
        common, separate = (defaultdict(lambda: defaultdict(list)) for _ in range(2))
        shape_count = 0
        widths = tuple(sum(map(len, w)) for w in order)
        for name, body in bodies.items():
            shape_count += comb(len(body) - CUT - sum(widths) + 3, 3)
            count, hits = scan_form(body, form, atoms_by_body[name])
            if audit:
                reference_count, reference = oracle(body, form)
                assert count == reference_count
                assert {(positions, slopes): chart for positions, slopes, chart in hits} == reference
            counts[name] = count
            for positions, slopes, chart in hits:
                tail = body[positions[0]:]
                outside = sum(i not in cores[name] for s, w in zip(positions, widths) for i in range(s, s + w))
                key = (slopes, tuple(sorted((letter, (r - chart["D"]) % 83) for letter, r in chart.items())))
                row = {"tail": tail, "outside": outside}
                local.append({"body": name, "positions": positions, "slopes": slopes, "chart": chart, "outside": outside})
                separate[key][name].append(row)
                if len(set(slopes)) == 1:
                    common[key][name].append(row)
        packet[form] = {"pair_counts": counts, "local": local, "shape_count": shape_count,
                        "common": joint_grade(common), "separate": joint_grade(separate)}
    si_counts = {name: len(marks[SECOND]) for name, marks in atoms_by_body.items()}
    return si_counts, packet


def plants(cores):
    rng = Random(2161218)
    cases = []
    train = ("E2", "W3")
    use = (*train, *HOLDOUT)
    for (form, order), distinct_slopes, index in product(ORDERS.items(), (False, True), range(3)):
        raw_steps = tuple(rng.sample(range(2, 83), 3)) if distinct_slopes else (rng.randint(2, 82),) * 3
        ordered_steps = raw_steps if form[0] else (raw_steps[1], raw_steps[0], raw_steps[2])
        letter_set = sorted({letter for cue in order for word in cue for letter in word})
        expected = {}
        phase = dict(zip(use, rng.sample(RANKS, len(use))))
        for j, name in enumerate(use):
            n = LENGTHS[NAMES.index(name)]
            expected[name] = n - 89 + j % 3, n - 30 + index, n - 5
        for _ in range(10_000):
            chart = dict(zip(letter_set, rng.sample(RANKS, len(letter_set))))
            enc = {}
            for name in use:
                outline = {}
                for start, words, step in zip(expected[name], order, ordered_steps):
                    for i, (letter, t) in enumerate(lettering(words), start):
                        outline[i] = (chart[letter] + phase[name] + step * t) % 83
                enc[name] = outline
            if all(all(outline.get(i + 1) != glyph for i, glyph in outline.items()) for outline in enc.values()):
                break
        else:
            raise RuntimeError("no supplied word-reset chart")
        bodies = {name: fill_body(rng, n, enc.get(name, {}) | {0: 66}) for name, n in zip(NAMES, LENGTHS)}
        assert all(has_no_double(body) for body in bodies.values())
        _, rows = score(bodies, cores)
        record = rows[form]
        required = "separate" if distinct_slopes else "common"
        assert record[required]["max"] >= 2
        if distinct_slopes:
            assert record["common"]["max"] == 0
        for name in use:
            found = oracle(bodies[name], form)[1][expected[name], raw_steps]
            assert found == {letter: (r + phase[name]) % 83 for letter, r in chart.items()}
        cases.append({"form": form, "arm": required, "expected": expected,
                      "slopes": raw_steps, "credit": record[required]["max"]})
    return cases


def maximum(result, document_only=False):
    return max(arm["separate"]["max"] for form, arm in result.items() if form[0] or not document_only)


def compare_nulls(bodies, cores, eye, relabel, seed):
    rng = Random(seed)
    scores = Counter()
    locals_by_order = Counter()
    for _ in range(399):
        packet, _ = relabel_packet(bodies, rng) if relabel else shuffle_bodies(bodies, rng, False)
        _, grades = score(packet, cores)
        scores[maximum(grades)] += 1
        locals_by_order[tuple(sum(len(row["local"]) for form, row in grades.items() if form[0] == flag)
                              for flag in (True, False))] += 1
    return {"scores": dict(scores), "locals": [[k, n] for k, n in sorted(locals_by_order.items())],
            "p_numerator": 1 + sum(n for k, n in scores.items() if k >= eye),
            "p_denominator": 400, "seed": seed}


def main():
    start = perf_counter()
    cores = core_positions()
    synthetic = plants(cores)
    print("Word-reset controls completed", flush=True)
    bodies = without_frame(read_csv(False))
    windows, result = score(bodies, cores, audit=True)
    eye = maximum(result, document_only=True)
    print(f"Word-reset SI QUIS windows {windows}; {sum(len(row['local']) for row in result.values())} full placements; max {eye}",
          flush=True)
    histogram = compare_nulls(bodies, cores, eye, False, 2161219)
    relabel = compare_nulls(bodies, cores, eye, True, 2161220)
    write_json(OUT / "word_reset.json", {
        "plants": synthetic, "openers": windows, "eye": [[form, row] for form, row in result.items()],
        "histogram": histogram, "relabel": relabel, "seconds": perf_counter() - start,
    })


if __name__ == "__main__":
    main()
