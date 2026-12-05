"""Audit the fixed affine-copy certificates after omitting up to two atlas cores."""

import json
from itertools import combinations
from time import perf_counter

import numpy as np

from copy_certificate import GLOBAL_STARTS, Components, edge_coefficients, independent_elimination
from copy_robustness import candidates, edge_labels, exact_copy_positive, make_packing
from trial import build_exposures
from wheel import (
    HERE, MENU, NOTE, RESULTS, cursor_schedule, eye_data, sha, source_data, utc, write_json,
)


def membership(atlas, loci):
    locations = {edge: i for i, edge in enumerate(loci)}
    masks = [0] * len(locations)
    for row_index, pairs in enumerate(atlas.values()):
        for edge in pairs:
            masks[locations[tuple(sorted(edge))]] |= 1 << row_index
    assert min(masks) > 0
    return np.array(masks, dtype=np.int32)


def omission_scopes(rows):
    return [scope for size in range(3) for scope in combinations(rows, size)]


def survive(witnesses, dropped):
    """Count witnesses via edge membership bits for every allowed deletion."""
    remaining = np.zeros(len(dropped), dtype=np.int16)
    for witness in witnesses:
        remaining += np.all(~dropped[:, witness], axis=1)
    return remaining


def independent(witness_locations, retained_sets):
    return [sum(certificate <= retained for certificate in witness_locations) for retained in retained_sets]


def synthetic_overlap():
    loci = tuple(((a, 0), (b, 0)) for a, b in zip("EFG", "HIJ"))
    atlas = {
        "one": [loci[0], loci[1], loci[2]],
        "two": [loci[1], loci[2]],
        "three": [loci[2]],
    }
    masks = membership(atlas, loci)
    assert masks.tolist() == [1, 3, 7]
    for scope in omission_scopes(atlas):
        dropped = sum(1 << list(atlas).index(row) for row in scope)
        verified = {edge for row, loc in atlas.items() if row not in scope for edge in loc}
        assert (masks & ~dropped != 0).tolist() == [edge in verified for edge in loci]
    assert (masks & ~7 != 0).tolist() == [False, False, False]


def summarize(packets, scopes):
    records = {}
    for size in range(3):
        which = [j for j, scope in enumerate(scopes) if len(scope) == size]
        inspected = packets[:, which]
        least = int(np.min(inspected))
        start, cut = np.argwhere(inspected == least)[0]
        records[str(size)] = dict(
            min_bound=least, max_bound=int(np.max(inspected)),
            zero_start_min=int(min(inspected[0])),
            weakest_start=GLOBAL_STARTS[start].tolist(),
            one_weakest_omission=list(scopes[which[cut]]),
            tested=int(inspected.size), weakest_start_index=int(start),
            weakest_scope_index=which[cut],
        )
    return records


def main():
    before, clock = utc(), perf_counter()
    note = NOTE.read_text().split("### Follow-up 8", 1)[1].split("## What was run", 1)[0].strip()
    freeze = dict(utc=before, protocol_sha256=sha(note.encode()),
                  scripts={s.name: sha(s.read_bytes()) for s in (
                      HERE / "wheel.py", HERE / "trial.py", HERE / "copy_certificate.py",
                      HERE / "copy_robustness.py", HERE / "copy_omissions.py",
                  )})
    synthetic_overlap()
    sources, hashes = source_data()
    cvs, _, references, canonical, _, atlas_rows, other_hashes = eye_data()
    hashes.update(other_hashes)
    exposure_sets, atlas = build_exposures(canonical, references, atlas_rows)
    loci = exposure_sets["atlas-unique"]
    schedules = {s.name: {p: tuple(cursor_schedule(panel[2:], s)) for p, panel in cvs.items()}
                 for s in MENU}
    positive = exact_copy_positive(sources, schedules, loci)
    labels = edge_labels(canonical, loci)
    graph = candidates(labels)
    masks = membership(atlas, loci)
    scopes = omission_scopes(atlas)
    row_bits = {name: 1 << i for i, name in enumerate(atlas)}
    removed = np.array([sum(row_bits[name] for name in scope) for scope in scopes], dtype=np.int32)
    dropped = (masks[None, :] & ~removed[:, None]) == 0
    retained = [
        {tuple(sorted(edge)) for name, row in atlas.items() if name not in scope for edge in row}
        for scope in scopes
    ]
    assert len(scopes) == 172
    assert np.array_equal(~dropped, np.array([[edge in row for edge in loci] for row in retained]))
    prior = json.loads((RESULTS / "copy_robustness.json").read_text())
    result = {}
    audited_witnesses = 0
    for setting in MENU:
        name = setting.name
        coeff = edge_coefficients(setting, loci, schedules[name], GLOBAL_STARTS, False)
        packs = make_packing(graph, coeff, audit=False)
        assert [len(row) for row in packs] == prior["timings"][name]["counts"]
        bounds = np.array([survive(witnesses, dropped) for witnesses in packs])
        for i, witnesses in enumerate(packs):
            pieces = [frozenset(loci[t] for t in selected) for selected in witnesses]
            assert bounds[i].tolist() == independent(pieces, retained)
        result[name] = summarize(bounds, scopes)
        entry = result[name]["2"]
        i, j = entry["weakest_start_index"], entry["weakest_scope_index"]
        counted = 0
        for selected in packs[i]:
            if any(dropped[j, edge] for edge in selected):
                continue
            tree = Components([labels[t] for t in selected])
            assert independent_elimination(tree, coeff[0][list(selected), i],
                                           coeff[1][list(selected), i], 83) > 0
            counted += 1
        assert counted == entry["min_bound"]
        audited_witnesses += counted
    receipt = dict(
        freeze=freeze, seconds=perf_counter() - clock, end_utc=utc(), hashes=hashes,
        positive=positive, weakest_scope_witnesses=audited_witnesses, scopes=len(scopes),
        timing_count=len(GLOBAL_STARTS) * len(MENU), timings=result,
    )
    print(write_json(RESULTS / "copy_omissions.json", receipt))
    print({name: [(r["min_bound"], r["zero_start_min"], r["one_weakest_omission"])
                  for r in data.values()] for name, data in result.items()})
    print(audited_witnesses, positive)


if __name__ == "__main__":
    main()
