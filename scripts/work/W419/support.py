"""Construct synthetic no-double, full-support affine-wheel witnesses."""

import random
from collections import Counter
from itertools import groupby, product
from time import perf_counter

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

from source_repairs import rank_dp
from trial import pairwise
from wheel import (
    HERE, INDEX, MENU, NOTE, RESULTS, SIZES, Wheel, cursor_schedule, eye_data, reference_schedule,
    sha, source_data, triangles, utc, write_json,
)

SEED = 2026120541905
P = 83
INDICATOR = 66


def support_union(setting, csv_schedule, independent_schedule, alphabets):
    wheel = Wheel(setting)
    forward = [wheel.direct[setting.coefficients(j)] for j in range(12)]
    effective = [wheel.reference[setting.coefficients(j)] for j in range(12)]
    inverse = [tuple(row.index(c) for c in range(P)) for row in effective]
    coverage = {}
    for allowed_name, ranks in alphabets.items():
        phase_image = [set(chart[p] for p in ranks) for chart in forward]
        inverse_image = [{r for r in range(P) if chart[r] in ranks} for chart in inverse]
        results = []
        for u, d in product(range(12), repeat=2):
            starts = (u, d)
            active = {int((v.cursors[v.direction] + starts[v.direction]) % 12)
                      for row in csv_schedule.values() for v in row}
            other = {(v.cursors[v.direction] + starts[v.direction]) % 12
                     for row in independent_schedule.values() for v in row}
            visible = set.union(*(phase_image[j] for j in active))
            independent = set.union(*(inverse_image[j] for j in other))
            assert independent == visible and active == other
            results.append(sorted(set(range(P)) - visible))
        coverage[allowed_name] = dict(
            distinct_signatures=len({tuple(item) for item in results}), zero_start_payload_missing=results[0],
            zero_start_canonical_missing=[c for c in results[0] if c != INDICATOR],
            starts_by_canonical_missing=dict(Counter(len(set(item) - {INDICATOR}) for item in results)),
            starts_by_payload_missing=dict(Counter(map(len, results))),
        )
    return coverage


def anchor_locations(widths, parity):
    anchors, start = [], 0
    for n, selection in zip(widths, parity):
        anchors.extend(i + start for i in range(1, n) if i % 2 == selection)
        start += n
    return np.array(anchors, dtype=np.int16)


def support_witness(setting, schedule, allowed, missing, widths):
    wheel = Wheel(setting)
    visits = [v for panel in schedule.values() for v in panel]
    backward = np.asarray([wheel.inverse[v.coefficients] for v in visits])
    legal = np.zeros(P, dtype=bool)
    legal[list(allowed)] = True
    targets = np.array([c for c in range(P) if c != INDICATOR])
    outside = np.isin(targets, missing)
    inverse_feasible = legal[backward[:, targets].T] | outside[:, None]
    for serial, parity in enumerate(product((0, 1), repeat=len(widths)), 1):
        anchors = anchor_locations(widths, parity)
        feasible = csr_matrix(inverse_feasible[:, anchors])
        assignment = maximum_bipartite_matching(feasible, perm_type="column")
        if np.any(assignment < 0):
            continue
        placement = {int(anchors[position]): int(rank) for rank, position in zip(targets, assignment)}
        assert len(placement) == len(targets)
        assert all(inverse_feasible[i, anchors[j]] for i, j in enumerate(assignment))
        packing, left = {}, 0
        for panel, visits in schedule.items():
            previous, out = INDICATOR, []
            for i, visit in enumerate(visits, left):
                if i in placement:
                    following = placement[i]
                else:
                    forbidden = {previous, placement.get(i + 1)}
                    following = next(c for c in range(P) if c not in forbidden and legal[backward[i, c]])
                assert previous != following
                out.append(following)
                previous = following
            left += len(visits)
            packing[panel] = tuple(out)
        return packing, serial
    return None, 2 ** len(widths)


