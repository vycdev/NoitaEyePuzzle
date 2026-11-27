"""Independent enumeration for the reset-conditioned W4 practice solver."""

from itertools import combinations, permutations, product
from random import Random
from time import process_time

from ft1578_runtime import awake
from rf1913_solver import Circuit, Deadline, new_solver


def rows(n):
    base = tuple(range(n))
    yield base
    for k in (2, 3, 4):
        for positions in combinations(range(n), k):
            for sources in permutations(positions):
                if any(p == s for p, s in zip(positions, sources, strict=True)):
                    continue
                changed = list(base)
                for p, s in zip(positions, sources, strict=True):
                    changed[p] = s
                yield tuple(changed)


def encode(text, reset, moves, n, sites):
    result = []
    for line in text:
        deck = tuple(reset)
        out = []
        for letter in line:
            out.append(deck[sites[letter]])
            deck = tuple(deck[(p + 1) % n] for p in moves[letter])
        result.append(out)
    return result


def brute(packet, fixed, catalogue):
    n, a, sites = (packet[k] for k in ("n", "a", "sites"))
    q = [-1] * n
    for p, g in fixed.items():
        q[p] = g
    vacancies = [p for p, g in enumerate(q) if g < 0]
    fixed_moves = dict(packet["moves"])
    options = [([tuple(fixed_moves[x])] if x in fixed_moves else catalogue) for x in range(a)]
    accepted = set()
    checked = 0
    for glyphs in permutations(sorted(set(range(n)) - set(q))):
        for p, glyph in zip(vacancies, glyphs, strict=True):
            q[p] = glyph
        for moves in product(*options):
            checked += 1
            good = True
            for emissions, crib in zip(packet["ciphertext"], packet["crib"], strict=True):
                deck = q
                for glyph, supplied in zip(emissions, crib, strict=True):
                    letter = next((x for x in range(a) if deck[sites[x]] == glyph), None)
                    if letter is None or (supplied is not None and supplied != letter):
                        good = False
                        break
                    deck = tuple(deck[(old + 1) % n] for old in moves[letter])
                if not good:
                    break
            if good:
                accepted.add((tuple(q), moves))
    return checked, accepted


def census(packet, resets, catalogue, bridge):
    checked, expected = brute(packet, resets, catalogue)
    found = set()
    limit = Deadline(process_time() + 35.0, awake() + 75.0)
    with new_solver() as solver:
        circuit = Circuit(packet, resets, solver, limit.check)
        circuit.install_crib()
        while True:
            status, key = circuit.solve((), limit.cpu, limit.wall, bridge)
            if status == "KEYLESS":
                break
            assert status == "KEY", status
            assert encode(key["plaintext"], key["q"], key["T"], packet["n"], packet["sites"]) == packet["ciphertext"]
            token = tuple(key["q"]), tuple(map(tuple, key["T"]))
            assert token not in found
            found.add(token)
            circuit.block(key)
    assert found == expected, (len(found), len(expected))
    return dict(cards=packet["n"], pinned_slots=len(resets), raw_trials=checked,
                legal_keys=len(found), lengths=list(map(len, packet["ciphertext"])))


def toys(bridge):
    rng = Random(191301)
    results = []
    for n in range(6, 13):
        sites = list(range(0, n, n // 3))[:3]
        catalogue = tuple(rows(n))
        for i, mode in enumerate(("full", "partial")):
            q = rng.sample(range(n), n)
            moves = [list(range(n)), list(rng.choice(catalogue)), list(rng.choice(catalogue))]
            if n == 6:
                # Two simultaneously flexible rows.
                fixed = [[0, moves[0]]]
            else:
                fixed = [[0, moves[0]], [2, moves[2]]]
            if i:
                prefix = [1, 0]
            else:
                prefix = [2, 1]
            text = [prefix + [rng.randrange(3) for _ in range(6)] for _ in range(3)]
            crib = [[x if rng.randrange(4) != 0 else None for x in line] for line in text]
            # Same encrypted prefix. Its known letter may come from either message.
            crib[0][0], crib[1][0] = text[0][0], None
            packet = dict(n=n, a=3, sites=sites, ciphertext=encode(text, q, moves, n, sites),
                          crib=crib, moves=fixed, names=[])
            resets = dict(enumerate(q))
            if mode == "partial":
                for p in rng.sample(range(n), 2 if n == 6 else 3):
                    del resets[p]
            if n == 6 and mode == "partial":
                # Exercise assumption-based cubes on the same CNF.
                p = min(set(range(n)) - resets.keys())
                limit = Deadline(process_time() + 35.0, awake() + 75.0)
                with new_solver() as solver:
                    circuit = Circuit(packet, resets, solver, limit.check)
                    circuit.install_crib()
                    possible = set()
                    for g, lit in circuit.reset.forward[p].items():
                        status, key = circuit.solve((lit,), limit.cpu, limit.wall, bridge)
                        assert status in ("KEY", "KEYLESS"), status
                        if key is not None:
                            assert key["q"][p] == g
                            possible.add(g)
                    assert possible == {reset[p] for reset, _ in brute(packet, resets, catalogue)[1]}
            results.append(census(packet, resets, catalogue, bridge) | dict(arm=mode))
            if n in (6, 12):
                # Make two equal encrypted prefixes disagree on the letter.
                wrong = [line[:] for line in crib]
                wrong[1][0] = (wrong[0][0] + 1) % 3
                result = census(packet | {"crib": wrong}, resets, catalogue, bridge)
                assert result["legal_keys"] == 0
                results.append(result | dict(arm=mode + "-keyless"))
    assert all(row["legal_keys"] > 0 for row in results if "keyless" not in row["arm"])
    return results
