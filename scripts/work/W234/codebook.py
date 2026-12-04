"""Follow-up B: dephase every appearance of each overlap-forced glyph."""

from collections import Counter
from itertools import product
import json
from pathlib import Path
import random
import time

from run import NOTE, OUT, ROOT, pair_record, sha, utc
from rotor import (
    Packed, Literal, Capped, addresses, bits, counts, grade_common, independent, intersections,
    pair_menu, primary, reorder_pairs, supports,
)
from plants import ALPHABET, LENGTHS, PERIOD, plant
from literal import Implications, physical_bodies
from roles import load_eyes

PINS = (0, -1, -2)
ACTIVE = (0, -1)


class PackedBook(Packed):
    def __init__(self, packet, period, alphabet):
        super().__init__(packet, period, alphabet, ACTIVE)
        self.book_limit = (1 << period) - 1
        self.reserved = addresses(0, PINS, period)
        self.active = addresses(0, ACTIVE, period)

    def has_extra_pair(self, occupied):
        rotated = ((occupied << 1) | (occupied >> (self.period - 1))) & self.book_limit
        return bool(occupied & rotated & ~self.active)

    def inspect(self, occupied):
        lanes = self.lanes
        high = lanes.high_count_bits
        if self.check_capacity and (lanes.multiply_counts(occupied) + self.over_capacity) & high:
            return "capacity", {}
        overlap = occupied & lanes.rotate(occupied, self.period - 1)
        if (lanes.multiply_counts(overlap) + self.overflow) & high:
            return "count", {}
        domains = {}
        for bit in bits(overlap):
            phase, glyph = divmod(bit.bit_length() - 1, 128)
            allowed = self.domain[phase]
            narrowed = domains.get(glyph, allowed) & allowed
            if not narrowed:
                return "glyph", {}
            domains[glyph] = narrowed

        choices = {}
        mandatory = self.reserved
        for glyph, domain in domains.items():
            present = (occupied >> glyph) & lanes.lane_starts
            phases = tuple((bit.bit_length() - 1) // 128 for bit in bits(present))
            options = []
            for bit in bits(domain):
                site = bit.bit_length() - 1
                implied = sum(1 << ((site - q) % self.period) for q in phases) | self.reserved
                if not self.has_extra_pair(implied):
                    options.append((site, implied))
            if not options:
                return "candidate", {}
            choices[glyph] = options
            common = options[0][1]
            for _, implied in options[1:]:
                common &= implied
            mandatory |= common
        if bin(mandatory).count("1") > self.alphabet:
            return "mandatory", {}

        graph = Implications(2 * len(choices))
        indexed = tuple(choices.values())
        for i, options in enumerate(indexed):
            if len(options) == 1:
                graph.forbid(2 * i + 1, 2 * i + 1)
            for j in range(i):
                for left, (a, first) in enumerate(options):
                    for right, (b, second) in enumerate(indexed[j]):
                        if a == b or self.has_extra_pair(first | second):
                            graph.forbid(2 * i + left, 2 * j + right)
        if graph.solve() is None:
            return "incompatible", choices
        return "passes", choices

    def check(self, occupied):
        return self.inspect(occupied)[0]


def adjacency(book, period):
    return {start for start in book if (start - 1) % period in book}


def literal_book(observed, alphabet, brute=False):
    period = len(observed)
    reserved = {x % period for x in PINS}
    active = {x % period for x in ACTIVE}
    overlaps = intersections(observed)
    if max(map(len, observed)) > alphabet:
        return "capacity", {}
    if max(map(len, overlaps)) > 2:
        return "count", {}
    glyphs = set().union(*overlaps)
    possible = {}
    for glyph in sorted(glyphs):
        starts = [q for q, shared in enumerate(overlaps) if glyph in shared]
        allowed = set(range(period))
        for q in starts:
            allowed &= {q, (q - 1) % period}
        if not allowed:
            return "glyph", {}
        possible[glyph] = allowed

    choices = {}
    mandatory = set(reserved)
    for glyph, addresses_for_glyph in possible.items():
        phases = {q for q, channel in enumerate(observed) if glyph in channel}
        domains = {}
        for a in addresses_for_glyph:
            implicated = reserved | {(a - q) % period for q in phases}
            if adjacency(implicated, period) == active:
                domains[a] = implicated
        if not domains:
            return "candidate", {}
        choices[glyph] = domains
        mandatory |= set.intersection(*domains.values())
    if len(mandatory) > alphabet:
        return "mandatory", {}

    if brute:
        glyph_order = sorted(choices)
        feasible = any(
            len(set(address_vector)) == len(address_vector)
            and adjacency(reserved.union(*(choices[g][a] for g, a in zip(glyph_order, address_vector))),
                          period) == active
            for address_vector in product(*(choices[g] for g in glyph_order))
        )
    else:
        def finite_search(domains, occupied, used):
            if not domains:
                return True
            refined = [
                [(a, implied) for a, implied in domain.items()
                 if a not in used and adjacency(occupied | implied, period) == active]
                for domain in domains
            ]
            shortest = min(range(len(refined)), key=lambda i: len(refined[i]))
            pending = domains[:shortest] + domains[shortest + 1:]
            return any(finite_search(pending, occupied | implied, used | {a})
                       for a, implied in refined[shortest])

        feasible = finite_search(list(choices.values()), reserved, set())
    return ("passes" if feasible else "incompatible"), choices


class LiteralBook(Literal):
    def __init__(self, packet, period, alphabet):
        super().__init__(packet, period, alphabet, ACTIVE)

    def check(self, occupied):
        return literal_book(occupied, self.alphabet)[0]


def qualify():
    rng = random.Random("W234|dephase-tiny")
    trials = Counter()
    for _ in range(1200):
        observed = tuple(set(rng.sample(range(7), rng.randrange(5))) for _ in range(7))
        alphabet = rng.choice((3, 4))
        engine = PackedBook(((0,) * ((alphabet + 1) * 7),), 7, alphabet)
        packed = engine.lanes.pack([sum(1 << x for x in row) for row in observed])
        first = engine.check(packed)
        literal, _ = literal_book(observed, alphabet)
        reference, _ = literal_book(observed, alphabet, brute=True)
        assert first == literal == reference
        trials[first] += 1

    order = range(7)
    for _ in range(120):
        cycle = rng.sample(order, 7)
        observed = tuple({cycle[q], cycle[q - 1], cycle[q - 2]} for q in order)
        engine = PackedBook(((0,) * 30,), 7, 3)
        word = engine.lanes.pack([sum(1 << x for x in channel) for channel in observed])
        assert engine.check(word) == literal_book(observed, 3, brute=True)[0] == "passes"
    for observed, expected in (
        (({0}, {0}, set(), {0}, set(), {0}, set()), "candidate"),
        (({0, 1}, {0, 1}, set(), set(), set(), set(), {0, 1}), "incompatible"),
    ):
        engine = PackedBook(((0,),) * 3, 7, 3)
        word = engine.lanes.pack([sum(1 << x for x in channel) for channel in observed])
        assert engine.check(word) == literal_book(observed, 3, brute=True)[0] == expected
        trials[f"injected_{expected}"] += 1

    rows = []
    for number in range(9, 13):
        for kind in ("rotor", "padded"):
            packet, origins, arm, verified, _ = plant(kind, number)
            assert arm == 2
            observed = supports(packet, PERIOD, origins)
            engine = PackedBook(packet, PERIOD, ALPHABET)
            packed = engine.lanes.pack([sum(1 << x for x in row) for row in observed])
            status = engine.check(packed)
            assert status == literal_book(observed, ALPHABET)[0]
            assert kind != "rotor" or status == "passes"
            rows.append({"kind": kind, "number": number, "grade": status,
                         "ordered_pairs": verified, "cipher_cells": sum(LENGTHS)})
    return {"tiny": dict(trials), "tiny_literal_positive": 120, "full_size": rows}


def examine(packet, origins):
    observed = supports(packet, PERIOD, origins)
    grade, choices = literal_book(observed, ALPHABET)
    return {
        "origins": origins, "grade": grade,
        "addresses": {glyph: sorted(options) for glyph, options in choices.items()},
    }


def prefix_search(packet, deadline, replay):
    engine_type = LiteralBook if replay else PackedBook
    engine = engine_type(packet, PERIOD, ALPHABET)
    summ = {"common": grade_common(engine)}
    try:
        pairs = pair_menu(engine, deadline)
    except Capped:
        return {**summ, "tree": {"status": "capped", "survivors": []}}
    if replay:
        order = (0, *reversed(range(1, len(packet))))
        rev_engine = engine_type(tuple(packet[i] for i in order), PERIOD, ALPHABET)
        tree = independent(rev_engine, reorder_pairs(pairs, order, PERIOD), deadline, limit=1)
        tree["body_order"] = order
        for i, origins in enumerate(tree["survivors"]):
            tree["survivors"][i] = [origins[order.index(j)] for j in range(len(order))]
    else:
        tree = primary(engine, pairs, deadline, limit=1)
    summ.update(pairs=pairs, tree=tree, pair_counts=counts(pairs),
                witnesses=[examine(packet, origins) for origins in tree["survivors"]])
    assert all(row["grade"] == "passes" for row in summ["witnesses"])
    pair_record(summ)
    return summ


def historical(packet):
    receipt = ROOT / "results/work/W136/eyes.json"
    previous = json.loads(receipt.read_text())
    known_origins = previous["tree"]["survivors"]
    assert len(known_origins) == 10
    engine = PackedBook(packet, PERIOD, ALPHABET)
    rows = []
    for i, origin in enumerate(known_origins, 1):
        packed = 0
        for body, shift in zip(engine.tables, origin):
            packed |= body[shift]
        row = examine(packet, origin)
        assert row["grade"] == engine.check(packed)
        rows.append({"w136_vector": i, **row})
    return rows


def main():
    out = OUT / "codebook.json"
    assert not out.exists()
    began, wall, start = time.process_time(), time.monotonic(), utc()
    protocol = NOTE.read_text().split("### Follow-up B", 1)[1].split("\n\n### ", 1)[0].strip()
    result = {"protocol_sha256": sha(protocol.encode()), "code_sha256": sha(Path(__file__).read_bytes())}
    result["qualification"] = qualify()
    result["qualification_cpu_seconds"] = time.process_time() - began
    assert result["qualification_cpu_seconds"] < 8
    packet, hashes = load_eyes()
    independent_packet = physical_bodies()
    assert packet == independent_packet and tuple(map(len, packet)) == LENGTHS
    result.update(inputs_sha256=hashes, prefix_rows=[], historical=historical(packet))
    for n in range(3, len(packet) + 1):
        row = {"bodies": n}
        for name, body_packet in (("primary", packet), ("literal", independent_packet)):
            timer = time.process_time()
            deadline = min(timer + 18, began + 260)
            route = prefix_search(body_packet[:n], deadline, name == "literal")
            route["cpu_seconds"] = time.process_time() - timer
            row[name] = route
        a, b = row["primary"], row["literal"]
        if "pairs" in a and "pairs" in b:
            assert a["pairs"] == b["pairs"]
        assert a["common"] == b["common"]
        statuses = {a["tree"]["status"], b["tree"]["status"]}
        assert statuses != {"exhausted", "limit"}
        result["prefix_rows"].append(row)
        print(n, sorted(statuses), round(a["cpu_seconds"], 3), round(b["cpu_seconds"], 3), flush=True)
        if statuses == {"exhausted"} or time.process_time() - began >= 260:
            break

    result.update(start_utc=start, end_utc=utc(), cpu_seconds=time.process_time() - began,
                  elapsed_seconds=time.monotonic() - wall)
    blob = json.dumps(result, sort_keys=True, indent=2) + "\n"
    assert len(blob.encode()) < 2**20
    out.write_text(blob)
    print(out.relative_to(ROOT), round(result["cpu_seconds"], 3), flush=True)


if __name__ == "__main__":
    main()
