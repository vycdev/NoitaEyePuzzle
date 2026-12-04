"""Follow-up A: share the two-collision search across all disjoint spacings."""

from collections import Counter, defaultdict
from itertools import permutations, product
from pathlib import Path
import json
import random
import time

from run import NOTE, OUT, ROOT, pair_record, read, sha, utc
from rotor import (
    Literal, Packed, addresses, assignments, bits, counts, grade_common, intersections, pair_menu,
    primary, reorder_pairs, site_components_fit, supports, independent, Capped,
)
from plants import ALPHABET, FORCED_MIDDLES, LENGTHS, PERIOD, origins_for
from controls import LINKED, no_doubles, pad, verify_chart
from literal import physical_bodies
from roles import load_eyes

DISTANCES = tuple(range(3, 42))
PLANT_GAPS = (3, 4, 7, 9, 13, 16, 19, 23, 29, 33, 37, 41)
DISJOINT = frozenset(((0, 1), (2, 3)))


def intersect_sites(boundaries, allowed_sites):
    domain = allowed_sites[boundaries[0]]
    if len(boundaries) == 2:
        domain &= allowed_sites[boundaries[1]]
    return domain


class PackedGaps(Packed):
    def __init__(self, packet, period, alphabet, distances):
        super().__init__(packet, period, alphabet, (0, 1))
        self.distances = distances
        self.options = {d: tuple(addresses(q, (0, d), period) for q in range(period))
                        for d in distances}

    def check(self, occupied):
        lanes = self.lanes
        high = lanes.high_count_bits
        if self.check_capacity and (lanes.multiply_counts(occupied) + self.over_capacity) & high:
            return "capacity"
        overlap = occupied & lanes.rotate(occupied, self.period - 1)
        if not overlap:
            return "passes"
        if (lanes.multiply_counts(overlap) + self.overflow) & high:
            return "count"
        occurrences = {}
        required = None
        for bit in bits(overlap):
            phase, glyph = divmod(bit.bit_length() - 1, 128)
            if glyph not in occurrences:
                occurrences[glyph] = (phase,)
                continue
            prior = occurrences[glyph]
            if len(prior) == 2:
                return "geometry"
            difference = phase - prior[0]
            distance = min(difference, self.period - difference)
            if distance not in self.options or (required is not None and distance != required):
                return "geometry"
            required = distance
            occurrences[glyph] = (*prior, phase)
        for distance in (required,) if required is not None else self.distances:
            options = self.options[distance]
            domains = [intersect_sites(phases, options) for phases in occurrences.values()]
            assert all(domains)
            if site_components_fit(domains):
                return "passes"
        return "site"


def literal_gaps(occupied, alphabet, distances, first_only=False):
    period = len(occupied)
    overlap = intersections(occupied)
    if max(map(len, occupied)) > alphabet:
        return "capacity", {}
    if max(map(len, overlap)) > 2:
        return "count", {}
    occurrences = defaultdict(set)
    for q, shared in enumerate(overlap):
        for glyph in shared:
            occurrences[glyph].add(q)
    if any(len(phases) > 2 for phases in occurrences.values()):
        return "geometry", {}
    # For q and r to name one common site, the cut distance is ±(q−r).
    enforced = {min((max(qs) - min(qs)), period - (max(qs) - min(qs)))
                for qs in occurrences.values() if len(qs) == 2}
    if len(enforced) > 1 or (enforced and not enforced.issubset(distances)):
        return "geometry", {}
    solutions = {}
    for d in sorted(enforced) if enforced else distances:
        options = {
            glyph: set.intersection(*({q, (q + d) % period} for q in phases))
            for glyph, phases in occurrences.items()
        }
        witness = assignments(options)
        if witness is not None:
            solutions[d] = options
            if first_only:
                break
    return ("passes" if solutions else "site"), solutions


class LiteralGaps(Literal):
    def __init__(self, packet, period, alphabet, distances):
        super().__init__(packet, period, alphabet, (0, 1))
        self.distances = distances

    def check(self, occupied):
        return literal_gaps(occupied, self.alphabet, self.distances, first_only=True)[0]


def explicit_domains(observed, period, distances):
    """Tiny reference: enumerate the placement of glyphs at distinct rotor sites."""
    if any(len(row) > 3 for row in observed):
        return set()
    overlaps = [(q, glyph) for q in range(period) for glyph in observed[q] & observed[(q + 1) % period]]
    glyphs = sorted({glyph for _, glyph in overlaps})
    return {
        gap for gap in distances
        if any(all((row[glyphs.index(glyph)] - q) % period in (0, gap) for q, glyph in overlaps)
               for row in permutations(range(period), len(glyphs)))
    }


