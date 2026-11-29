"""Build, test and call the bounded Separator space-emission move ranker."""

import argparse
from itertools import permutations
from random import Random
from time import process_time

from sc2071_common import BUILD, FLAGS, ROOT, WORK, checkpoint, environment, pin, read, run, write

BINARY = BUILD / "sc2071-force"
SOURCE = ROOT / "scripts/sc2071_force.cpp"
BEAM_WIDTH = 16
DESCENTS = 160
LOW, HIGH = 8, 16
CAP = 120


def build():
    run([*FLAGS, str(SOURCE), "-o", str(BINARY)])
    return dict(source=pin(SOURCE), binary=pin(BINARY))


def wire(packet, claims, seed=0, cap=CAP, low=LOW, high=HIGH, scored=()):
    glyphs, deck, site = (packet[field] for field in ("glyphs", "deck", "space"))
    cards = len(deck)
    if sorted(deck) != list(range(cards)) or not 0 <= site < cards:
        raise ValueError("Expected a permutation deck and a valid space site")
    if len(claims) != len(glyphs):
        raise ValueError("Expected claims for each body")
    header = [cards, site, low, high, len(glyphs), BEAM_WIDTH, DESCENTS, cap, seed, len(scored)]
    lines = [header, deck]
    for row, clocks in zip(glyphs, claims, strict=True):
        clocks = sorted(set(clocks))
        if any(not 0 <= t < len(row) for t in clocks):
            raise ValueError("A claimed space clock is outside the body")
        lines.append([len(clocks), *(value for t in clocks for value in (t, row[t]))])
    lines.extend(scored)
    return "\n".join(" ".join(map(str, row)) for row in lines) + "\n"


def literal(packet, claims, row):
    """Physical replay under claimed clocks, including missed and false updates."""
    deck, site = packet["deck"], packet["space"]
    hits = 0
    for glyphs, clocks in zip(packet["glyphs"], claims, strict=True):
        state = deck[:]
        for t, g in enumerate(glyphs):
            active = t in clocks
            hits += active and state[site] == g
            state = state[1:] + state[:1]
            if active:
                state = [state[p] for p in row]
    return hits


def force(packet, claims, seed, cap=CAP, low=LOW, high=HIGH):
    value = wire(packet, claims, seed, cap, low, high)
    stdout = run([str(BINARY)], input=value, text=True, capture_output=True, timeout=cap * 4 + 15).stdout
    header, *lines = stdout.splitlines()
    count, sweeps, capped, cpu_s = header.split()
    assert int(count) == len(lines) <= 3
    results = []
    ids = list(range(len(packet["deck"])))
    for line in lines:
        hits, votes, width, *row = map(int, line.split())
        assert sorted(row) == ids and width == sum(a != b for a, b in enumerate(row))
        assert low <= width <= high and literal(packet, claims, row) == hits
        results.append(dict(move=row, hits=hits, direct_votes=votes, support=width))
    return dict(ranks=results, cpu_s=float(cpu_s), sweeps=int(sweeps), capped=bool(int(capped)))


def toy_votes(packet, claims, row):
    inverse = {g: p for p, g in enumerate(packet["deck"])}
    site = packet["space"]
    cards = len(row)
    points = 0
    for glyphs, clocks in zip(packet["glyphs"], claims, strict=True):
        for j, t in enumerate(clocks):
            observed = inverse[glyphs[t]]
            expected = (t + site) % cards
            if observed != expected:
                points += sum(row[(expected - u - 1) % cards] == (observed - u - 1) % cards
                              for u in clocks[:j])
    return points


def toys():
    results = []
    for cards, seed in ((6, 2050117), (7, 1393432)):
        rng = Random(seed)
        deck = list(range(cards))
        rng.shuffle(deck)
        site = rng.randrange(cards)
        claims = [[0, 2, 4, 10], [1, 6, 7, 10, 13], [0, 3, 4, 10, 12]]
        glyphs = [[rng.randrange(cards) for t in range(15)] for body in claims]
        packet = dict(deck=deck, space=site, glyphs=glyphs)
        rows = list(permutations(range(cards)))
        measured = [int(v) for v in run([str(BINARY)], input=wire(packet, claims, scored=rows),
                                       text=True, capture_output=True).stdout.splitlines()]
        expected = [literal(packet, claims, row) for row in rows]
        assert measured == expected
        eligible = [(-hits, -toy_votes(packet, claims, row), width, row)
                    for row, hits in zip(rows, expected, strict=True)
                    if (row[site] + 1) % cards != site
                    and 2 <= (width := sum(p != q for p, q in enumerate(row))) <= cards]
        result = force(packet, claims, seed, low=2, high=cards)
        actual = [(-r["hits"], -r["direct_votes"], r["support"], tuple(r["move"]))
                  for r in result["ranks"]]
        assert actual == sorted(eligible)[:3]
        results.append(dict(cards=cards, total=len(rows), eligible=len(eligible),
                            exact_top_scores=[-row[0] for row in actual], cpu_s=result["cpu_s"]))
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet")
    parser.add_argument("output")
    args = parser.parse_args()
    environment(WORK / "tmp")
    value = read(args.packet)
    result = force(value, value["claims"], value.get("seed", 0))
    write(args.output, result)


if __name__ == "__main__":
    main()
