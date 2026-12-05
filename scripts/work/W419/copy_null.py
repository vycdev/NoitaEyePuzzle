"""Preserve atlas kernels while testing cross-panel copy contradiction counts."""

import json
from collections import Counter, defaultdict
from itertools import combinations, product
from time import perf_counter

import numpy as np

from copy_certificate import edge_coefficients
from copy_robustness import candidates, edge_labels, make_packing
from relabel import holm
from trial import build_exposures, pairwise
from wheel import HERE, MENU, NOTE, RESULTS, cursor_schedule, eye_data, sha, utc, write_json

SEED = 2026120541907
N_NULLS = 1999
CAP = 500000
BATCH = 128
P = 83


class LocalCopy:
    """Small-subgraph algebra without assigning any glyphs to ranks."""

    def __init__(self, coefficients):
        self.coefficient_by_edge = np.array(coefficients).transpose(1, 0, 2)

    def pack(self, labels):
        edges = defaultdict(list)
        neighbors = defaultdict(set)
        reversed_edge = []
        same_label = []
        for i, (x, y) in enumerate(labels):
            a, b = min(x, y), max(x, y)
            edges[a, b].append(i)
            reversed_edge.append(x > y)
            same_label.append(x == y)
            if a != b:
                neighbors[a].add(b)
                neighbors[b].add(a)
        a = np.where(reversed_edge, self.coefficient_by_edge[2], self.coefficient_by_edge[0])
        b = np.where(reversed_edge, self.coefficient_by_edge[3], self.coefficient_by_edge[1])
        same_label = np.array(same_label)
        single = (a == 1) & ((b != 0) == same_label)
        pair_index, triple_ids, triangle_ids = [], [], []
        for (x, y), ids in edges.items():
            pair_index.extend(combinations(ids, 2))
            if x != y:
                triple_ids.extend(combinations(ids, 3))
        for x, entries in neighbors.items():
            for y in entries:
                if x < y:
                    for z in entries & neighbors[y]:
                        if y < z:
                            triangle_ids.extend(product(edges[x, y], edges[y, z], edges[x, z]))
        ordered = [list((int(i),) for i in np.flatnonzero(row)) for row in single]
        if pair_index:
            i, j = np.array(sorted(pair_index)).T
            aa, bb, cc, dd = a[:, i], b[:, i], a[:, j], b[:, j]
            delta = ((aa - 1) * dd - (cc - 1) * bb) % P
            impossible = np.where(same_label[i], delta != 0,
                                  ((aa == cc) & (bb != dd)) | ((aa != cc) & (delta == 0)))
            for setting, mask in enumerate(impossible):
                ordered[setting].extend((int(u), int(v)) for u, v in zip(i[mask], j[mask]))

        if triple_ids or triangle_ids:
            combined = [{} for _ in MENU]
            if triple_ids:
                i, j, k = np.array(triple_ids).T
                f, g = (a[:, i] - a[:, j]), (b[:, j] - b[:, i])
                h, l = (a[:, i] - a[:, k]), (b[:, k] - b[:, i])
                bad = (f * l - h * g) % P != 0
                for setting, mask in enumerate(bad):
                    combined[setting].update({(int(u), int(v), int(w)): True
                                             for u, v, w in zip(i[mask], j[mask], k[mask])})
            if triangle_ids:
                i, j, k = np.array(triangle_ids).T
                m, n, s, t, u, v = a[:, i], b[:, i], a[:, j], b[:, j], a[:, k], b[:, k]
                alpha = (s * m - u) % P
                beta = (v - s * n - t) % P
                same = (((m - 1) * beta + n * alpha) % P == 0) | (
                    ((u - 1) * beta + v * alpha) % P == 0
                ) | (((u - m) * beta + (v - n) * alpha) % P == 0)
                bad = ((alpha == 0) & (beta != 0)) | ((alpha != 0) & same)
                for setting, mask in enumerate(bad):
                    combined[setting].update({tuple(sorted(map(int, x))): True
                                             for x in zip(i[mask], j[mask], k[mask])})
            for setting, matches in enumerate(combined):
                ordered[setting].extend(sorted(matches))

        counts, result = [], []
        for certificates in ordered:
            picked, used = [], set()
            count = 0
            for certificate in certificates:
                if any(edge in used for edge in certificate):
                    continue
                count += len(certificate) > 1
                picked.append(certificate)
                used.update(certificate)
            counts.append(count)
            result.append(picked)
        return counts, result


def exchangeability_groups(canonical, loci):
    fixed = {panel: set(body[:24]) for panel, body in canonical.items()}
    for (p, i), (q, j) in loci:
        x, y = canonical[p][i + 1], canonical[q][j + 1]
        if x == y:
            fixed[p].add(x)
            fixed[q].add(y)
    groups = []
    for panel, wire in canonical.items():
        by_count = defaultdict(list)
        for glyph, count in sorted(Counter(wire).items()):
            if glyph not in fixed[panel]:
                by_count[count].append(glyph)
        groups.append([np.array(row, dtype=np.uint8) for row in by_count.values() if len(row) > 1])
    return groups, fixed


