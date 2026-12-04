"""W221 geometry-preserving rank controls and degree-one/two phase invariants."""

import json
from collections import Counter
from itertools import product
from random import Random
from time import perf_counter

import audit
import screen

MOD = 83
N_CONTROLS = 399


def permutations(bodies):
    rng = Random(2210083)
    names = [name for name in range(MOD) if name != 66]
    for _ in range(N_CONTROLS):
        renamed = dict(zip(names, rng.sample(names, len(names))))
        renamed[66] = 66
        yield {panel: tuple(renamed[g] for g in body) for panel, body in bodies.items()}


def atlas_sites(rows, wide):
    for identifier, intervals in rows.items():
        first, stop = intervals[0][1:]
        for offset in range(stop - first - 15 + 1) if wide else (4, 8):
            yield screen.Site(identifier, offset, tuple((panel, start + offset) for panel, start, _ in intervals))


def all_anchors(sites):
    return sorted({leg for site in sites for leg in site.legs})


def in_bounds(source, anchor, observed):
    return 0 <= anchor + source.start <= anchor + source.stop <= len(observed)


def uu_stages(source, sites, bodies):
    assert tuple(source) == ("A", "B")
    eligible = [[(bodies[panel], t) for panel, t in site.legs] for site in sites]
    flags = [[any(in_bounds(text, t, body) for text in source.values())
              and (body[t + 2] - body[t + 1]) % MOD == 1 for body, t in site] for site in eligible]
    return {"legs": sum(sum(leg) for leg in flags), "registrations_either": sum(any(leg) for leg in flags),
            "registrations_both": sum(all(leg) for leg in flags)}


def audit_menu(words, sites, bodies, score):
    wins = []
    agreements = Counter()
    for site in sites:
        for arm in (0, 1):
            verdicts, legs, _ = audit.evaluate(words, site.legs, bodies, arm)
            for version in ("A", "B"):
                agreements[arm, version] += sum(leg[version][1] for leg in legs)
            agreements[arm, "exact"] += sum(verdict["exact"] for verdict in verdicts.values())
            if any(verdict["qualified"] for verdict in verdicts.values()):
                wins.append(site.legs)
    assert audit.direct_statistics(wins) == score["score"]
    for arm in (0, 1):
        totals = score["arms"][str(arm)]
        for version in ("A", "B"):
            assert agreements[arm, version] == totals[f"{version}_leg_training"]
        assert agreements[arm, "exact"] == sum(totals[f"{order}_exact"] for order in screen.ORDERS)


def repeated(text):
    return tuple((text.index(letter), i) for i, letter in enumerate(text) if text.index(letter) != i)


def triangle(t):
    return t * (t - 1) // 2


def phase(t, rate, acceleration):
    return (t * rate + triangle(t) * acceleration) % MOD


def direct_residues(observed, repeats, rate, acceleration):
    return [(observed[j] - observed[i] - phase(j, rate, acceleration) + phase(i, rate, acceleration)) % MOD
            for i, j in repeats]


def pivot_filter(clause, observed, degree, equations):
    u = (observed[2] - observed[1]) % MOD
    k = (observed[5] - observed[0]) % MOD
    acceleration = ((k - 5 * u) * 50) % MOD if degree == 2 else 0  # 5 * 50 = 1 mod 83
    rate = (u - acceleration) % MOD
    residuals = direct_residues(observed, equations, rate, acceleration)
    first_bad = next((idx for idx, diff in enumerate(residuals) if diff), None)
    if first_bad is not None:
        return (rate, acceleration), (equations[first_bad], residuals[first_bad]), False
    adjusted = [(glyph - phase(i, rate, acceleration)) % MOD for i, glyph in enumerate(observed)]
    return (rate, acceleration), None, len(set(adjusted)) == len(set(clause))