def qualify_tiny():
    rng = random.Random("W234|gap-tiny")
    tally = Counter()
    for period in (5, 7):
        distances = tuple(range(1, (period + 1) // 2))
        for _ in range(24):
            packet = tuple(tuple(rng.randrange(period) for _ in range(rng.randrange(2, period + 3)))
                           for _ in range(3))
            packed = PackedGaps(packet, period, 3, distances)
            for u, v in product(range(period), repeat=2):
                origin = (0, u, v)
                observed = supports(packet, period, origin)
                first = packed.check(packed.tables[0][0] | packed.tables[1][u] | packed.tables[2][v])
                second, options = literal_gaps(observed, 3, distances)
                assert first == second and set(options) == explicit_domains(observed, period, distances)
                tally["tiny_origins"] += 1
                tally["tiny_distance_cells"] += len(distances)
                tally["tiny_passing_cells"] += len(options)
    observed = ({0, 1}, {0, 1, 2}, {2, 3, 4}, {3, 4}, set(), set(), set())
    grade, witness = literal_gaps(observed, 3, (1,))
    assert grade == "site" and not witness and not explicit_domains(observed, 7, (1,))
    return dict(tally, hall_fixtures=1)


def rotor_control(rng, gap):
    cycle = rng.sample(range(PERIOD), PERIOD)
    forced = (0, 82, gap, gap - 1)
    parity = rng.randrange(2)
    eligible = [site for site in range(parity, PERIOD - 1, 2)
                if all((site - other) % PERIOD not in (0, 1, PERIOD - 1) for other in forced)]
    base = (*forced, *rng.sample(eligible, ALPHABET - len(forced)))
    assert {(a, b) for a, b in product(range(ALPHABET), repeat=2)
            if (base[a] - base[b]) % PERIOD == 1} == DISJOINT
    return [[cycle[(q + site) % PERIOD] for site in base] for q in range(PERIOD)], DISJOINT


def repeated_scaffold(rng):
    cycle = rng.sample(range(PERIOD), PERIOD)
    repeated_glyph = cycle[0]
    cycle[17] = repeated_glyph
    rows = [[cycle[(q + 1) % PERIOD], cycle[q], cycle[q - 1], *([None] * (ALPHABET - 3))]
            for q in range(PERIOD)]
    pad(rows, PERIOD, rng)
    return rows, LINKED, repeated_glyph


def source_control(rng, origins, bans):
    planted = [{} for _ in origins]
    for middle in FORCED_MIDDLES:
        requests = {(phase, symbol)
                    for q in ((middle - 1) % PERIOD, middle)
                    for left, right in bans
                    for phase, symbol in ((q, left), ((q + 1) % PERIOD, right))}
        bodies = rng.sample(range(len(origins)), len(requests))
        for (phase, symbol), body in zip(sorted(requests), bodies):
            position = (phase - origins[body]) % PERIOD
            assert position not in planted[body]
            planted[body][position] = symbol

    texts = []
    for length, planned in zip(LENGTHS, planted):
        text = []
        prior = None
        for position in range(length):
            if position in planned:
                token = planned[position]
            else:
                following = planned.get(position + 1)
                token = rng.choice([role for role in range(ALPHABET)
                                    if (prior, role) not in bans and (role, following) not in bans])
            assert (prior, token) not in bans
            text.append(token)
            prior = token
        texts.append(tuple(text))
    return texts


def qualify_full():
    result = []
    for number, gap in enumerate(PLANT_GAPS, 1):
        for kind in ("gap-rotor", "repeat-pad"):
            rng = random.Random(f"W234|{kind}|{number}")
            origins = origins_for(number)
            if kind == "gap-rotor":
                chart, bans = rotor_control(rng, gap)
                repeated = None
            else:
                chart, bans, repeated = repeated_scaffold(rng)
            sources = source_control(rng, origins, bans)
            assert all(all(pair not in bans for pair in zip(source, source[1:])) for source in sources)
            packet = tuple(tuple(chart[(t + origin) % PERIOD][role] for t, role in enumerate(source))
                           for source, origin in zip(sources, origins))
            assert all(map(no_doubles, packet))
            pairs = verify_chart(chart, bans, packet, origins, sources)
            for q, left in enumerate(chart):
                right = chart[(q + 1) % PERIOD]
                here = {glyph: i for i, glyph in enumerate(left)}
                following = {glyph: i for i, glyph in enumerate(right)}
                assert {(here[glyph], following[glyph]) for glyph in here.keys() & following.keys()} == bans
            observed = supports(packet, PERIOD, origins)
            shared = intersections(observed)
            assert all(len(shared[q]) == 2
                       for middle in FORCED_MIDDLES for q in ((middle - 1) % PERIOD, middle))
            packed = PackedGaps(packet, PERIOD, ALPHABET, DISTANCES)
            used = packed.lanes.pack([sum(1 << x for x in channel) for channel in observed])
            grade, options = literal_gaps(observed, ALPHABET, DISTANCES)
            assert packed.check(used) == grade
            if repeated is None:
                assert grade == "passes" and gap in options
                repeated_at = None
            else:
                repeated_at = [q for q, glyphs in enumerate(shared) if repeated in glyphs]
                assert repeated_at == [0, 16, 17, 82] and grade == "geometry"
            result.append({"kind": kind, "number": number, "origins": origins, "grade": grade,
                           "gap": gap if repeated is None else None, "allowed_gaps": sorted(options),
                           "repeated_boundaries": repeated_at, "ordered_pairs": pairs,
                           "cells": sum(LENGTHS), "packet_sha256": sha(b"".join(map(bytes, packet)))})
    return result


def search_packet(packet, deadline, replay):
    engine = (LiteralGaps if replay else PackedGaps)(packet, PERIOD, ALPHABET, DISTANCES)
    result = {"common": grade_common(engine)}
    try:
        pairs = pair_menu(engine, deadline)
    except Capped:
        return {**result, "tree": {"status": "capped", "survivors": []}}
    result.update(pairs=pairs, pair_counts=counts(pairs))
    if replay:
        order = (0, *reversed(range(1, len(packet))))
        reversed_engine = LiteralGaps(tuple(packet[i] for i in order), PERIOD, ALPHABET, DISTANCES)
        tree = independent(reversed_engine, reorder_pairs(pairs, order, PERIOD), deadline, limit=1)
        tree["body_order"] = order
        for i, origins in enumerate(tree["survivors"]):
            tree["survivors"][i] = [origins[order.index(j)] for j in range(len(order))]
    else:
        tree = primary(engine, pairs, deadline, limit=1)
    result["tree"] = tree
    result["details"] = []
    for origins in tree["survivors"]:
        status, options = literal_gaps(supports(packet, PERIOD, origins), ALPHABET, DISTANCES)
        assert status == "passes"
        result["details"].append({
            "origins": origins,
            "domains_by_gap": {d: {g: sorted(sites) for g, sites in option.items()}
                               for d, option in options.items()},
        })
    pair_record(result)
    return result


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("qualify", "packed", "literal"))
    stage = parser.parse_args().stage
    out = OUT / f"gaps_{stage}.json"
    assert not out.exists()
    protocol = NOTE.read_text().split("### Follow-up A", 1)[1].split("\n\n### ", 1)[0].strip()
    pins = {"protocol_sha256": sha(protocol.encode()), "code_sha256": sha(Path(__file__).read_bytes())}
    start, began, wall = utc(), time.process_time(), time.monotonic()
    if stage == "qualify":
        result = {"tiny": qualify_tiny(), "controls": qualify_full()}
        assert time.process_time() - began < 55
    else:
        assert read("gaps_qualify")["pins"] == pins
        replay = stage == "literal"
        packet, hashes = load_eyes()
        assert tuple(map(len, packet)) == LENGTHS
        if replay:
            independent_packet = physical_bodies()
            assert packet == independent_packet
            packet = independent_packet
        result = search_packet(packet, began + (205 if replay else 210), replay)
        result["inputs_sha256"] = hashes
        if replay:
            earlier = read("gaps_packed")
            assert hashes == earlier["inputs_sha256"]
            assert result["common"] == earlier["common"]
            if "pairs" in result and "pairs" in earlier:
                assert earlier["pairs"] == result["pairs"]
            if result["tree"]["status"] == "exhausted":
                assert not earlier["tree"]["survivors"]
            if earlier["tree"]["status"] == "exhausted":
                assert not result["tree"]["survivors"]
    result.update(pins=pins, start_utc=start, end_utc=utc(),
                  cpu_seconds=time.process_time() - began, elapsed_seconds=time.monotonic() - wall)
    blob = json.dumps(result, sort_keys=True, indent=2) + "\n"
    assert len(blob.encode()) < 2**20
    out.write_text(blob)
    print(out.relative_to(ROOT), result.get("pair_counts"),
          result.get("tree", {}).get("status"), round(result["cpu_seconds"], 3), flush=True)


if __name__ == "__main__":
    main()
