"""Compare the deck fitter with all starting decks on six-card puzzle sheets."""

from itertools import permutations
from random import Random
from time import process_time

from rg2039_run import DEADLINE, WORK, bank_replay, build, check, receipt, run, seed, wire
from wd2007_model import inverse

CARDS = 6
READERS = 2
KEYS = list(permutations(range(CARDS)))


def toy_packet(rng, number):
    """Generate a zero-double packet with a separated bank and a legal space move."""
    initial = rng.sample(range(CARDS), CARDS)
    move = list(range(CARDS))
    a, b = rng.sample(range(CARDS), 2)
    move[a], move[b] = move[b], move[a]
    forbidden = inverse(move)[CARDS - 1]
    if forbidden == 0:
        return toy_packet(rng, number)
    sites = [0, rng.choice([x for x in range(2, CARDS - 1) if x != forbidden])]
    source = [[rng.randrange(2) for _ in range(size)] for size in (5, 6, 7)]
    glyphs = []
    for row in source:
        deck = initial
        body = []
        for flag in row:
            body.append(deck[sites[1 - flag]])
            deck = deck[1:] + deck[:1]
            if flag:
                deck = [deck[p] for p in move]
        glyphs.append(body)
    flags = [[flag if t < rng_end else -1 for t, flag in enumerate(row)]
             for row, rng_end in zip(source, [rng.randrange(1, 7) for _ in source], strict=True)]
    assert bank_replay(glyphs, initial, move, 0, flags, size=READERS)
    if number % 3 == 0:
        body = rng.randrange(len(flags))
        flags[body][0] ^= 1
    return glyphs, move, flags


def main():
    started = process_time()
    check()
    binary = build("rg2039_deck.cpp", "rg2039-deck-toy",
                   options=(f"-DWB_CARDS={CARDS}", f"-DWB_READERS={READERS}"))
    rng = Random(seed("oracle/toys"))
    distribution = dict(empty=0, unique=0, multiple=0)
    cpu = 0.0
    for index in range(36):
        check()
        glyphs, move, flags = toy_packet(rng, index)
        expected = {key for key in KEYS
                    if bank_replay(glyphs, list(key), move, 0, flags, size=READERS)}
        data = wire([[2, DEADLINE], [len(glyphs), 0], *([len(row), *row] for row in glyphs),
                     *flags, move])
        lines, timing = run(f"oracle-{index}", [WORK / "build/rg2039-deck-toy"], data)
        assert lines[0].split()[1] == "0"
        output = [tuple(map(int, row.split())) for row in lines[1:]]
        assert len(output) == len(set(output)) == min(2, len(expected))
        assert set(output) <= expected
        result = ("empty", "unique", "multiple")[len(output)]
        distribution[result] += 1
        cpu += timing["cpu_s"]
    assert all(distribution.values())
    receipt("TOYS", status="PASS", cases=36, decks_checked=36 * len(KEYS),
            distribution=distribution, build=binary, solver_cpu_s=round(cpu, 6),
            controller_cpu_s=round(process_time() - started, 6))


if __name__ == "__main__":
    main()