def row_reduction(text, raw, degree):
    rows = []
    for i, j in repeated(text):
        coeff = [j - i, (j - i) * (j + i - 1) // 2][:degree]
        rows.append([value % MOD for value in coeff + [raw[j] - raw[i]]])
    for p in range(degree):
        pivot = next(i for i in range(p, len(rows)) if rows[i][p])
        rows[p], rows[pivot] = rows[pivot], rows[p]
        rows[p] = [(x * pow(rows[p][p], -1, MOD)) % MOD for x in rows[p]]
        for i, row in enumerate(rows):
            if i != p:
                rows[i] = [(value - row[p] * first) % MOD for value, first in zip(row, rows[p])]
    if any(row[-1] for row in rows[degree:]):
        return None
    return tuple(row[-1] for row in rows[:degree]) + (0,) * (2 - degree)


def literal_grade(source, anchor, raw, params):
    if not in_bounds(source, anchor, raw):
        return False, False
    positions = range(source.start, source.stop)
    corrected = [(raw[anchor + j] - phase(j, *params)) % MOD for j in positions]
    repeat_ok = all(corrected[i] == corrected[j] for i, j in repeated(source.full))
    return repeat_ok, repeat_ok and len(set(corrected)) == len(set(source.full))


def verify_residual(physical, panel, anchor, params, failure):
    (i, j), diff = failure
    i_coordinates, i_digits, i_raw = physical[panel][anchor + i + audit.TRIM]
    j_coordinates, j_digits, j_raw = physical[panel][anchor + j + audit.TRIM]
    assert i_coordinates != j_coordinates and i_digits == audit.base5(i_raw) and j_digits == audit.base5(j_raw)
    assert (j_raw - i_raw - phase(j, *params) + phase(i, *params)) % MOD == diff


def orbit_scan(source, anchors, bodies, degree, physical=None):
    clause = source["A"].clause
    equations = repeated(clause)
    cases = {}
    counts = Counter()
    for panel, anchor in anchors:
        raw = bodies[panel][anchor:anchor + len(clause)]
        assert len(raw) == len(clause)
        params, failure, injective_head = pivot_filter(clause, raw, degree, equations)
        counts["anchors"] += 1
        if physical is not None:
            independent = row_reduction(clause, raw, degree)
            assert independent == (params if failure is None else None)
            if failure is not None:
                verify_residual(physical, panel, anchor, params, failure)
        if failure is not None:
            counts["repeat_failed"] += 1
            continue
        if physical is not None:
            adjusted = [(glyph - phase(j, *independent)) % MOD for j, glyph in enumerate(raw)]
            assert injective_head == (audit.canonical(clause) == audit.canonical(adjusted))
        counts["repeat_compatible"] += 1
        counts["head_exact"] += injective_head
        flags = {}
        for version, text in source.items():
            bounded = in_bounds(text, anchor, bodies[panel])
            counts[f"{version}_bounded_repeat_heads"] += bounded
            repeats_ok, recon = literal_grade(text, anchor, bodies[panel], params)
            counts[f"{version}_repeat_compatible_excerpts"] += repeats_ok
            counts[f"{version}_exact_excerpts"] += recon
            flags[version] = recon
            if bounded and physical is not None:
                adjusted = [(bodies[panel][anchor + j] - phase(j, *independent)) % MOD
                            for j in range(text.start, text.stop)]
                assert recon == (audit.canonical(text.full) == audit.canonical(adjusted))
                if recon:
                    by_letter = {letter: adjusted[text.full.index(letter)] for letter in set(text.full)}
                    for j, letter in enumerate(text.full, text.start):
                        glyph = (by_letter[letter] + phase(j, *independent)) % MOD
                        assert audit.base5(glyph) == physical[panel][anchor + j + audit.TRIM][1]
        cases[panel, anchor] = dict(injective_head=injective_head, exact=flags)
    return counts, cases


def paired_scan(sites, cases):
    counts = Counter(registrations=len(sites), nominal_assignments=len(sites) * 4)
    for site in sites:
        left, right = (cases.get(leg) for leg in site.legs)
        if left is None or right is None:
            continue
        counts["both_repeat_heads"] += 1
        counts["both_exact_heads"] += left["injective_head"] and right["injective_head"]
        for order in screen.ORDERS:
            counts[f"exact_{order}"] += left["exact"][order[0]] and right["exact"][order[1]]
    return counts


def exhaustive_phase_matches(text, glyphs, degree):
    relationships = repeated(text)
    choices = product(range(MOD), range(MOD) if degree == 2 else (0,))
    return [(rate, acceleration) for rate, acceleration in choices
            if all((glyphs[j] - glyphs[i] - phase(j, rate, acceleration) + phase(i, rate, acceleration)) % MOD == 0
                   for i, j in relationships)]


def phase_plants(source):
    rng = Random(2212212)
    stages = {}
    clause = source["A"].clause
    relationships = repeated(clause)
    for degree in (1, 2):
        counts = Counter()
        for i in range(12):
            order = ("AB", "BA")[i % 2]
            no_double = []
            for leg, version in enumerate(order):
                text = source[version]
                pos = range(text.start, text.stop)
                names = sorted(set(text.full))
                chart = dict(zip(names, rng.sample(range(MOD), len(names))))
                params = (rng.randrange(1 if degree == 1 else 0, MOD), rng.randrange(1, MOD) if degree == 2 else 0)
                glyphs = [(chart[letter] + phase(j, *params)) % MOD for j, letter in zip(pos, text.full)]
                head = glyphs[-text.start:-text.start + len(clause)]
                assert pivot_filter(clause, head, degree, relationships) == (params, None, True)
                assert row_reduction(clause, head, degree) == params
                assert literal_grade(text, -text.start, glyphs, params) == (True, True)
                reverse = {value: key for key, value in chart.items()}
                restored = "".join(reverse[(glyph - phase(j, *params)) % MOD] for j, glyph in zip(pos, glyphs))
                assert restored == text.full
                no_double.append(all(a != b for a, b in zip(glyphs, glyphs[1:])))
                counts["supplied_cells"] += len(glyphs)
                if i < 6:
                    assert exhaustive_phase_matches(clause, head, degree) == [params]
                    counts["exhaustively_replayed_positive_legs"] += 1
                    if leg == 0:
                        head[13] = (head[13] + 1) % MOD
                        assert pivot_filter(clause, head, degree, relationships)[1] is not None
                        assert row_reduction(clause, head, degree) is None
                        assert exhaustive_phase_matches(clause, head, degree) == []
                        counts["corrupted_legs_rejected"] += 1
            counts["pairs"] += 1
            counts["no_double_pairs"] += all(no_double)
        stages[degree] = counts
    return stages


def main():
    started = perf_counter()
    primary = audit.load_json(audit.OUT / "primary.json")
    words = audit.source_words(primary)
    rows, bodies, physical = audit.load_frames()
    source, _ = screen.load_sources({})
    controls = phase_plants(source)
    original, expanded = (tuple(atlas_sites(rows, wide)) for wide in (False, True))
    anchors = {"original": all_anchors(original), "expanded_atlas": all_anchors(expanded),
               "all_bodies": [(panel, anchor) for panel, body in bodies.items() for anchor in range(len(body) - 14)]}
    result = {"schedule_plants": controls, "eyes": {}, "rank_permutations": {}}
    control_summary = result["rank_permutations"]
    result["eyes"]["primary_UU"] = uu_stages(source, original, bodies)
    identity = screen.menu(source, original, bodies)
    assert all(identity[field] == primary["eyes"][field] for field in identity if field != "details")
    audit_menu(words, original, bodies, identity)
    for degree in (1, 2):
        by_layer = result["eyes"][degree] = {}
        for layer, census in anchors.items():
            totals, hits = orbit_scan(source, census, bodies, degree, physical)
            by_layer[layer] = {"counts": totals, "repeat_head_sites": [[*k, entry] for k, entry in hits.items()]}
            if layer != "all_bodies":
                by_layer[layer]["pairs"] = paired_scan(original if layer == "original" else expanded, hits)

    hist = {name: Counter() for name in ("score", "total_exact_0", "total_exact_1", "training_0", "training_1",
                                       "uu_legs", "uu_registrations_either", "uu_registrations_both")}
    phase_hist = {degree: {name: Counter() for name in ("repeat_anchors", "head_anchors", "exact_excerpts",
                                                       "paired_repeat_heads", "paired_exact_heads", "exact_pairs")}
                  for degree in (1, 2)}
    for renamed in permutations(bodies):
        screened = screen.menu(source, original, renamed)
        audit_menu(words, original, renamed, screened)
        hist["score"][screened["score"]] += 1
        for arm in (0, 1):
            counts = screened["arms"][str(arm)]
            hist[f"training_{arm}"][counts["B_leg_training"]] += 1
            hist[f"total_exact_{arm}"][sum(counts[f"{order}_exact"] for order in screen.ORDERS)] += 1
        for name, count in uu_stages(source, original, renamed).items():
            hist[f"uu_{name}"][count] += 1
        for degree in (1, 2):
            totals, hits = orbit_scan(source, anchors["expanded_atlas"], renamed, degree)
            joint = paired_scan(expanded, hits)
            counters = phase_hist[degree]
            counters["repeat_anchors"][totals["repeat_compatible"]] += 1
            counters["head_anchors"][totals["head_exact"]] += 1
            counters["exact_excerpts"][totals["A_exact_excerpts"] + totals["B_exact_excerpts"]] += 1
            counters["paired_repeat_heads"][joint["both_repeat_heads"]] += 1
            counters["paired_exact_heads"][joint["both_exact_heads"]] += 1
            counters["exact_pairs"][sum(joint[f"exact_{order}"] for order in screen.ORDERS)] += 1

    control_summary.update(draws=N_CONTROLS, primary=hist, expanded_atlas=phase_hist,
                           inclusive_primary_tail=[1 + sum(n for score, n in hist["score"].items()
                                                           if score >= identity["score"]), N_CONTROLS + 1])
    result["seconds"] = perf_counter() - started
    (audit.OUT / "clock.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
