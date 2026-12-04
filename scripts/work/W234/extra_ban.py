"""Follow-up D: keep a linked pair and permit one more active collision."""

from collections import Counter, defaultdict, deque
from functools import lru_cache
from itertools import combinations
import json
from pathlib import Path
import random
import time

from run import NOTE, OUT, ROOT, pair_record, read, sha, utc
from disjoint_book import PackedMandatory, literal_at_sites, site_pairs
from rotor import (
    Capped, Literal, addresses, bits, counts, grade_common, independent, intersections,
    pair_menu, primary, reorder_pairs, supports,
)
from plants import ALPHABET, FORCED_MIDDLES, LENGTHS, PERIOD, origins_for
from controls import no_doubles, verify_chart
from literal import physical_bodies
from roles import load_eyes

EXTRAS = (1, 3, 7, 11, 16, 24, 33, 42, 55, 64, 73, 81)


@lru_cache(maxsize=None)
def layouts(period):
    result = {}
    for extra in range(1, period - 1):
        active = frozenset((0, period - 1, extra))
        reserved = active | {(a - 1) % period for a in active}
        if site_pairs(reserved, period) == active:
            result[extra] = active
    return result


def signatures(period):
    eligible = defaultdict(int)
    for extra, active in layouts(period).items():
        for site in active:
            offsets = sorted((site - other) % period for other in active if site != other)
            for length in (1, 2):
                for signature in combinations(offsets, length):
                    eligible[signature] |= 1 << extra
    return eligible


def breadth_first_matching(options):
    owners = {}
    for newcomer in options:
        incoming = {newcomer: None}
        pending = deque([newcomer])
        visited = set()
        found = None
        while pending and found is None:
            glyph = pending.popleft()
            for site, _ in options[glyph]:
                if site in visited:
                    continue
                visited.add(site)
                if site not in owners:
                    found = glyph, site
                    break
                owner = owners[site]
                if owner not in incoming:
                    incoming[owner] = glyph, site
                    pending.append(owner)
        if found is None:
            return False
        glyph, site = found
        while incoming[glyph] is not None:
            owners[site] = glyph
            glyph, site = incoming[glyph]
        owners[site] = glyph
    return True


