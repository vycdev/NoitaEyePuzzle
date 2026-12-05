"""Re-score the fixed readings under a common atlas-preserving relabeling."""

import random
from collections import Counter
from time import perf_counter

import numpy as np

from trial import build_exposures, pairwise, reference_sources
from wheel import (
    HERE, MENU, NOTE, RESULTS, SIZES, Wheel, cursor_schedule, eye_data, reference_schedule,
    sha, source_data, triangles, utc, write_json,
)

SEED = 2026120541901
N_NULL = 1999
N_CAL = 199
LABELS = ("A30", "EN-pairs", "FI-pairs", "atlas-copy", "track-A30-gain")


def flatten(panels):
    return [value for row in panels.values() for value in row]


def permutations(fixed):
    rng = random.Random(SEED)
    parts = [rank for rank in range(83) if rank != fixed]
    rows = [list(range(83))]
    for _ in range(N_NULL):
        labels = rng.sample(parts, len(parts))
        labels.insert(fixed, fixed)
        rows.append(labels)
    assert all(len(set(row)) == 83 and row[fixed] == fixed for row in rows)
    return np.array(rows, dtype=np.uint8)


def holm(p):
    adjusted = [0.0] * len(p)
    high = 0.0
    for i, index in enumerate(sorted(range(len(p)), key=p.__getitem__)):
        high = max(high, (len(p) - i) * p[index])
        adjusted[index] = min(1.0, high)
    return adjusted


class Opportunity:
    def __init__(self, bodies, locations, schedules, source_refs):
        starts, at = {}, 0
        for panel, body in bodies.items():
            starts[panel], at = at, at + len(body) - 1
        self.native = np.array([
            (starts[panel] + i, starts[panel] + i + 1)
            for panel, body in bodies.items() for i in range(len(body) - 2)
        ]).T
        self.atlas = np.array([
            (starts[p] + i, starts[q] + j) for (p, i), (q, j) in locations
        ]).T
        self.native_sets = []
        for _, digrams in source_refs.values():
            legal = np.zeros((83, 83), dtype=bool)
            for a, b in digrams:
                legal[a, b] = True
            self.native_sets.append(legal)
        self.inverse, self.chart_ids = [], []
        for name, schedule in schedules.items():
            phases = flatten(schedule)
            wheel = Wheel(next(s for s in MENU if s.name == name))
            self.inverse.append([wheel.inverse[v.coefficients] for v in phases])
            self.chart_ids.append([v.scale * 83 + v.translation for v in phases])
        self.inverse = np.array(self.inverse, dtype=np.uint8)
        self.chart_ids = np.array(self.chart_ids, dtype=np.int16)

    def eligibility(self, wire):
        i, j = self.atlas
        return (wire[i] != wire[j]) & (self.chart_ids[:, i] != self.chart_ids[:, j])

    def counts(self, wire, permutations):
        i, j = self.native
        k, q = self.atlas
        eligible = self.eligibility(wire)
        tables = []
        for start in range(0, len(permutations), 96):
            runs = permutations[start:start + 96, wire]
            plain = np.take_along_axis(
                self.inverse[None, :, :, :], runs[:, None, :, None], axis=-1
            )[..., 0]
            a30 = np.count_nonzero(plain < 30, axis=-1)
            word_left, word_right = plain[:, :, i], plain[:, :, j]
            en, fi = (np.count_nonzero(legal[word_left, word_right], axis=-1)
                      for legal in self.native_sets)
            atlas = np.count_nonzero((plain[:, :, k] == plain[:, :, q]) & eligible, axis=-1)
            tables.append(np.stack((a30, en, fi, atlas), axis=-1))
        return np.concatenate(tables)

    def maxima(self, counts):
        advantage = (counts[:, :4, 0] - counts[:, 4:, 0]).max(axis=1)
        return np.column_stack((counts.max(axis=1), advantage))


