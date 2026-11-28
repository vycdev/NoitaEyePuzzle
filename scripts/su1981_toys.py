"""Compare both support-only crib forms with a physical small-deck oracle."""

from itertools import permutations
import json
from random import Random

from ft1578_runtime import awake, environment, pin, read
from su1981_run import (BINARY, OUT, SOURCE, WORK, begin, build, checkpoint, command,
                        independently_replay, move_support, native, prepare, support_packet)


def physical_decode(ciphertext, q, pull, bank, space):
    words = []
    for line in ciphertext:
        deck, word = q, []
        for glyph in line:
            reader = deck.index(glyph)
            if reader not in bank:
                return None
            word.append(reader)
            deck = deck[1:] + deck[:1]
            if reader == space:
                deck = tuple(deck[p] for p in pull)
        words.append(word)
    return words


def physical_encode(words, q, pull, sites):
    cipher = []
    for word in words:
        deck, glyphs = q, []
        for x in word:
            glyphs.append(deck[sites[x]])
            deck = deck[1:] + deck[:1]
            if x == len(sites) - 1:
                deck = tuple(deck[p] for p in pull)
        cipher.append(glyphs)
    return cipher


def derangements(n, support):
    for sources in permutations(support):
        if any(p == src for p, src in zip(support, sources, strict=True)):
            continue
        pull = list(range(n))
        for p, src in zip(support, sources, strict=True):
            pull[p] = src
        yield tuple(pull)


def toy(i):
    rng = Random(19810000 + i)
    n, a = 6, 3
    q = tuple(rng.sample(range(n), n))
    bank = tuple(range(i % 2, n, 2))
    sites = rng.sample(bank, a)
    support = sorted(rng.sample(range(n), 3 + i % 2))
    pull = rng.choice(list(derangements(n, support)))
    words = [[1, 2, x] + rng.choices(range(a), k=18 + x) for x in range(a)]
    return n, a, q, sites, pull, words


def signature(q, pull, bank, space, observed):
    return tuple(pull), tuple(sorted(bank)), space, tuple(q.index(g) for g in observed)


def matches(crib, decoded, space, space_name):
    named = {space_name: space}
    used = {space}
    for clues, readers in zip(crib, decoded, strict=True):
        for clue, reader in zip(clues, readers, strict=True):
            if clue is None:
                continue
            if clue == -2:
                if reader == space:
                    return False
                continue
            if clue in named:
                if reader != named[clue]:
                    return False
            elif reader in used:
                return False
            else:
                named[clue] = reader
                used.add(reader)
    return True


def oracle(cipher, n, support, packets, observed, end):
    only_banks = [tuple(range(offset, n, 2)) for offset in range(2)]
    moves = list(derangements(n, support))
    accepted = {mode: set() for mode in packets}
    for q in permutations(range(n)):
        if awake() >= end:
            raise TimeoutError("Toy oracle reached Stage 1 awake deadline")
        first = q.index(cipher[0][0])
        for bank in only_banks:
            if first not in bank:
                continue
            for space in bank:
                for pull in moves:
                    decoded = physical_decode(cipher, q, pull, bank, space)
                    if decoded is None:
                        continue
                    for mode, packet in packets.items():
                        if matches(packet["crib"], decoded, space, packet["a"] - 1):
                            accepted[mode].add(signature(q, pull, bank, space, observed))
    return accepted


def validate():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    end = begin("STAGE1", 3600)
    build(SOURCE, BINARY, end)
    rows = []
    for i in range(12):
        n, a, q, sites, pull, words = toy(i)
        support = move_support(pull)
        cipher = physical_encode(words, q, pull, sites)
        observed = sorted({g for line in cipher for g in line})
        planted = signature(q, pull, sites, sites[-1], observed)
        k = 4 + i % 7
        packets = {mode: support_packet(cipher, words, n, a, support, k, mode)[0]
                   for mode in ("pattern", "spaces")}
        expected = oracle(cipher, n, support, packets, observed, end)
        for mode, packet in packets.items():
            paths = prepare(WORK / "toys" / f"{i:02}-{mode}", packet)
            with paths["errors"].open("w") as errors:
                native(command(BINARY, paths, 60, end, 0), end, stderr=errors)
            status = read(paths["receipt"])
            assert status["exhausted"]
            found = set()
            for line in paths["keys"].read_text().splitlines():
                key = json.loads(line)
                independently_replay(packet, key)
                found.add(signature(key["q"], key["separator_row"], key["sites"],
                                    key["sites"][-1], observed))
            assert found == expected[mode] and planted in found, (i, mode, found, expected[mode])
            assert status["saved_witnesses"] == status["mechanical_keys"] == len(found)
            rows.append(dict(seed=19810000 + i, k=k, mode=mode, exact_keys=len(found),
                             distinct_arrow_rows=len({sig[0] for sig in found}),
                             planted_arrows_recovered=True, nodes=status["nodes"],
                             cpu_seconds=status["cpu_seconds"],
                             pins={name: pin(paths[name]) for name in ("wire", "keys")}))
    checkpoint("TOYS", status="PASS", toys=12, comparisons=len(rows), cases=rows,
               source=pin(SOURCE), binary=pin(BINARY))


if __name__ == "__main__":
    environment(WORK / "cache")
    validate()
