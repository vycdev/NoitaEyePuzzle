"""Follow-up F: independent literal forced-site certificates for disjoint bans."""

from collections import Counter, defaultdict
from functools import lru_cache
import json
from pathlib import Path
import random
import time

from run import NOTE, OUT, ROOT, pair_record, read, sha, utc
from disjoint_book import literal_at_sites, site_pairs
from gaps import DISTANCES, PLANT_GAPS, LiteralGaps, rotor_control, source_control
from rotor import Capped, counts, grade_common, intersections, pair_menu, supports
from transpose import minimum_tree
from plants import ALPHABET, LENGTHS, PERIOD, origins_for
from literal import physical_bodies


@lru_cache(maxsize=None)
def describe_gap(period, gap):
    active = frozenset((0, gap))
    base = active | {(a - 1) % period for a in active}
    return active, base


def enumerate_choices(domains, occupied, used, active, period, alphabet, deadline):
    if not domains:
        return True
    if time.process_time() >= deadline:
        raise Capped
    refined = []
    for options in domains:
        viable = []
        for address, implied in options:
            if address in used:
                continue
            grown = occupied | implied
            if len(grown) <= alphabet and site_pairs(grown, period) == active:
                viable.append((address, grown))
        if not viable:
            return False
        refined.append(viable)
    best = min(range(len(refined)), key=lambda index: len(refined[index]))
    next_domains = domains[:best] + domains[best + 1:]
    return any(enumerate_choices(next_domains, grown, used | {address}, active, period, alphabet, deadline)
               for address, grown in refined[best])


def gaps_under_book(observed, period, alphabet, distances, deadline, oracle=False, first_only=False):
    if max(map(len, observed)) > alphabet:
        return "capacity", ()
    overlap = intersections(observed)
    if max(map(len, overlap)) > 2:
        return "count", ()
    boundaries = defaultdict(list)
    for q, shared in enumerate(overlap):
        for glyph in shared:
            boundaries[glyph].append(q)
    possible = set(distances)
    for phases in boundaries.values():
        if len(phases) > 2:
            return "geometry", ()
        if len(phases) == 2:
            difference = phases[1] - phases[0]
            possible.intersection_update((min(difference, period - difference),))
        if not possible:
            return "geometry", ()
    appearances = {g: [q for q, row in enumerate(observed) if g in row]
                   for g in boundaries}
    passing = []
    for gap in sorted(possible):
        active, base = describe_gap(period, gap)
        if oracle:
            fits = literal_at_sites(period, alphabet, boundaries, appearances, active, brute=True)
        else:
            domains = []
            for glyph, seen in boundaries.items():
                primary, *others = seen
                allowed = {primary, (primary + gap) % period}
                for q in others:
                    allowed &= {q, (q + gap) % period}
                domains.append([(a, {(a - q) % period for q in appearances[glyph]})
                                for a in sorted(allowed)])
            fits = len(base) <= alphabet and enumerate_choices(
                domains, base, set(), active, period, alphabet, deadline
            )
        if fits:
            passing.append(gap)
            if first_only:
                break
    return ("passes" if passing else "sites"), tuple(passing)


class ExactLiteral(LiteralGaps):
    def __init__(self, packet, period, alphabet, distances, deadline):
        super().__init__(packet, period, alphabet, distances)
        self.deadline = deadline

    def check(self, occupied):
        return gaps_under_book(occupied, self.period, self.alphabet, self.distances,
                               self.deadline, first_only=True)[0]


def qualification(deadline):
    rng = random.Random("W234|literal-disjoint-tiny")
    stats = Counter()
    for period in (7, 11):
        distances = tuple(range(3, (period + 1) // 2))
        for _ in range(80):
            rows = tuple(set(rng.sample(range(period), rng.randrange(6))) for _ in range(period))
            alphabet = rng.choice((4, 5))
            exact = gaps_under_book(rows, period, alphabet, distances, deadline)
            exhaustive = gaps_under_book(rows, period, alphabet, distances, deadline, oracle=True)
            assert exact == exhaustive
            stats[exact[0]] += 1
            stats["tiny_gap_cells"] += len(distances)
            stats["tiny_passing_gap_cells"] += len(exact[1])

    controls = []
    registered = read("gaps_qualify")["controls"]
    for number, actual in enumerate(PLANT_GAPS, 1):
        rng = random.Random(f"W234|gap-rotor|{number}")
        rows, bans = rotor_control(rng, actual)
        origins = origins_for(number)
        source = source_control(rng, origins, bans)
        packet = tuple(tuple(rows[(t + offset) % PERIOD][role] for t, role in enumerate(text))
                       for text, offset in zip(source, origins))
        digest = sha(b"".join(map(bytes, packet)))
        assert digest == registered[2 * (number - 1)]["packet_sha256"]
        result, admitted = gaps_under_book(supports(packet, PERIOD, origins), PERIOD, ALPHABET,
                                          DISTANCES, deadline)
        assert result == "passes" and actual in admitted
        controls.append({"number": number, "actual_gap": actual, "admitted": admitted, "sha256": digest})
    return {"tiny": dict(stats), "controls": controls}


def main():
    out = OUT / "disjoint_replay.json"
    assert not out.exists()
    began, wall, started = time.process_time(), time.monotonic(), utc()
    protocol = NOTE.read_text().split("### Follow-up F", 1)[1].split("\n\n### ", 1)[0].strip()
    result = {"protocol_sha256": sha(protocol.encode()), "code_sha256": sha(Path(__file__).read_bytes())}
    deadline = began + 220
    result["qualification"] = qualification(deadline)
    packet = physical_bodies()
    assert tuple(map(len, packet)) == LENGTHS
    engine = ExactLiteral(packet, PERIOD, ALPHABET, DISTANCES, deadline)
    result["common"] = grade_common(engine)
    try:
        pairs = pair_menu(engine, deadline)
    except Capped:
        result["tree"] = {"status": "capped", "survivors": []}
    else:
        earlier = read("disjoint_book")["primary"]["pairs"]
        for row, prior in zip(pairs, earlier):
            assert row["bodies"] == prior["bodies"]
            pass_mask = sum(1 << q for q in row["passed"])
            assert (pass_mask & ~int(prior["passed"], 16)) == 0
        result.update(pairs=pairs, pair_counts=counts(pairs),
                      tree=minimum_tree(engine, pairs, deadline))
        for origins in result["tree"]["survivors"]:
            assert gaps_under_book(supports(packet, PERIOD, origins), PERIOD, ALPHABET, DISTANCES,
                                   deadline)[0] == "passes"
        pair_record(result)
    result.update(start_utc=started, end_utc=utc(), cpu_seconds=time.process_time() - began,
                  elapsed_seconds=time.monotonic() - wall)
    blob = json.dumps(result, sort_keys=True, indent=2) + "\n"
    assert len(blob.encode()) < 2**20
    out.write_text(blob)
    print(out.relative_to(ROOT), result["tree"]["status"],
          round(result["cpu_seconds"], 3), flush=True)


if __name__ == "__main__":
    main()
