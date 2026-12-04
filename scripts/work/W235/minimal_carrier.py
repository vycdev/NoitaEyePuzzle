"""Try the certified minimum number of W099 overrides in an all-isomorphic atlas."""

from collections import Counter
from itertools import product
from time import perf_counter

import atlas_carrier
import crib
import full_history
import one_history
import residue_power as power
from scripts import corpus
from scripts.work.W235 import replay
from scripts.work.W221 import audit as physical_audit


def reframe(glyphs, original_physical):
    replayed = {}
    for panel, body in glyphs.items():
        old = original_physical[panel]
        original_lengths = {}
        values = (old[0][2], *body)
        assert len(values) == len(old)
        for coords, _, _ in old:
            for row, col in coords:
                original_lengths[row] = max(col + 1, original_lengths.get(row, 0))
        rows = [[None] * original_lengths[r] for r in range(len(original_lengths))]
        for (coordinates, _, _), glyph in zip(old, values):
            for (r, c), digit in zip(coordinates, physical_audit.base5(glyph)):
                assert rows[r][c] is None
                rows[r][c] = digit
        assert all(cell is not None for line in rows for cell in line)
        triangles = corpus.triangles(rows)
        assert tuple(t["value"] for t in triangles) == values
        assert all(t["coordinates"] == list(map(list, old[i][0])) for i, t in enumerate(triangles))
        replayed[panel] = tuple(t["value"] for t in triangles[1:])
    return replayed


def plant_replay(typed, grouped, selected):
    complete = 0
    for _, _, order, legs in selected:
        for v, (panel, anchor) in zip(order, legs):
            raw = {r: grouped[panel][anchor + r] for r in typed[v]}
            chart = {item: raw[r] for r, item in typed[v].items()}
            inverse = {glyph: item for item, glyph in chart.items()}
            for r, item in typed[v].items():
                assert chart[item] == raw[r] and inverse[raw[r]] == item
                complete += 1
    return complete


def try_candidate(sources, words, rows, typed, selected, geometry, prefix_glyphs, original_physical):
    positions, cores, pairs, transfers, adjacent, stable, index = geometry
    equal, unequal = atlas_carrier.seed(selected, typed, positions, cores, adjacent, prefix_glyphs, False)
    closed, rounds = atlas_carrier.close(len(index), equal, pairs)
    assert closed == atlas_carrier.close_by_transfers(len(index), equal, transfers)
    conflicts = [(a, b, reason) for (a, b), reason in unequal.items() if closed[a] == closed[b]]
    if conflicts:
        a, b, reason = conflicts[0]
        return dict(status=reason, pair=(index[a], index[b]), rounds=rounds)
    full = atlas_carrier.greedy_names(closed, pairs, unequal, stable)
    if full is None:
        return dict(status="colouring_unknown", rounds=rounds)
    assert all(full[i] == glyph for i, glyph in stable.items())
    generated = {panel: tuple(full[i] for i in indices) for panel, indices in positions.items()}
    physical = reframe(generated, original_physical)
    assert generated == physical and all(crib.no_doubles(body) for body in physical.values())
    for legs in cores.values():
        a, b = [dict(enumerate(full[i] for i in nodes)) for nodes in legs]
        assert replay.equality_pairs(a) == replay.equality_pairs(b)
    complete = plant_replay(typed, physical, selected)
    observed = full_history.score(sources, words, full_history.masked(sources, typed), tuple(crib.prior.sites(rows)),
                                  physical)
    assert set(atlas_carrier.descriptor(selected)) <= set(observed["qualified"])
    assert observed["score"] == 3
    return dict(status="witness", rounds=rounds, complete_cells=complete,
                raw_reframed=sum(len(v) + 1 for v in physical.values()),
                grade=observed, bodies=physical)


def main():
    started = perf_counter()
    hashes = {}
    sources, _ = crib.prior.load_sources(hashes)
    rows = crib.framing.passages(hashes)
    words = physical_audit.source_words(replay.load("primary.json"))
    _, original, original_physical = physical_audit.load_frames()
    geometry = atlas_carrier.geometry(rows, original)
    original_glyphs = tuple(glyph for body in original.values() for glyph in body)
    lengths = {panel: len(body) for panel, body in original.items()}
    proof = replay.load("context_certificate.json")
    base = tuple((b - a) % 3 for a, b in product(range(3), repeat=2))
    required = tuple(tuple(contexts) for contexts in proof["required_overrides"].values())
    menu = [dict(zip(histories, values)) for histories in product(*required)
            for values in product(*(one_history.alternatives(h, base) for h in histories))]
    assert len(menu) == 64
    cases = []
    counts = Counter()
    for exceptions in menu:
        counts["rules_tried"] += 1
        typed = {v: one_history.independent_types(source, "AA", base, exceptions, 0)
                 for v, source in sources.items()}
        if not all(crib.no_doubles(list(seq.values())) for seq in typed.values()):
            continue
        counts["clean"] += 1
        known = full_history.masked(sources, typed)
        forecasts = power.source_power(known, 15)
        power.audit_power(known, 15, forecasts)
        legal, positions, different = forecasts
        if not (legal and different and min(map(len, positions)) >= 2):
            continue
        counts["powered"] += 1
        locally_eligible = atlas_carrier.planted_sites(sources, rows, lengths, typed)
        disjoint = atlas_carrier.all_disjoint(locally_eligible, 3, ())
        if disjoint:
            counts["three_locally_compatible"] += 1
        for selected in disjoint[:atlas_carrier.CAP]:
            outcome = try_candidate(sources, words, rows, typed, selected, geometry, original_glyphs, original_physical)
            counts[outcome["status"]] += 1
            cases.append(dict(exceptions=exceptions, placements=atlas_carrier.descriptor(selected), **outcome))
            if outcome["status"] == "witness":
                break
        if counts["witness"]:
            break
        counts["capped_rules"] += len(disjoint) > atlas_carrier.CAP
    report = dict(input_sha256=replay.load("primary.json")["input_sha256"], base=base, menu=len(menu),
                  cases=cases, counts=counts, wall_seconds=perf_counter() - started)
    crib.save("minimal_carrier.json", report)
    print(counts, "seconds", report["wall_seconds"])
    if counts["witness"]:
        print(cases[-1]["exceptions"], cases[-1]["placements"], cases[-1]["grade"]["score"])


if __name__ == "__main__":
    main()