def scalar(wire, schedules, references, atlas_locations, source_refs):
    result = []
    for setting in MENU:
        name = setting.name
        route = schedules[name]
        output = {}
        for panel, ciphers in wire.items():
            independent = tuple(reference_schedule(references[panel], setting))
            assert independent == route[panel]
            output[panel] = [
                next(rank for rank in range(83) if (visit.scale * rank + visit.translation) % 83 == c)
                for visit, c in zip(independent, ciphers)
            ]
        eligible, overlap = 0, 0
        for (p, i), (q, j) in atlas_locations:
            available = (
                route[p][i].coefficients != route[q][j].coefficients and wire[p][i] != wire[q][j]
            )
            eligible += available
            overlap += available and output[p][i] == output[q][j]
        counts = [sum(rank < 30 for rank in flatten(output))]
        counts += [sum(pair in digrams for text in output.values() for pair in pairwise(text))
                   for _, digrams in source_refs.values()]
        result.append((counts + [overlap], eligible))
    return list(zip(*result))


def verify_invariants(wires, shuffled, rows):
    for alternative in shuffled[:32]:
        relabel = tuple(int(k) for k in alternative)
        test = {panel: tuple(relabel[v] for v in wire) for panel, wire in wires.items()}
        for panel, body in wires.items():
            assert Counter(test[panel]) == Counter({relabel[k]: v for k, v in Counter(body).items()})
            assert Counter(pairwise(test[panel])) == Counter(
                {(relabel[a], relabel[b]): n for (a, b), n in Counter(pairwise(body)).items()}
            )
        assert [wires[p][i] == wires[q][j] for (p, i), (q, j) in rows] == [
            test[p][i] == test[q][j] for (p, i), (q, j) in rows
        ]
        for body1, body2 in zip(wires.values(), test.values()):
            assert all((body1[i] == body1[j]) == (body2[i] == body2[j])
                       for i in range(len(body1)) for j in range(i))


def copy_components(text, pairs):
    vertices = {site for edge in pairs for site in edge}
    adjacent = {site: set() for site in vertices}
    for left, right in pairs:
        adjacent[left].add(right)
        adjacent[right].add(left)
    changed = {p: list(body) for p, body in text.items()}
    for root in ((p, i) for p, body in text.items() for i in range(len(body))):
        if root not in vertices:
            continue
        colour = text[root[0]][root[1]]
        todo = [root]
        vertices.remove(root)
        while todo:
            p, i = todo.pop()
            changed[p][i] = colour
            unvisited = adjacent[p, i] & vertices
            vertices.difference_update(unvisited)
            todo.extend(unvisited)
    assert all(changed[p][i] == changed[q][j] for (p, i), (q, j) in pairs)
    return changed


def source_positives(sources, physical, charts, schedules, reference, opportunity, shuffled, loci):
    receipts, passed_copy = {}, set()
    for language_index, (language, source) in enumerate(sources.items(), 1):
        text = {}
        index = 1018
        for panel, size in zip(physical, SIZES):
            text[panel] = source[index:index + size]
            index += size
        copied = copy_components(text, loci)
        for setting_index, setting in enumerate(MENU):
            wheel = Wheel(setting)
            name = setting.name
            for style, specimen in (("ordered", text), ("copied", copied)):
                packet = {}
                for panel, plain in specimen.items():
                    schedule = schedules[name][panel]
                    ref = tuple(reference_schedule(reference[panel], setting))
                    cipher = wheel.reference_encode(plain, ref)
                    assert tuple(plain) == wheel.decode(cipher, schedule)
                    assert cipher == wheel.encode(plain, schedule)
                    marker = int(physical[panel].digits[0], 5)
                    raw = (marker, 66, *(charts[c] for c in cipher))
                    painted = physical[panel].paint(raw)
                    assert tuple(t["value"] for t in triangles(painted)) == raw
                    packet[panel] = cipher
                wire = np.array(flatten(packet), dtype=np.uint8)
                counts = opportunity.counts(wire, shuffled[:N_CAL + 1])
                observed = counts[0, setting_index]
                null_max = opportunity.maxima(counts[1:])
                tail = (1 + (null_max >= observed.tolist() + [0]).sum(axis=0)) / (N_CAL + 1)
                eligible = int(opportunity.eligibility(wire)[setting_index].sum())
                if style == "ordered":
                    assert (observed[0], observed[language_index]) == (1018, 1009)
                    assert max(tail[0], tail[language_index]) <= .05
                else:
                    assert observed[3] == eligible
                    if eligible and tail[3] <= .05:
                        passed_copy.add(setting.reset)
                receipts[f"{language}-{name}-{style}"] = dict(
                    correct_counts=observed.tolist(), positive_tails=tail[:4].tolist(),
                    possible_copies=eligible, null_max_ranges=np.stack(
                        (null_max.min(axis=0), null_max.max(axis=0))
                    ).tolist(),
                )
    return receipts, sorted(passed_copy)


