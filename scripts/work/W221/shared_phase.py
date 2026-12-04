"""Paired crib compatibility with an arbitrary shared anchor-relative phase."""

import json
from collections import Counter
from itertools import combinations
from random import Random
from time import perf_counter

import audit
import clock
import geometry
import screen

MOD = 83


def obstruction(clause, left, right):
    base = {}
    for j, (letter, a, b) in enumerate(zip(clause, left, right)):
        value = (b - a) % MOD
        first, expected = base.setdefault(letter, (j, value))
        if value != expected:
            return first, j, expected, value
    return None


def full_graph(texts, anchors, observed):
    if not all(clock.in_bounds(text, t, body) for text, t, body in zip(texts, anchors, observed)):
        return "out_of_bounds"
    keysets = [[(tag, letter) for letter in sorted(set(text.full))] for tag, text in enumerate(texts)]
    a, b = texts
    x, y = anchors
    left, right = observed
    edges = [((0, a.full[j - a.start]), (1, b.full[j - b.start]), (right[y + j] - left[x + j]) % MOD)
             for j in range(max(a.start, b.start), min(a.stop, b.stop))]
    inequality = [(p, 0, q, 0, "letter_collision") for keys in keysets for p, q in combinations(keys, 2)]
    status, chart, _ = geometry.solve(keysets[0] + keysets[1], edges, inequality, MOD, geometry.BRANCH_CAP)
    if status != "feasible":
        return status
    phase = {}
    for tag, (text, t, body) in enumerate(zip(texts, anchors, observed)):
        for j, letter in enumerate(text.full, text.start):
            glyph = body[t + j]
            phase.setdefault(j, (glyph - chart[tag, letter]) % MOD)
            assert (phase[j] + chart[tag, letter]) % MOD == glyph
    return status


def screen_menu(source, sites, bodies, physical=None):
    totals = Counter()
    examples = []
    clause = source["A"].clause
    for site in sites:
        panels, anchors = zip(*site.legs)
        observed = [bodies[p] for p in panels]
        left, right = [row[t:t + len(clause)] for t, row in zip(anchors, observed)]
        failed = obstruction(clause, left, right)
        direct = all((left[j] - left[i] - right[j] + right[i]) % MOD == 0
                     for i, j in combinations(range(len(clause)), 2) if clause[i] == clause[j])
        assert direct == (failed is None)
        totals["registrations"] += 1
        if failed is not None:
            totals["clause_obstruction"] += 1
            if physical is not None:
                i, j, expected, got = failed
                names = [[physical[p][t + rel + audit.TRIM] for rel in (i, j)] for p, t in zip(panels, anchors)]
                assert all(audit.base5(val) == digits for leg in names for _, digits, val in leg)
                differences = [(names[1][k][2] - names[0][k][2]) % MOD for k in (0, 1)]
                assert differences == [expected, got] and differences[0] != differences[1]
                totals["replayed_physical_cells"] += 4
                if len(examples) < 3:
                    examples.append(dict(site=[site.identifier, site.offset], positions=[i, j], raw_physical=names))
            continue
        totals["clause_survived"] += 1
        for order in screen.ORDERS:
            status = full_graph([source[v] for v in order], anchors, observed)
            totals[f"{order}_{status}"] += 1
    return totals, examples


def supplied(source):
    rng = Random(221008312)
    counts = Counter()
    for order in screen.ORDERS:
        for i in range(6):
            texts = [source[v] for v in order]
            phase = {j: rng.randrange(MOD) for j in range(min(t.start for t in texts), max(t.stop for t in texts))}
            body, anchors = [], []
            for text in texts:
                alphabet = sorted(set(text.full))
                chart = dict(zip(alphabet, rng.sample(range(MOD), len(alphabet))))
                raw = [(chart[letter] + phase[j]) % MOD for j, letter in enumerate(text.full, text.start)]
                inverse = dict(zip(chart.values(), chart))
                assert "".join(inverse[(g - phase[j]) % MOD] for j, g in enumerate(raw, text.start)) == text.full
                anchors.append(-text.start)
                body.append(raw)
            assert full_graph(texts, anchors, body) == "feasible"
            counts[f"known_{order}"] += 1
            body[1][anchors[1] + 13] = (body[1][anchors[1] + 13] + 1) % MOD
            assert full_graph(texts, anchors, body) == "inconsistent_cycle"
            heads = [raw[t:t + 15] for t, raw in zip(anchors, body)]
            assert obstruction(texts[0].clause, *heads) is not None
            counts[f"corrupt_{order}"] += 1
    return counts


def main():
    started = perf_counter()
    rows, bodies, physical = audit.load_frames()
    source, _ = screen.load_sources({})
    synthetic = supplied(source)
    original, expanded = (tuple(clock.atlas_sites(rows, wide)) for wide in (False, True))
    result = {"synthetic": synthetic, "original_atlas": screen_menu(source, original, bodies, physical),
              "expanded_atlas": screen_menu(source, expanded, bodies, physical)}
    controls = Counter()
    for renamed in clock.permutations(bodies):
        checked, _ = screen_menu(source, expanded, renamed)
        controls[checked["clause_survived"]] += 1
    result["null_surviving_registration_histogram"] = controls
    result["seconds"] = perf_counter() - started
    (audit.OUT / "shared_phase.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({area: value[0] for area, value in result.items() if area.endswith("atlas")}, indent=2))


if __name__ == "__main__":
    main()
