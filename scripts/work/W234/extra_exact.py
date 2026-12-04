"""Follow-up G: exact feasibility of the forced-site union with three active bans."""

from collections import Counter, defaultdict
import json
from pathlib import Path
import random
import time

from run import NOTE, OUT, ROOT, pair_record, read, sha, utc
from extra_ban import PackedExtra, LiteralExtra, layouts, relative_candidates
from disjoint_book import literal_at_sites, site_pairs
from disjoint_replay import enumerate_choices
from rotor import Capped, bits, counts, grade_common, intersections, pair_menu, supports
from transpose import minimum_tree, size
from plants import ALPHABET, LENGTHS, PERIOD, origins_for
from controls import no_doubles, verify_chart
from literal import physical_bodies

EXTRAS = (1, 3, 11, 33, 64, 81)


class PackedExactExtra(PackedExtra):
    def __init__(self, packet, period, alphabet, deadline):
        super().__init__(packet, period, alphabet)
        self.deadline = deadline

    def choose(self, domains, occupied, used, active):
        if not domains:
            return True
        if time.process_time() >= self.deadline:
            raise Capped
        filtered = []
        mandatory = occupied
        for options in domains:
            available = []
            for address, implied in options:
                if address & used:
                    continue
                grown = implied | occupied
                if self.adjacency(grown) == active and size(grown) <= self.alphabet:
                    available.append((address, implied))
            if not available:
                return False
            filtered.append(available)
            required = available[0][1]
            for _, implied in available[1:]:
                required &= implied
            mandatory |= required
        if self.adjacency(mandatory) != active or size(mandatory) > self.alphabet:
            return False
        if mandatory != occupied:
            return self.choose(filtered, mandatory, used, active)
        best = min(range(len(filtered)), key=lambda index: len(filtered[index]))
        remaining = filtered[:best] + filtered[best + 1:]
        return any(self.choose(remaining, occupied | implied, used | address, active)
                   for address, implied in filtered[best])

    def accepted_gap(self, extra, occurrences, phase_sites):
        allowed = self.options[extra]
        domains = []
        for glyph, qs in occurrences.items():
            possible = allowed[qs[0]]
            for q in qs[1:]:
                possible &= allowed[q]
            domains.append([(a, self.rotate_sites(phase_sites[glyph], a.bit_length() - 1))
                            for a in bits(possible)])
        return self.choose(domains, self.required[extra], 0, self.active[extra])


def literal_exact(observed, period, alphabet, deadline, oracle=False, first_only=False):
    if max(map(len, observed)) > alphabet:
        return "capacity", ()
    overlap = intersections(observed)
    if max(map(len, overlap)) > 3:
        return "count", ()
    boundaries = defaultdict(list)
    for position, row in enumerate(overlap):
        for glyph in row:
            boundaries[glyph].append(position)

    extra_sites = set(layouts(period))
    for qs in boundaries.values():
        if len(qs) > 3:
            return "geometry", ()
        signature = tuple(q - qs[0] for q in qs[1:])
        if signature:
            extra_sites.intersection_update(relative_candidates(period, signature))
        if not extra_sites:
            return "geometry", ()
    appearances = {g: [q for q, row in enumerate(observed) if g in row] for g in boundaries}
    passing = []
    for extra in sorted(extra_sites):
        active = layouts(period)[extra]
        reserved = active | {(a - 1) % period for a in active}
        if oracle:
            survives = literal_at_sites(period, alphabet, boundaries, appearances, active, brute=True)
        else:
            domains = []
            for glyph, qs in boundaries.items():
                absolute = set.intersection(*({(q + a) % period for a in active} for q in qs))
                domains.append([(a, {(a - q) % period for q in appearances[glyph]})
                                for a in sorted(absolute)])
            survives = len(reserved) <= alphabet and enumerate_choices(
                domains, reserved, set(), active, period, alphabet, deadline
            )
        if survives:
            passing.append(extra)
            if first_only:
                break
    return ("passes" if passing else "sites"), tuple(passing)


class LiteralExactExtra(LiteralExtra):
    def __init__(self, packet, period, alphabet, deadline):
        super().__init__(packet, period, alphabet)
        self.deadline = deadline

    def check(self, occupied):
        return literal_exact(occupied, self.period, self.alphabet, self.deadline, first_only=True)[0]


