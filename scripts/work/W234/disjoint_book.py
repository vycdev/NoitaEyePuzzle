"""Follow-up C: propagate mandatory base sites across all disjoint spacings."""

from collections import Counter, defaultdict
from itertools import product
import json
from pathlib import Path
import random
import time

from run import NOTE, OUT, ROOT, pair_record, read, sha, utc
from gaps import (
    DISTANCES, PLANT_GAPS, PackedGaps, LiteralGaps, rotor_control, source_control,
)
from rotor import (
    Capped, addresses, assignments, bits, counts, grade_common, independent, intersections,
    pair_menu, primary, reorder_pairs, site_components_fit, supports,
)
from plants import ALPHABET, LENGTHS, PERIOD, origins_for
from literal import physical_bodies
from roles import load_eyes


class PackedMandatory(PackedGaps):
    def __init__(self, packet, period, alphabet, distances):
        super().__init__(packet, period, alphabet, distances)
        self.slot_mask = (1 << period) - 1
        self.required = {gap: addresses(0, (0, -1, gap, gap - 1), period)
                         for gap in distances}
        self.active = {gap: addresses(0, (0, gap), period) for gap in distances}
        self.phase_bits = tuple(1 << ((-q) % period) for q in range(period))

    def adjacency(self, slots):
        return slots & ((slots << 1) | (slots >> (self.period - 1)))

    def rotate_sites(self, slots, offset):
        return ((slots << offset) | (slots >> (self.period - offset))) & self.slot_mask

    def matching_fit(self, options):
        return site_components_fit(sum(bit for bit, _ in rows) for rows in options.values())

    def accepted_gap(self, distance, occurrences, phase_sites):
        allowed = self.options[distance]
        active = self.active[distance]
        reserved = self.required[distance]
        options = {}
        for glyph, phases in occurrences.items():
            addresses_for_glyph = allowed[phases[0]]
            for q in phases[1:]:
                addresses_for_glyph &= allowed[q]
            options[glyph] = [
                (bit, self.rotate_sites(phase_sites[glyph], bit.bit_length() - 1))
                for bit in bits(addresses_for_glyph)
            ]
        mandatory = reserved
        while True:
            expanded = mandatory
            for glyph, prior in options.items():
                legal = [(bit, implied) for bit, implied in prior
                         if self.adjacency(implied | mandatory) == active]
                if not legal:
                    return False
                options[glyph] = legal
                common = legal[0][1]
                for _, implied in legal[1:]:
                    common &= implied
                expanded |= common
            if bin(expanded).count("1") > self.alphabet or self.adjacency(expanded) != active:
                return False
            if expanded == mandatory:
                return self.matching_fit(options)
            mandatory = expanded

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
            if len(prior) != 1:
                return "geometry"
            difference = phase - prior[0]
            distance = min(difference, self.period - difference)
            if distance not in self.options or (required is not None and distance != required):
                return "geometry"
            required = distance
            occurrences[glyph] = (*prior, phase)

        phase_sites = {}
        for glyph in occurrences:
            present = (occupied >> glyph) & lanes.lane_starts
            phase_sites[glyph] = sum(self.phase_bits[(bit.bit_length() - 1) // 128]
                                     for bit in bits(present))
        eligible = (required,) if required is not None else self.distances
        if any(self.accepted_gap(gap, occurrences, phase_sites) for gap in eligible):
            return "passes"
        return "sites"


def site_pairs(book, period):
    return {start for start in book if (start - 1) % period in book}


def literal_at_sites(period, alphabet, occurrences, appearances, active, brute=False):
    occupied = active | {(a - 1) % period for a in active}
    choices = {
        g: {
            a: {(a - q) % period for q in appearances[g]}
            for a in set.intersection(*({(q + start) % period for start in active} for q in bounds))
        }
        for g, bounds in occurrences.items()
    }
    if brute:
        for selected in product(*(choices[g] for g in choices)):
            if len(set(selected)) != len(selected):
                continue
            book = occupied.union(*(choices[g][a] for g, a in zip(choices, selected)))
            if len(book) <= alphabet and site_pairs(book, period) == active:
                return True
        return False

    while True:
        filtered = {
            g: {a: required for a, required in options.items()
                if site_pairs(required | occupied, period) == active}
            for g, options in choices.items()
        }
        if any(not options for options in filtered.values()):
            return False
        new = occupied.union(*(set.intersection(*options.values()) for options in filtered.values()))
        if len(new) > alphabet or site_pairs(new, period) != active:
            return False
        if new == occupied:
            return assignments({g: set(options) for g, options in filtered.items()}) is not None
        occupied, choices = new, filtered


def literal_mandatory(observed, alphabet, distances, first_only=False, brute=False):
    period = len(observed)
    if max(map(len, observed)) > alphabet:
        return "capacity", ()
    overlap = intersections(observed)
    if max(map(len, overlap)) > 2:
        return "count", ()
    occurrences = defaultdict(set)
    for boundary, glyphs in enumerate(overlap):
        for glyph in glyphs:
            occurrences[glyph].add(boundary)
    if any(len(phases) > 2 for phases in occurrences.values()):
        return "geometry", ()
    differences = set()
    for phases in occurrences.values():
        if len(phases) == 2:
            a, b = sorted(phases)
            differences.add(min(b - a, period - (b - a)))
    eligible = [gap for gap in distances if all(gap == d for d in differences)]
    if not eligible:
        return "geometry", ()
    appearances = {g: {q for q, row in enumerate(observed) if g in row}
                   for g in occurrences}
    passing = []
    for gap in eligible:
        if literal_at_sites(period, alphabet, occurrences, appearances, {0, gap}, brute):
            passing.append(gap)
            if first_only:
                break
    return ("passes" if passing else "sites"), tuple(passing)


class LiteralMandatory(LiteralGaps):
    def check(self, occupied):
        return literal_mandatory(occupied, self.alphabet, self.distances, first_only=True)[0]


def qualification():
    rng = random.Random("W234|dephase-gap-tiny")
    tally = Counter()
    for period in (7, 11):
        distances = tuple(range(3, (period + 1) // 2))
        for _ in range(160):
            body = tuple(set(rng.sample(range(period), rng.randrange(6))) for _ in range(period))
            alphabet = rng.choice((4, 5))
            engine = PackedMandatory(((0,) * ((alphabet + 1) * period),), period, alphabet, distances)
            word = engine.lanes.pack([sum(1 << g for g in row) for row in body])
            packed = engine.check(word)
            literal, admitted = literal_mandatory(body, alphabet, distances)
            oracle, permitted = literal_mandatory(body, alphabet, distances, brute=True)
            assert packed == literal
            assert set(permitted).issubset(admitted)
            assert oracle != "passes" or packed == "passes"
            tally[literal] += 1
            tally["permitted_distances"] += len(permitted)
    controls = []
    prior = read("gaps_qualify")["controls"]
    for number, distance in enumerate(PLANT_GAPS, 1):
        rng = random.Random(f"W234|gap-rotor|{number}")
        chart, bans = rotor_control(rng, distance)
        origins = origins_for(number)
        source = source_control(rng, origins, bans)
        packet = tuple(tuple(chart[(t + origin) % PERIOD][role] for t, role in enumerate(text))
                       for text, origin in zip(source, origins))
        digest = sha(b"".join(map(bytes, packet)))
        record = prior[2 * (number - 1)]
        assert digest == record["packet_sha256"] and record["kind"] == "gap-rotor"
        occupied = supports(packet, PERIOD, origins)
        engine = PackedMandatory(packet, PERIOD, ALPHABET, DISTANCES)
        word = engine.lanes.pack([sum(1 << g for g in row) for row in occupied])
        grade, admitted = literal_mandatory(occupied, ALPHABET, DISTANCES)
        assert engine.check(word) == grade == "passes" and distance in admitted
        controls.append({"number": number, "distance": distance, "admitted": admitted, "sha256": digest})
    return {"tiny": dict(tally), "controls": controls}


def search(packet, deadline, replay):
    engine_type = LiteralMandatory if replay else PackedMandatory
    engine = engine_type(packet, PERIOD, ALPHABET, DISTANCES)
    result = {"common": grade_common(engine)}
    try:
        pairs = pair_menu(engine, deadline)
    except Capped:
        return {**result, "tree": {"status": "capped", "survivors": []}}
    if replay:
        order = (0, *reversed(range(1, len(packet))))
    else:
        score = Counter()
        for row in pairs:
            for body in row["bodies"]:
                score[body] += len(row["passed"])
        order = (0, *sorted(range(1, len(packet)), key=lambda index: (score[index], index)))
    reordered = engine_type(tuple(packet[i] for i in order), PERIOD, ALPHABET, DISTANCES)
    tree = (independent if replay else primary)(
        reordered, reorder_pairs(pairs, order, PERIOD), deadline, limit=1
    )
    tree["body_order"] = order
    details = []
    for i, placement in enumerate(tree["survivors"]):
        origins = [placement[order.index(j)] for j in range(len(order))]
        tree["survivors"][i] = origins
        observed = supports(packet, PERIOD, origins)
        status, admitted = literal_mandatory(observed, ALPHABET, DISTANCES)
        assert status == "passes"
        details.append({"origins": origins, "distances": admitted})
    result.update(tree=tree, pairs=pairs, pair_counts=counts(pairs), details=details)
    pair_record(result)
    return result


def main():
    out = OUT / "disjoint_book.json"
    assert not out.exists()
    began, wall, started = time.process_time(), time.monotonic(), utc()
    protocol = NOTE.read_text().split("### Follow-up C", 1)[1].split("\n\n### ", 1)[0].strip()
    result = {"protocol_sha256": sha(protocol.encode()), "code_sha256": sha(Path(__file__).read_bytes())}
    result["qualification"] = qualification()
    result["qualification_cpu_seconds"] = time.process_time() - began
    assert result["qualification_cpu_seconds"] < 10
    packet, hashes = load_eyes()
    literal = physical_bodies()
    assert packet == literal and tuple(map(len, packet)) == LENGTHS
    result.update(inputs_sha256=hashes)
    for name, bodies in (("primary", packet), ("literal", literal)):
        timer = time.process_time()
        data = search(bodies, min(timer + 80, began + 170), name == "literal")
        data["cpu_seconds"] = time.process_time() - timer
        result[name] = data
        print(name, data.get("pair_counts"), data["tree"]["status"],
              round(data["cpu_seconds"], 3), flush=True)
    a, b = result["primary"], result["literal"]
    if "pairs" in a and "pairs" in b:
        assert a["pairs"] == b["pairs"]
    assert a["common"] == b["common"]
    assert {a["tree"]["status"], b["tree"]["status"]} != {"exhausted", "limit"}
    result.update(start_utc=started, end_utc=utc(), cpu_seconds=time.process_time() - began,
                  elapsed_seconds=time.monotonic() - wall)
    blob = json.dumps(result, sort_keys=True, indent=2) + "\n"
    assert len(blob.encode()) < 2**20
    out.write_text(blob)
    print(out.relative_to(ROOT), round(result["cpu_seconds"], 3), flush=True)


if __name__ == "__main__":
    main()
