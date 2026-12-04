"""Use actual predecessor letters to construct or refute synthetic geometry witnesses."""

from collections import Counter
from itertools import combinations
from random import Random
from time import perf_counter

import crib
import residue_power as power
from scripts.work.W235 import replay
from scripts.work.W221 import audit as physical_audit

INCOMING = {"A": "CF", "B": "GQ"}
TABLE_SEED = 2352949
BODY_SEED = 2352950
DRAWS = 4096


def contexts(sources):
    result = {}
    for version, source in sources.items():
        incoming = INCOMING[version]
        assert not set(incoming) & set(source.full)
        history = incoming + source.full
        result[version] = dict(enumerate(zip(source.full, history, history[1:]), source.start))
    return result


def tagged_from(table, contexts_by_version):
    return {v: {r: (letter, table[older + previous]) for r, (letter, older, previous) in opened.items()}
            for v, opened in contexts_by_version.items()}


def masked(sources, typed):
    return {v: {r: item for r, item in seq.items() if r >= sources[v].start + 2}
            for v, seq in typed.items()}


def candidate_sites(sources, rows, lengths):
    sites = []
    for row in rows:
        for offset in crib.prior.OFFSETS:
            for order in ("AB", "BA"):
                site = tuple((panel, start + offset) for panel, start in row.legs)
                if all(0 <= anchor + sources[v].start <= anchor + sources[v].stop <= lengths[panel]
                       for (panel, anchor), v in zip(site, order)):
                    sites.append((row, offset, order, site))
                    break
    return sites


def capacity_matching(registered):
    for size in range(4, 0, -1):
        for picks in combinations(registered, size):
            if len({panel for _, _, _, legs in picks for panel, _ in legs}) == 2 * size:
                return picks
    return ()


def supported_geometry(typed, registered):
    outcomes = {}
    for row, offset, _, _ in registered:
        shape = (offset, row.width)
        if shape not in outcomes:
            result = power.latent_core((typed["A"], typed["B"]), offset, row.width)
            assert (result is not None) == power.independent_feasible((typed["A"], typed["B"]), offset, row.width)
            outcomes[shape] = result
    return [site for site in registered if outcomes[site[1], site[0].width] is not None], outcomes


def build_body(source_glyphs, core, offset, anchor, length, rng):
    glyph_permutation = rng.sample(range(83), 83)
    strip = source_glyphs | dict(enumerate(core, -offset))
    observed = [None] * length
    for relative, glyph in strip.items():
        observed[anchor + relative] = glyph_permutation[glyph]
    for position, glyph in enumerate(observed):
        if glyph is None:
            excluded = set(observed[max(0, position - 1):position] + observed[position + 1:position + 2])
            observed[position] = rng.choice([glyph for glyph in range(83) if glyph not in excluded])
    assert crib.no_doubles(observed)
    return observed


def literal_audit(table, sources, typed, site, version, physical):
    panel, anchor = site
    source = sources[version]
    text = INCOMING[version] + source.full
    expected = {}
    for i, current in enumerate(text[2:], 2):
        last_two = text[i - 2:i]
        glyph = physical[panel][anchor + source.start + i - 2]
        tagged = current, table[last_two]
        assert typed[version][source.start + i - 2] == tagged
        assert expected.setdefault(glyph, tagged) == tagged
    assert len(set(expected.values())) == len(expected)
    forward = {kind: glyph for glyph, kind in expected.items()}
    for i in range(len(source.full)):
        tagged = (text[i + 2], table[text[i:i + 2]])
        assert forward[tagged] == physical[panel][anchor + source.start + i]


def score(sources, words, typed, sites, bodies, *, fixed=False):
    exact, qualified, edges = [], [], set()
    for site in sites:
        direct = crib.grade(sources, typed, site, bodies)
        probes, different, grades = replay.evaluate(words, site.legs, bodies, supplied_types=None if fixed else typed)
        assert grades == direct["assignments"] and different == [sorted(c) for c in direct["different"]]
        for (panel, anchor), independent, saved in zip(site.legs, probes, direct["legs"]):
            for version in "AB":
                forecasts = independent[version][3]
                assert sorted(saved[version]["predictions"]) == sorted(
                    (r, glyph, bodies[panel][anchor + r]) for r, glyph in forecasts.items()
                )
        for order, outcome in grades.items():
            occurrence = (site.identifier, site.offset, order)
            if outcome["exact"]:
                exact.append(occurrence)
            if outcome["qualified"]:
                qualified.append(occurrence)
                edges.add(tuple(sorted(panel for panel, _ in site.legs)))
    return dict(exact=exact, qualified=qualified, score=replay.max_disjoint(tuple(sorted(edges))))


