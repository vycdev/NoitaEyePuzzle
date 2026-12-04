"""Verify the source and registration certificate for the three necessary overrides."""

from collections import Counter
from time import perf_counter

import atlas_carrier
import crib
import full_history
import one_history
import residue_power as power
from scripts.work.W235 import replay
from scripts.work.W221 import audit as physical_audit


def describe(source, relative):
    i = relative - source.start
    before = source.full[i - 2:i]
    older, newer = [replay.ALPHABET.index(letter) % 3 for letter in before]
    return dict(relative=relative, letter=source.full[i], context=before, residues=[older, newer],
                w099=(newer - older) % 3)


def cover_certificate(sources, rows, lengths):
    certificate = {}
    for label, version, coords in (("I", "A", (-1, 17)), ("V", "A", (-2, 18)), ("U", "B", (1, 2))):
        readings = {v: [describe(source, r) for r in coords] for v, source in sources.items()}
        here, there = readings[version]
        assert here["letter"] == there["letter"] == label and here["w099"] == there["w099"]
        if label == "I":
            assert here["residues"] == there["residues"]
        if label != "U":
            assert readings["B"][0]["letter"] != readings["B"][1]["letter"]
        certificate[label] = readings
    names = {label: sorted(item["context"] for item in certificate[label][version])
             for label, version in (("I", "A"), ("V", "A"), ("U", "B"))}
    assert names == {"I": ["PÄ", "ÄV"], "V": ["KÄ", "ÄI"], "U": ["KU", "ÄK"]}
    assert len({name for group in names.values() for name in group}) == 6
    counts = Counter()
    unchecked = []
    exceptional = []
    survivor_edges = set()
    for row in rows:
        for offset in crib.prior.OFFSETS:
            relative = range(-offset, row.width - offset)
            for order in ("AB", "BA"):
                allowed = all(0 <= start + offset + sources[v].start <= start + offset + sources[v].stop <= lengths[panel]
                              for (panel, start), v in zip(row.legs, order))
                if not allowed:
                    unchecked.append((row.identifier, offset, order))
                    continue
                counts["bounded_mixed"] += 1
                has_i = all(item["relative"] in relative for item in certificate["I"]["A"])
                has_v = all(item["relative"] in relative for item in certificate["V"]["A"])
                if not has_i:
                    exceptional.append((row.identifier, offset, order))
                    survivor_edges.add(tuple(sorted(row.body_pair)))
                if "E2" not in row.body_pair:
                    assert has_i and has_v
                    counts["later_mixed"] += 1
    assert replay.max_disjoint(tuple(sorted(survivor_edges))) == 1
    return dict(characters=certificate, required_overrides=names, counts=counts,
                out_of_bounds=unchecked, residue_certificate_exceptions=exceptional)


def audit_witness(sources, words, rows, original, witness, required):
    rows_by_id = {row.identifier: row for row in rows}
    selected = []
    typed = {}
    charts = 0
    needed = set(required["I"])
    assert set(witness["exceptions"]) & needed
    assert set(witness["exceptions"]) & set(required["V"]) and set(witness["exceptions"]) & set(required["U"])
    for identifier, offset, order, legs in witness["matching"]:
        parsed_legs = tuple((panel, anchor) for panel, anchor in legs)
        row = rows_by_id[identifier]
        assert parsed_legs == tuple((panel, start + offset) for panel, start in row.legs)
        selected.append((row, offset, order, parsed_legs))
    for (_, offset, _, _), geometry in zip(selected, witness["geometry"]):
        core = geometry["core"]
        for v, incoming, data in zip("AB", geometry["incoming"], geometry["full"]):
            seq = one_history.independent_types(sources[v], incoming, witness["base"], witness["exceptions"], 0)
            assert typed.setdefault(v, seq) == seq
            encoding = {int(r): glyph for r, glyph in data.items()}
            assert tuple(encoding) == tuple(seq)
            chart = {token: encoding[r] for r, token in seq.items()}
            inverse = {glyph: token for token, glyph in chart.items()}
            assert all(inverse[encoding[r]] == token and chart[token] == encoding[r] for r, token in seq.items())
            assert crib.no_doubles(list(encoding.values()))
            assert all(encoding[r] == glyph for r, glyph in enumerate(core, -offset) if r in encoding)
            charts += 1
    assert len(selected) == 3 and charts == 6 and len(needed) == 2
    known = full_history.masked(sources, typed)
    forecast_power = power.source_power(known, 15)
    power.audit_power(known, 15, forecast_power)
    compatible, forecasts, differing = forecast_power
    assert compatible and list(differing) == witness["differing"]
    for geometry in witness["geometry"]:
        for i, data in enumerate(geometry["full"]):
            encoding = {int(r): digit for r, digit in data.items()}
            assert all(encoding[r] == encoding[training] for r, training in forecasts[i].items())
            assert all(encoding[forecasts[0][r]] != encoding[forecasts[1][r]] for r in differing)
    geom = atlas_carrier.geometry(rows, original)
    positions, cores, pairs, transfers, adjacent, stable, index = geom
    real_glyphs = tuple(glyph for body in original.values() for glyph in body)
    equal, unequal = atlas_carrier.seed(selected, typed, positions, cores, adjacent, real_glyphs, False)
    classes, rounds = atlas_carrier.close(len(index), equal, pairs)
    assert classes == atlas_carrier.close_by_transfers(len(index), equal, transfers)
    conflict = next(((index[a], index[b], kind) for (a, b), kind in unequal.items()
                     if classes[a] == classes[b]), None)
    if conflict:
        return dict(charts=charts, selected=atlas_carrier.descriptor(selected), conflict=conflict, rounds=rounds)
    named = atlas_carrier.greedy_names(classes, pairs, unequal, stable)
    assert named is not None
    generated = {panel: tuple(named[node] for node in group) for panel, group in positions.items()}
    assert all(crib.no_doubles(seq) and seq[:24] == original[panel][:24] for panel, seq in generated.items())
    for a, b in cores.values():
        assert replay.equality_pairs(dict(enumerate(named[node] for node in a))) == replay.equality_pairs(
            dict(enumerate(named[node] for node in b))
        )
    graded = full_history.score(sources, words, full_history.masked(sources, typed), tuple(crib.prior.sites(rows)),
                                generated)
    assert graded["score"] == 3
    assert set(atlas_carrier.descriptor(selected)) <= set(graded["qualified"])
    return dict(charts=charts, selected=atlas_carrier.descriptor(selected), conflict=None, rounds=rounds,
                generated=generated, grade=graded)


def main():
    started = perf_counter()
    hashes = {}
    sources, _ = crib.prior.load_sources(hashes)
    rows = crib.framing.passages(hashes)
    bodies = crib.framing.eye_bodies(hashes)
    lengths = {panel: len(body) for panel, body in bodies.items()}
    words = physical_audit.source_words(replay.load("primary.json"))
    report = cover_certificate(sources, rows, lengths)
    witness = replay.load("exception_radius.json")["results"]["3"]["witness"]
    verified = audit_witness(sources, words, rows, bodies, witness, report["required_overrides"])
    report.update(input_sha256=hashes, witness=verified, wall_seconds=perf_counter() - started)
    crib.save("context_certificate.json", report)
    print("counts", report["counts"], "residue exceptions", report["residue_certificate_exceptions"],
          "three-exception full-atlas conflict", verified["conflict"], "seconds", report["wall_seconds"])


if __name__ == "__main__":
    main()