def calculations(counts):
    return [max(counts), min(counts[:4]), max(b - a for a, b in zip(counts[:4], counts[4:]))]


def verify_permutations(perm, canonical, truth, loci):
    changed = {}
    for i, (panel, wire) in enumerate(canonical.items()):
        other = tuple(int(perm[i, c]) for c in wire)
        assert Counter(other) == Counter(wire) and other[:24] == wire[:24]
        assert all(a != b for a, b in pairwise(other))
        assert all((wire[j] == wire[k]) == (other[j] == other[k])
                   for j in range(len(wire)) for k in range(j))
        changed[panel] = other
    observed = [a == b for a, b in edge_labels(changed, loci)]
    assert truth.tolist() == observed


def main():
    before, clock = utc(), perf_counter()
    note = NOTE.read_text().split("### Follow-up 7", 1)[1].split("## What was run", 1)[0].strip()
    freeze = dict(utc=before, protocol_sha256=sha(note.encode()), seed=SEED, n=N_NULLS, cap=CAP,
                  scripts={s.name: sha(s.read_bytes()) for s in (
                      HERE / "wheel.py", HERE / "trial.py", HERE / "copy_certificate.py",
                      HERE / "copy_robustness.py", HERE / "copy_null.py",
                  )})
    cvs, _, references, canonical, _, atlas, hashes = eye_data()
    exposed, _ = build_exposures(canonical, references, atlas)
    loci = exposed["atlas-unique"]
    schedules = {s.name: {p: tuple(cursor_schedule(panel[2:], s)) for p, panel in cvs.items()}
                 for s in MENU}
    routes = {
        s.name: edge_coefficients(s, loci, schedules[s.name], np.zeros((1, 2), dtype=np.int16), False)
        for s in MENU
    }
    fixed_coefficients = [[row[:, 0] for row in coeff] for coeff in routes.values()]
    check = LocalCopy(fixed_coefficients)
    atlas_glyphs = edge_labels(canonical, loci)
    counts, packages = check.pack(atlas_glyphs)
    target = calculations(counts)
    top = candidates(atlas_glyphs)
    for i, coeff in enumerate(routes.values()):
        assert packages[i] == make_packing(top, coeff, audit=True)[0]

    name_to_axis = {name: i for i, name in enumerate(canonical)}
    left_panel, right_panel = np.array([(name_to_axis[p], name_to_axis[q])
                                        for (p, _), (q, _) in loci]).T
    left_glyph, right_glyph = np.array(atlas_glyphs).T
    mask = left_glyph == right_glyph
    rng = np.random.default_rng(SEED)
    groups, fixed = exchangeability_groups(canonical, loci)
    null, draws, audits = [], 0, 0
    check_first = []
    while len(null) < N_NULLS and draws < CAP:
        batch = min(BATCH, CAP - draws)
        perms = np.tile(np.arange(P, dtype=np.uint8), (batch, len(canonical), 1))
        for panel, classes in enumerate(groups):
            for labels in classes:
                source = np.tile(labels, (batch, 1))
                perms[:, panel, labels] = rng.permuted(source, axis=1)
        left = perms[:, left_panel, left_glyph]
        right = perms[:, right_panel, right_glyph]
        keep = np.flatnonzero(np.all((left == right) == mask, axis=1))
        for i in keep:
            assert np.array_equal(left[i] == right[i], mask)
            if len(null) < 32:
                verify_permutations(perms[i], canonical, mask, loci)
                audits += 1
            changed = list(zip(left[i].tolist(), right[i].tolist()))
            stats, packing = check.pack(changed)
            if len(null) < 8:
                tree = candidates(changed)
                for index, coeff in enumerate(routes.values()):
                    assert packing[index] == make_packing(tree, coeff, audit=True)[0]
                check_first.append(int(draws + i + 1))
            null.append(calculations(stats))
            if len(null) == N_NULLS:
                draws += int(i) + 1
                break
        else:
            draws += batch
    score = np.array(null)
    arms = ("max_multiedge", "min_track_multiedge", "max_together_minus_track")
    results = None
    if len(null) == N_NULLS:
        tail = [
            (1 + int(np.count_nonzero(score[:, i] >= value if i != 1 else score[:, i] <= value))) /
            (len(score) + 1)
            for i, value in enumerate(target)
        ]
        adjusted = holm(tail)
        results = {
            label: dict(observed=target[i], low=int(score[:, i].min()), high=int(score[:, i].max()),
                        p=tail[i], holm=adjusted[i])
            for i, label in enumerate(arms)
        }
    receipt = dict(
        freeze=freeze, seconds=perf_counter() - clock, end_utc=utc(), hashes=hashes,
        completed=len(null), draws=draws, invariant_audits=audits,
        exact_packing_audit_draws=check_first, fixed_glyphs={k: sorted(v) for k, v in fixed.items()},
        groups=[list(map(len, classes)) for classes in groups],
        observations=dict(zip([s.name for s in MENU], counts)), statistics=results, null=null,
    )
    print(write_json(RESULTS / "copy_null.json", receipt))
    print(draws, len(null), results)


if __name__ == "__main__":
    main()