def plant_pair(extra, number, deadline):
    rng = random.Random(f"W234|three-exact|{number}")
    cycle = rng.sample(range(PERIOD), PERIOD)
    origins = origins_for(number)
    active = layouts(PERIOD)[extra]
    reserved = active | {(a - 1) % PERIOD for a in active}
    eligible = [q for q in range(rng.randrange(2), PERIOD - 1, 2)
                if all((q - a) % PERIOD not in (0, 1, PERIOD - 1) for a in reserved)]
    base = (*sorted(reserved), *rng.sample(eligible, ALPHABET - len(reserved)))
    banned = {(base.index(a), base.index((a - 1) % PERIOD)) for a in active}
    assert site_pairs(set(base), PERIOD) == active
    book = [[cycle[(q + a) % PERIOD] for a in base] for q in range(PERIOD)]
    planned = [{} for _ in origins]
    for boundary in (0, 17):
        requests = [(phase, role) for a, b in sorted(banned)
                    for phase, role in ((boundary, a), (boundary + 1, b))]
        for (phase, role), panel in zip(requests, rng.sample(range(len(origins)), len(requests))):
            t = (phase - origins[panel]) % PERIOD
            assert t not in planned[panel]
            planned[panel][t] = role
    source = []
    for length, planned_body in zip(LENGTHS, planned):
        text = []
        for t in range(length):
            prev = text[-1] if text else None
            if t in planned_body:
                token = planned_body[t]
            else:
                following = planned_body.get(t + 1)
                token = rng.choice([role for role in range(ALPHABET)
                                    if (prev, role) not in banned and (role, following) not in banned])
            text.append(token)
        source.append(tuple(text))
    packet = tuple(tuple(book[(t + origin) % PERIOD][role] for t, role in enumerate(text))
                   for text, origin in zip(source, origins))
    checked = verify_chart(book, banned, packet, origins, source)
    assert all(map(no_doubles, packet))
    observed = supports(packet, PERIOD, origins)
    assert all(len(intersections(observed)[q]) == 3 for q in (0, 17))
    engine = PackedExactExtra(packet, PERIOD, ALPHABET, deadline)
    word = engine.lanes.pack([sum(1 << x for x in channel) for channel in observed])
    grade, allowed = literal_exact(observed, PERIOD, ALPHABET, deadline)
    assert engine.check(word) == grade == "passes" and extra in allowed
    return {"number": number, "extra_site": extra, "ordered_pairs": checked,
            "verified_cells": sum(LENGTHS), "projection_extra_sites": allowed,
            "cipher_sha256": sha(b"".join(map(bytes, packet)))}


def qualify(deadline):
    rng = random.Random("W234|three-exact-tiny")
    stats = Counter()
    for period in (7, 11):
        for _ in range(80):
            rows = tuple(set(rng.sample(range(period), rng.randrange(6))) for _ in range(period))
            alphabet = rng.choice((4, 5))
            engine = PackedExactExtra(((0,) * ((alphabet + 1) * period),), period, alphabet, deadline)
            word = engine.lanes.pack([sum(1 << x for x in channel) for channel in rows])
            first = engine.check(word)
            second = literal_exact(rows, period, alphabet, deadline)
            direct = literal_exact(rows, period, alphabet, deadline, oracle=True)
            assert first == second[0] and second == direct
            stats[first] += 1
            stats["direct_completion_cells"] += len(direct[1])
    return {"tiny": dict(stats), "plants": [plant_pair(extra, i, deadline)
                                           for i, extra in enumerate(EXTRAS, 1)]}


def search(packet, deadline, replay):
    engine = (LiteralExactExtra if replay else PackedExactExtra)(packet, PERIOD, ALPHABET, deadline)
    result = {"common": grade_common(engine)}
    try:
        pairs = pair_menu(engine, deadline)
    except Capped:
        return {**result, "tree": {"status": "capped", "survivors": []}}
    result.update(pairs=pairs, pair_counts=counts(pairs),
                  tree=minimum_tree(engine, pairs, deadline))
    details = []
    for origins in result["tree"]["survivors"]:
        status, admitted = literal_exact(supports(packet, PERIOD, origins), PERIOD, ALPHABET, deadline)
        assert status == "passes"
        details.append({"origins": origins, "extras": admitted})
    result["details"] = details
    pair_record(result)
    return result


def main():
    out = OUT / "extra_exact.json"
    assert not out.exists()
    began, wall, started = time.process_time(), time.monotonic(), utc()
    protocol = NOTE.read_text().split("### Follow-up G", 1)[1].split("\n\n### ", 1)[0].strip()
    result = {"protocol_sha256": sha(protocol.encode()), "code_sha256": sha(Path(__file__).read_bytes())}
    result["qualification"] = qualify(began + 30)
    result["qualification_cpu_seconds"] = time.process_time() - began
    packet = physical_bodies()
    assert tuple(map(len, packet)) == LENGTHS
    for name in ("primary", "literal"):
        timer = time.process_time()
        data = search(packet, min(timer + 195, began + 420), name == "literal")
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