class PackedExtra(PackedMandatory):
    def __init__(self, packet, period, alphabet):
        super().__init__(packet, period, alphabet, ())
        self.overflow = 124 * self.lanes.lane_starts
        self.signature = signatures(period)
        self.available = 0
        for extra, active in layouts(period).items():
            reserved = active | {(start - 1) % period for start in active}
            self.available |= 1 << extra
            self.required[extra] = addresses(0, reserved, period)
            self.active[extra] = addresses(0, active, period)
            self.options[extra] = tuple(addresses(q, active, period) for q in range(period))

    def matching_fit(self, options):
        return breadth_first_matching(options)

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
        eligible = self.available
        for bit in bits(overlap):
            phase, glyph = divmod(bit.bit_length() - 1, 128)
            old = occurrences.get(glyph)
            if old is None:
                occurrences[glyph] = (phase,)
                continue
            if len(old) == 3:
                return "geometry"
            extended = (*old, phase)
            key = tuple(q - extended[0] for q in extended[1:])
            eligible &= self.signature[key]
            if not eligible:
                return "geometry"
            occurrences[glyph] = extended

        phase_sites = {}
        for glyph in occurrences:
            present = (occupied >> glyph) & lanes.lane_starts
            phase_sites[glyph] = sum(self.phase_bits[(bit.bit_length() - 1) // 128]
                                     for bit in bits(present))
        if any(self.accepted_gap(bit.bit_length() - 1, occurrences, phase_sites)
               for bit in bits(eligible)):
            return "passes"
        return "sites"


@lru_cache(maxsize=None)
def relative_candidates(period, signature):
    return frozenset(
        extra for extra, active in layouts(period).items()
        if set.intersection(*({(q + a) % period for a in active} for q in (0, *signature)))
    )


def literal_extra(observed, alphabet, first_only=False, brute=False):
    period = len(observed)
    if max(map(len, observed)) > alphabet:
        return "capacity", ()
    overlap = intersections(observed)
    if max(map(len, overlap)) > 3:
        return "count", ()
    occurrences = defaultdict(set)
    for q, shared in enumerate(overlap):
        for glyph in shared:
            occurrences[glyph].add(q)
    eligible = set(layouts(period))
    for phases in occurrences.values():
        if len(phases) > 3:
            return "geometry", ()
        if len(phases) > 1:
            origin = min(phases)
            signature = tuple(sorted(q - origin for q in phases if q != origin))
            eligible.intersection_update(relative_candidates(period, signature))
        if not eligible:
            return "geometry", ()
    appearances = {g: {q for q, row in enumerate(observed) if g in row}
                   for g in occurrences}
    admitted = []
    for extra in sorted(eligible):
        active = layouts(period)[extra]
        if literal_at_sites(period, alphabet, occurrences, appearances, active, brute):
            admitted.append(extra)
            if first_only:
                break
    return ("passes" if admitted else "sites"), tuple(admitted)


class LiteralExtra(Literal):
    def __init__(self, packet, period, alphabet):
        super().__init__(packet, period, alphabet, ())

    def check(self, occupied):
        return literal_extra(occupied, self.alphabet, first_only=True)[0]


def plant(extra, number):
    rng = random.Random(f"W234|three-active|{number}")
    origins = origins_for(number)
    phase_cycle = rng.sample(range(PERIOD), PERIOD)
    active = layouts(PERIOD)[extra]
    reserved = active | {(a - 1) % PERIOD for a in active}
    parity = rng.randrange(2)
    eligible = [q for q in range(parity, PERIOD - 1, 2)
                if all((q - a) % PERIOD not in (0, 1, PERIOD - 1) for a in reserved)]
    base = (*sorted(reserved), *rng.sample(eligible, ALPHABET - len(reserved)))
    assert site_pairs(set(base), PERIOD) == active
    banned = {(base.index(site), base.index((site - 1) % PERIOD)) for site in active}
    book = [[phase_cycle[(q + a) % PERIOD] for a in base] for q in range(PERIOD)]
    planned = [{} for _ in origins]
    for q in FORCED_MIDDLES:
        requests = {(phase, symbol) for a, b in banned for phase, symbol in ((q, a), (q + 1, b))}
        assert len(requests) == 6
        for (phase, symbol), body in zip(sorted(requests), rng.sample(range(len(origins)), len(requests))):
            position = (phase - origins[body]) % PERIOD
            assert position not in planned[body]
            planned[body][position] = symbol
    texts = []
    for length, planned_body in zip(LENGTHS, planned):
        text = []
        last = None
        for t in range(length):
            if t in planned_body:
                token = planned_body[t]
            else:
                following = planned_body.get(t + 1)
                token = rng.choice([role for role in range(ALPHABET)
                                    if (last, role) not in banned and (role, following) not in banned])
            assert (last, token) not in banned
            text.append(token)
            last = token
        texts.append(tuple(text))
    packet = tuple(tuple(book[(t + origin) % PERIOD][role] for t, role in enumerate(text))
                   for text, origin in zip(texts, origins))
    assert all(map(no_doubles, packet))
    ordered_pairs = verify_chart(book, banned, packet, origins, texts)
    observed = supports(packet, PERIOD, origins)
    shared = intersections(observed)
    assert all(len(shared[q]) == 3 for q in FORCED_MIDDLES)
    engine = PackedExtra(packet, PERIOD, ALPHABET)
    word = engine.lanes.pack([sum(1 << x for x in channel) for channel in observed])
    grade, allowed = literal_extra(observed, ALPHABET)
    assert engine.check(word) == grade == "passes" and extra in allowed
    return {"number": number, "extra_site": extra, "ordered_pairs": ordered_pairs,
            "verified_cells": sum(LENGTHS), "projection_extra_sites": allowed,
            "cipher_sha256": sha(b"".join(map(bytes, packet)))}


def qualify():
    rng = random.Random("W234|three-book-tiny")
    stats = Counter()
    for period in (7, 11):
        for _ in range(160):
            rows = tuple(set(rng.sample(range(period), rng.randrange(6))) for _ in range(period))
            alphabet = rng.choice((4, 5))
            engine = PackedExtra(((0,) * ((alphabet + 1) * period),), period, alphabet)
            word = engine.lanes.pack([sum(1 << x for x in channel) for channel in rows])
            first = engine.check(word)
            second, solutions = literal_extra(rows, alphabet)
            _, enough = literal_extra(rows, alphabet, brute=True)
            assert first == second and set(enough).issubset(solutions)
            stats[first] += 1
            stats["direct_completion_cells"] += len(enough)
    return {"tiny": dict(stats), "plants": [plant(extra, i) for i, extra in enumerate(EXTRAS, 1)]}


def search(packet, deadline, replay):
    engine_type = LiteralExtra if replay else PackedExtra
    engine = engine_type(packet, PERIOD, ALPHABET)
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
    reordered = engine_type(tuple(packet[i] for i in order), PERIOD, ALPHABET)
    tree = (independent if replay else primary)(
        reordered, reorder_pairs(pairs, order, PERIOD), deadline, limit=1
    )
    tree["body_order"] = order
    details = []
    for i, placement in enumerate(tree["survivors"]):
        origins = [placement[order.index(j)] for j in range(len(order))]
        tree["survivors"][i] = origins
        observed = supports(packet, PERIOD, origins)
        status, admitted = literal_extra(observed, ALPHABET)
        assert status == "passes"
        details.append({"origins": origins, "extras": admitted,
                        "overlaps": {q: sorted(shared) for q, shared in enumerate(intersections(observed))
                                     if shared}})
    result.update(tree=tree, pairs=pairs, pair_counts=counts(pairs), details=details)
    pair_record(result)
    return result


def main():
    out = OUT / "extra_ban.json"
    assert not out.exists()
    began, wall, started = time.process_time(), time.monotonic(), utc()
    protocol = NOTE.read_text().split("### Follow-up D", 1)[1].split("\n\n### ", 1)[0].strip()
    result = {"protocol_sha256": sha(protocol.encode()), "code_sha256": sha(Path(__file__).read_bytes())}
    result["qualification"] = qualify()
    result["qualification_cpu_seconds"] = time.process_time() - began
    assert result["qualification_cpu_seconds"] < 35
    assert len(layouts(PERIOD)) == 79 and set(range(1, 82)) - set(layouts(PERIOD)) == {2, 80}
    earlier = sum(read(name)["cpu_seconds"] for name in
                  ("gaps_qualify", "gaps_packed", "gaps_literal", "codebook", "disjoint_book"))
    total = min(400, 900 - earlier - 8)
    assert total > result["qualification_cpu_seconds"]
    packet, hashes = load_eyes()
    literal = physical_bodies()
    assert packet == literal and tuple(map(len, packet)) == LENGTHS
    result.update(inputs_sha256=hashes, extra_starts=list(layouts(PERIOD)), cpu_allowance=total)
    for number, (name, bodies) in enumerate((("primary", packet), ("literal", literal))):
        timer = time.process_time()
        remaining = (began + total - timer) / (2 - number)
        data = search(bodies, timer + min(180, remaining), name == "literal")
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