def repair(canonical, alphabet_size, indicator):
    """Minimum edits to no-doubles plus the entire canonical rank inventory."""
    baseline = {value for row in canonical.values() for value in row} | {indicator}
    absent = sorted(set(range(alphabet_size)) - baseline)
    changed = {panel: set() for panel in canonical}
    kept = {indicator}
    for panel, body in canonical.items():
        framed = (indicator, *body)
        start = 0
        for value, group in groupby(framed):
            width = len(tuple(group))
            changed[panel].update(i - 1 for i in range(start + 1, start + width, 2))
            if start != 0:
                kept.add(value)
            start += width
    assert kept == baseline
    no_double_min = sum(map(len, changed.values()))
    reserve = {indicator}
    extras = max(0, len(absent) - no_double_min)
    for panel, body in canonical.items():
        for i, glyph in enumerate(body):
            if i in changed[panel]:
                continue
            if glyph not in reserve:
                reserve.add(glyph)
            elif extras:
                changed[panel].add(i)
                extras -= 1
    assert extras == 0 and reserve == baseline

    output, missing = {}, iter(absent)
    for p, slots in changed.items():
        body = canonical[p]
        forced = {}
        for i in sorted(slots):
            target = next(missing, None)
            if target is not None:
                forced[i] = target
        row = list(body)
        for i, x in forced.items():
            row[i] = x
        for i in range(len(row)):
            previous = indicator if i == 0 else row[i - 1]
            if i in slots and i not in forced:
                following = row[i + 1] if i + 1 < len(row) else None
                row[i] = next(x for x in range(alphabet_size) if x not in {previous, following, body[i]})
        assert all(a != b for a, b in pairwise((indicator, *row)))
        assert sum(a != b for a, b in zip(body, row)) == len(slots)
        output[p] = tuple(row)
    retained = {indicator} | {v for row in output.values() for v in row}
    assert retained == set(range(alphabet_size))
    actual = sum(map(len, changed.values()))
    assert actual == max(no_double_min, len(absent))
    return output, dict(edits=actual, no_double_min=no_double_min, initially_missing=len(absent))


def tiny_suite():
    rng = random.Random(SEED)
    legal = {}
    trials = 0
    for _ in range(96):
        n1, n2, indicator = rng.randrange(2, 4), rng.randrange(2, 4), rng.randrange(5)
        if (n1, n2, indicator) not in legal:
            legal[n1, n2, indicator] = [
                candidate for candidate in product(range(5), repeat=n1 + n2)
                if len({indicator, *candidate}) == 5
                and all(a != b for cut in (candidate[:n1], candidate[n1:])
                        for a, b in pairwise((indicator, *cut)))
            ]
        original = tuple(rng.randrange(5) for _ in range(n1 + n2))
        _, observed = repair({"E": original[:n1], "W": original[n1:]}, 5, indicator)
        candidates = legal[n1, n2, indicator]
        expected = min(sum(p != q for p, q in zip(candidate, original)) for candidate in candidates)
        assert observed["edits"] == expected
        trials += len(candidates)
    return dict(cases=96, legal_packets_tested=trials, shapes=len(legal))


def independent_replay(cipher, reference, needle, allowed=None):
    """Use repeated addition charts and independent native coordinate replay."""
    wheel, images, schedule = needle
    out = {}
    for panel, encrypted in cipher.items():
        visits = tuple(reference_schedule(reference[panel], wheel.setting))
        assert visits == schedule[panel]
        clear = wheel.reference_decode(encrypted, visits)
        assert wheel.encode(clear, visits) == wheel.reference_encode(clear, visits) == encrypted
        raw = (124, INDICATOR, *encrypted)
        reconstructed = images[panel].paint(raw)
        assert tuple(c["value"] for c in triangles(reconstructed)) == raw
        assert all(a != b for a, b in pairwise((INDICATOR, *encrypted)))
        out[panel] = clear
    assert {INDICATOR} | {r for row in cipher.values() for r in row} == set(range(P))
    if allowed is not None:
        return out, sum(rank not in allowed for row in out.values() for rank in row)
    return out, None