def main():
    before, clock = utc(), perf_counter()
    note = NOTE.read_text().split("### Follow-up 1", 1)[1].split("## What was run", 1)[0].strip()
    freeze = dict(utc=before, protocol_sha256=sha(note.encode()), seed=SEED, n=N_NULL,
                  scripts={s.name: sha(s.read_bytes()) for s in (HERE / "wheel.py", HERE / "trial.py", HERE / "relabel.py")})
    cells, physical, reference, bodies, chart, atlas, hashes = eye_data()
    sources, source_hashes = source_data()
    source_refs = reference_sources(sources)
    sets, _ = build_exposures(bodies, reference, atlas)
    loci = sets["atlas-unique"]
    schedules = {s.name: {p: tuple(cursor_schedule(panel[2:], s)) for p, panel in cells.items()}
                 for s in MENU}
    lookup = {glyph: rank for rank, glyph in enumerate(chart)}
    wire = {p: tuple(lookup[g] for g in body[1:]) for p, body in bodies.items()}
    shuffled = permutations(lookup[66])
    verify_invariants(wire, shuffled[1:], loci)
    opp = Opportunity(bodies, loci, schedules, source_refs)
    plants, calibrated_copy = source_positives(
        sources, physical, chart, schedules, reference, opp, shuffled, loci
    )
    flat = np.array(flatten(wire), dtype=np.uint8)
    counts = opp.counts(flat, shuffled)
    eligible = opp.eligibility(flat).sum(axis=-1)
    for i, permutation in enumerate(shuffled[:9]):
        packet = {p: tuple(int(permutation[c]) for c in r) for p, r in wire.items()}
        check, eligibility = scalar(packet, schedules, reference, loci, source_refs)
        assert np.array_equal(counts[i], check) and np.array_equal(eligible, eligibility)
    maxima = opp.maxima(counts)
    tail = (1 + (maxima[1:] >= maxima[0]).sum(axis=0)) / (N_NULL + 1)
    adjusted = holm(tail.tolist())
    tests = {
        label: dict(eye=int(observed), null_min=int(maxima[1:, i].min()),
                    null_max=int(maxima[1:, i].max()), tail=float(tail[i]), holm=adjusted[i])
        for i, (label, observed) in enumerate(zip(LABELS, maxima[0]))
    }
    receipt = dict(
        freeze=freeze, seconds=perf_counter() - clock, end_utc=utc(), hashes=hashes | source_hashes,
        menu={s.name: dict(zip(LABELS[:4], counts[0, i].tolist())) | {
            "atlas-opportunities": int(eligible[i])
        } for i, s in enumerate(MENU)},
        tests=tests, source_positives=plants, calibrated_copy=calibrated_copy,
        invariance_checked=32, scalar_checked=9,
    )
    print(write_json(RESULTS / "relabel.json", receipt))
    print(tests)
    print("Copy calibration", calibrated_copy)


if __name__ == "__main__":
    main()