def sample_packet(table, typed, sources, words, lengths, rows, matching, shapes, rng):
    bodies = {}
    expected = []
    sites = tuple(crib.prior.sites(rows))
    shifted_sites = []
    full_types = masked(sources, typed)
    for row, offset, order, legs in matching:
        core = shapes[offset, row.width]
        for (panel, anchor), v in zip(legs, order):
            observed = power.realize(typed[v], core, offset)
            bodies[panel] = build_body(observed, core, offset, anchor, lengths[panel], rng)
            literal_audit(table, sources, typed, (panel, anchor), v, bodies)
        left, right = (bodies[panel][anchor - offset:anchor - offset + row.width] for panel, anchor in legs)
        assert len(left) == len(right) == row.width
        assert power.canonical(left) == power.canonical(right)
        assert replay.equality_pairs(dict(enumerate(left))) == replay.equality_pairs(dict(enumerate(right)))
        expected.append((row.identifier, offset, order))
        (a, t), (b, u) = legs
        shifted_sites.append(crib.prior.Site(row.identifier, offset, ((a, t), (b, u - 1))))
    for panel, length in lengths.items():
        if panel not in bodies:
            bodies[panel] = build_body({}, (), 0, 0, length, rng)
    observed = score(sources, words, full_types, sites, bodies)
    assert set(expected) <= set(observed["qualified"])
    fixed = score(sources, words, crib.types(sources), sites, bodies, fixed=True)
    shifted = score(sources, words, full_types, shifted_sites, bodies)
    return dict(expected=expected, observed=observed, fixed=fixed, shifted=shifted, table=table, bodies=bodies)


def main():
    started = perf_counter()
    hashes = {}
    sources, _ = crib.prior.load_sources(hashes)
    words = physical_audit.source_words(replay.load("primary.json"))
    rows = crib.framing.passages(hashes)
    lengths = {panel: len(body) for panel, body in crib.framing.eye_bodies(hashes).items()}
    registered = candidate_sites(sources, rows, lengths)
    maximum = len(capacity_matching(registered))
    compiled = contexts(sources)
    histories = tuple(sorted({older + previous for seq in compiled.values() for _, older, previous in seq.values()}))
    rng, carrier = Random(TABLE_SEED), Random(BODY_SEED)
    draws = [dict(zip(histories, (rng.randrange(3) for _ in histories))) for _ in range(DRAWS)]
    counts = Counter()
    capacities = Counter()
    packets = []
    for index, table in enumerate(draws):
        typed = tagged_from(table, compiled)
        clean = all(crib.no_doubles(list(source.values())) for source in typed.values())
        counts["clean"] += clean
        if not clean:
            continue
        known = masked(sources, typed)
        forecast_power = power.source_power(known, 15)
        power.audit_power(known, 15, forecast_power)
        compatible, references, different = forecast_power
        if not (compatible and different and min(map(len, references)) >= 2):
            continue
        counts["powered"] += 1
        eligible, shapes = supported_geometry(typed, registered)
        matching = capacity_matching(eligible)
        capacities[len(matching)] += 1
        if len(matching) >= 2 and len(packets) < 24:
            packet = sample_packet(table, typed, sources, words, lengths, rows, matching, shapes, carrier)
            packets.append(dict(draw=index + 1, **packet))
    report = dict(histories=histories, seeds=[TABLE_SEED, BODY_SEED], draws=DRAWS, counts=counts,
                  capacities=capacities, absolute_maximum=maximum, packets=packets,
                  input_sha256=hashes, wall_seconds=perf_counter() - started)
    crib.save("full_history.json", report)
    print("counts", counts, "capacity", capacities, "maximum", maximum, "packets", len(packets),
          "seconds", report["wall_seconds"])


if __name__ == "__main__":
    main()
