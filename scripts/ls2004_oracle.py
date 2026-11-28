"""Independent finite key enumeration for the exact and relaxed completion calls."""
from itertools import combinations, permutations
from random import Random

from ft1578_runtime import pin
from ls2004_data import (TOYS, WORK, allowed_key, packet, projection, seed, support,
                         verify_result, write_sheet)


def case(number):
    rng = Random(seed(f"toy/{number}"))
    n, a, width = 6 + number % 2, 3, 2 + number % 2
    moved = sorted(rng.sample(range(n), width))
    row = list(range(n))
    for p, src in zip(moved, moved[1:] + moved[:1], strict=True):
        row[p] = src
    key = dict(q=rng.sample(range(n), n), separator_row=row, sites=[2, 4, 0])
    text = [[rng.randrange(a) for _ in range(length)] for length in (5, 6)]
    # Always include a separator in the known cells of each body.
    for line in text:
        line[1] = 2
    # Simulate the puzzle by tracking the position of each card.
    glyphs = []
    for line in text:
        positions = [key["q"].index(g) for g in range(n)]
        out = []
        for x in line:
            out.append(positions.index(key["sites"][x]))
            positions = [(p - 1) % n for p in positions]
            if x == 2:
                positions = [row.index(p) for p in positions]
        glyphs.append(out)
    if number % 3 == 1:
        glyphs[1][-1] = (glyphs[1][-1] + 1) % n
    if number % 3 == 2:
        glyphs[1][1] = (glyphs[1][1] + 1) % n
    other = sorted(set(moved[1:]) | {min(set(range(n)) - set(moved))})
    return packet(glyphs, text, n, a, width, 2 + number % 3), (moved, other)


def signature(key, data, glyphs):
    n, a = data["n"], data["a"]
    seen_glyphs = sorted({g for line in glyphs for g in line})
    seen_names = {a - 1, *(x for line in data["crib"] for x in line)}
    sites = key["sites"]
    equivalent_bank = (*[sites[x] for x in sorted(seen_names)],
                       *sorted(sites[x] for x in set(range(a)) - seen_names))
    return (tuple(key["q"].index(g) for g in seen_glyphs),
            tuple(key["separator_row"]), equivalent_bank)


def oracle(data, moved, whole):
    n, a = data["n"], data["a"]
    crib = data["crib"]
    glyphs = data["glyphs"] if whole else [g[:len(pre)] for g, pre in
                                            zip(data["glyphs"], crib, strict=True)]
    expected = set()
    for order in permutations(moved):
        if any(p == dst for p, dst in zip(moved, order, strict=True)):
            continue
        row = list(range(n))
        for p, dst in zip(moved, order, strict=True):
            row[p] = dst
        for remaining in combinations(range(2, n - 1), a - 1):
            if any(p + 1 in remaining for p in remaining):
                continue
            for sites in permutations(remaining):
                sites = [*sites, 0]
                # Compute required reset cards directly from the supplied
                # prefix actions and complete every permutation of unused cards.
                fixed = {}
                consistent = True
                for observed, pref in zip(glyphs, crib, strict=True):
                    labels = list(range(n))
                    for g, token in zip(observed[:len(pref)], pref, strict=True):
                        position = labels[sites[token]]
                        consistent &= fixed.setdefault(position, g) == g
                        labels = [labels[(dst + 1) % n]
                                  for dst in (row if token == a - 1 else range(n))]
                if not consistent or len(set(fixed.values())) != len(fixed):
                    continue
                free_sites = sorted(set(range(n)) - fixed.keys())
                remaining_cards = sorted(set(range(n)) - set(fixed.values()))
                for fill in permutations(remaining_cards):
                    q = [0] * n
                    for p, g in (*fixed.items(), *zip(free_sites, fill, strict=True)):
                        q[p] = g
                    key = dict(q=q, separator_row=row, sites=sites)
                    if whole and any(27 in line for line in projection(key, glyphs)):
                        continue
                    expected.add(signature(key, data, glyphs))
    return expected, glyphs


def validate(load):
    rows = []
    for number in range(TOYS):
        data, supports = case(number)
        for side, positions in enumerate(supports):
            folder = WORK / "oracle" / f"toy-{number:02}-{side}"
            wire = write_sheet(folder / "sheet.txt", data)
            record = dict(number=number, seed=seed(f"toy/{number}"), support=positions,
                          files=dict(sheet=pin(wire)))
            expected = {}
            for whole, mode in ((True, "oracle-full"), (False, "oracle-crib")):
                keys, trace = load(wire, "en", mode, [positions], folder)
                signatures, glyphs = oracle(data, positions, whole)
                found = set()
                for key in keys:
                    allowed_key(data, key, positions)
                    projected = projection(key, glyphs)
                    assert key["plaintext"] == projected
                    assert all(row[:len(pre)] == pre for row, pre in
                               zip(projected, data["crib"], strict=True))
                    found.add(signature(key, data, glyphs))
                assert found == signatures, (number, positions, mode, len(found), len(signatures))
                expected[mode] = len(signatures)
                record[mode] = len(signatures)
                record["files"][mode] = pin(trace)
            (result,), trace = load(wire, "en", "pilot", [positions], folder)
            assert bool(result.get("witness")) == bool(expected["oracle-crib"])
            assert (result["exact_status"] == "KEY_LIMIT") == bool(expected["oracle-full"])
            verify_result(data, result, "en")
            record["files"]["pilot"] = pin(trace)
            rows.append(record)
    assert any(r["oracle-full"] for r in rows)
    assert any(r["oracle-crib"] > r["oracle-full"] == 0 for r in rows)
    assert any(not r["oracle-crib"] for r in rows)
    return rows