def source_trials(sources, schedule, setting, native, reference):
    entries = {}
    wheel = Wheel(setting)
    for language, data in sources.items():
        for tile in range(7, 11):
            start, input_text = tile * 1018, {}
            for panel, width in zip(schedule, SIZES):
                input_text[panel] = data[start:start + width]
                start += width
            original = {p: wheel.reference_encode(text, schedule[p]) for p, text in input_text.items()}
            changed, statistics = repair(original, P, INDICATOR)
            recovered, _ = independent_replay(changed, reference, (wheel, native, schedule))
            p_cost = sum(a != b for p, row in input_text.items() for a, b in zip(row, recovered[p]))
            assert p_cost == statistics["edits"]
            oracle = sum(rank_dp(
                row, [wheel.reference[v.coefficients] for v in schedule[p]], "free"
            )[0] for p, row in input_text.items())
            # The A30-only DP upper bound cannot undercut the P83 collision cover.
            assert oracle >= statistics["no_double_min"]
            # Independent path matching obtains the exact unrestricted cost:
            # take the earliest available colliding edge, skipping its next edge.
            no_doubles = 0
            for row in original.values():
                last_used = -2
                for i, (a, b) in enumerate(pairwise((INDICATOR, *row))):
                    if a == b and i > last_used + 1:
                        no_doubles += 1
                        last_used = i
            assert no_doubles == statistics["no_double_min"]
            entries[f"{language}-{tile}"] = statistics | {
                "non_A30_repair_cells": sum(v >= 30 for r in recovered.values() for v in r),
                "A30_collision_only_oracle": oracle,
                "cipher_sha256": sha(repr(changed).encode()),
            }
    return entries


def main():
    before, clock = utc(), perf_counter()
    note = NOTE.read_text().split("### Follow-up 5", 1)[1].split("## What was run", 1)[0].strip()
    freeze = dict(utc=before, protocol_sha256=sha(note.encode()), seed=SEED,
                  scripts={s.name: sha(s.read_bytes()) for s in (
                      HERE / "wheel.py", HERE / "trial.py", HERE / "source_repairs.py", HERE / "support.py"
                  )})
    small = tiny_suite()
    sources, hashes = source_data()
    cvs, native, reference, _, chart, _, carrier_hash = eye_data()
    assert chart == tuple(range(P))
    hashes.update(carrier_hash)
    alphabets = {
        "FI22": set(sources["FI"]), "EN28": set(sources["EN"]), "A30": set(range(30)),
        "A37": set(range(30)) | {INDEX[c] for c in ".,;:'!?"}, "P83": set(range(P)),
    }
    result = {}
    for setting in MENU:
        schedule = {p: tuple(cursor_schedule(panel[2:], setting)) for p, panel in cvs.items()}
        ref = {p: tuple(reference_schedule(row, setting)) for p, row in reference.items()}
        assert schedule == ref
        coverage = support_union(setting, schedule, ref, alphabets)
        for name, support in coverage.items():
            missing = support["zero_start_canonical_missing"]
            output, tested = support_witness(setting, schedule, alphabets[name], missing, SIZES)
            support["parity_layouts"] = tested
            support["witness"] = output is not None
            if output is not None:
                _, outside = independent_replay(
                    output, reference, (Wheel(setting), native, schedule), alphabets[name]
                )
                assert outside == len(missing)
                support["outside"] = outside
                support["witness_sha256"] = sha(repr(output).encode())
        result[setting.name] = dict(coverage=coverage, tiles=source_trials(sources, schedule, setting, native, reference))
    receipt = dict(
        freeze=freeze, seconds=perf_counter() - clock, end_utc=utc(), hashes=hashes,
        tiny=small, settings=result,
    )
    print(write_json(RESULTS / "support.json", receipt))
    for name, data in result.items():
        print(name, {k: (v["zero_start_payload_missing"], v["witness"], v["parity_layouts"])
                     for k, v in data["coverage"].items()})
    print(small)


if __name__ == "__main__":
    main()
