"""Compare exact DEFERROW projections to a literal independent key enumeration."""
from itertools import combinations, permutations, product
from math import prod
from pathlib import Path
from random import Random

from fm1577_common import encrypt, legal
from nj1606_common import replay
from dr43_1747_filter import member, signature, solve
import dr43_1747_runtime as rt

SEED = 174700779


def literal_rows(n, readers, letter):
    found = [row for row in permutations(range(n))
             if legal(row, letter, readers, "L1249", n)]
    assert len(found) == len({signature(row) for row in found})
    return found


def independent(packet, reset, fixed, opened, catalogue, free_slots):
    n, readers, crib, ciphertext = (packet[k] for k in ("n", "sites", "crib", "ciphertext"))
    letter_of = {site: x for x, site in enumerate(readers)}
    identity = list(range(n))
    key_count, enumerated = 0, 0
    supported = {x: set() for x in opened}
    groups = [catalogue[x] for x in opened]
    for labels in permutations(reset[slot] for slot in free_slots):
        q = reset[:]
        for slot, label in zip(free_slots, labels, strict=True):
            q[slot] = label
        for rows in product(*groups):
            enumerated += 1
            moves = fixed[:]
            for x, row in zip(opened, rows, strict=True):
                moves[x] = row
            success = True
            for known, glyphs in zip(crib, ciphertext, strict=True):
                deck = q[:]
                for x, glyph in zip(known, glyphs, strict=True):
                    observed = letter_of.get(deck.index(glyph))
                    if observed is None or (x is not None and observed != x):
                        success = False
                        break
                    row = moves[observed]
                    if row == identity:
                        deck = deck[1:] + deck[:1]
                    else:
                        deck = [deck[(src+1) % n] for src in row]
                if not success:
                    break
            if success:
                key_count += 1
                for x, row in zip(opened, rows, strict=True):
                    supported[x].add(signature(row))
    assert enumerated == (1 if not free_slots else 2) * prod(map(len, groups))
    return key_count, supported, enumerated


def check(destination):
    rng = Random(SEED)
    directory = rt.WORK / "exactness"
    directory.mkdir(exist_ok=True)
    rows, cache = [], {}
    for trial in range(60):
        n = 7 + trial % 3
        sites = list(range(n-1))
        if n not in cache:
            cache[n] = [literal_rows(n, sites, x) for x in range(n-1)]
        catalogue = cache[n]
        q = rng.sample(range(n), n)
        opened = sorted(rng.sample(range(1, n-1), 2 if trial % 5 < 3 else 3))
        planted = [list(rng.choice(bank)) for bank in catalogue]
        # Mix shallow ambiguous cases with dense supplied and withheld evidence.
        lengths = (2, 3) if trial % 6 == 0 else (rng.randrange(3, 10), rng.randrange(4, 9))
        text = [[rng.randrange(n-1) for _ in range(length)] for length in lengths]
        ciphertext = encrypt(text, q, planted, sites)
        crib = []
        for body in text:
            cut = rng.randrange(1, len(body)+1)
            crib.append(body[:cut] + [None]*(len(body)-cut))
        if trial % 7 == 0:
            # The corrupted read disagrees with the fully pinned starting deck.
            crib[0][0] = (text[0][0]+1) % (n-1)
        free_slots = sorted(rng.sample(range(n), 2)) if trial % 4 == 1 else []
        names = [[i, glyph] for i, glyph in enumerate(q) if i not in free_slots]
        packet = dict(n=n, a=n-1, sites=sites, moves=[[0, planted[0]]], names=names,
                      crib=crib, ciphertext=ciphertext)
        truth, expected, visited = independent(packet, q, planted, opened, catalogue, free_slots)
        incumbent = dict(q=q[:], T=[row[:] for row in planted])
        if free_slots:
            i, j = free_slots
            incumbent["q"][i], incumbent["q"][j] = incumbent["q"][j], incumbent["q"][i]
        for x in opened:
            incumbent["T"][x] = list(rng.choice(catalogue[x]))
        output = solve(packet, incumbent, opened, directory / f"toy-{trial}.json",
                       cpu=25, awake=30, mode=1)
        assert output["status"] in ("EMPTY", "COMPLETE"), (trial, output)
        assert output["keys"] == truth, (trial, output, truth)
        assert all(set(output["exact"][x]) == expected[x] for x in opened), (trial, output)
        assert output["initial"] == {x: len(catalogue[x]) for x in opened}
        root = output["full"]["domains"]
        assert all(member(root[x], value) for x in opened for value in expected[x])
        rows.append(dict(trial=trial, cards=n, opened=opened, key_trials=visited,
                         compatible_keys=truth, shared_reset_free_slots=free_slots,
                         initial=output["initial"], filtered={x: root[x]["count"] for x in opened},
                         projected={x: len(expected[x]) for x in opened}, cpu_s=output["native_cpu_s"]))
    pk = rt.read(rt.WORK / "packets/stage0-known.json")
    key = rt.read(rt.WORK / "evaluator/stage0-known.json")
    assert replay(pk, key, "L1249")["reverse"]
    control = []
    # All reset names remain free. Corrupt the incumbent hints with three swaps.
    hint = key["q"][:]
    for i, j in combinations((0, 12, 25), 2):
        hint[i], hint[j] = hint[j], hint[i]
    for k in (2, 4, 6):
        opened = [2, 5, 8, 13, 19, 24][:k]
        output = solve(pk, dict(q=hint, T=key["T"]), opened, directory / f"fresh-{k}.json",
                       cpu=90, awake=105, mode=2)
        assert output["status"] == "OPEN", (k, output)
        kept = output["full"]["domains"]
        assert all(member(kept[x], signature(key["T"][x])) for x in opened), (k, output)
        control.append(dict(k=k, initial=output["initial"], post_filter={x: kept[x]["count"] for x in opened},
                            planted_eliminations=0, sweeps=output["sweeps"],
                            cpu_s=output["native_cpu_s"], artifacts=kept))
    assert sum(row["compatible_keys"] > 1 for row in rows) >= 5
    assert any(row["compatible_keys"] == 0 for row in rows)
    rt.write(Path(destination), dict(status="PASS", seed=SEED, trials=len(rows),
             complete_tuple_trials=sum(row["key_trials"] for row in rows),
             multiple_key_cases=sum(row["compatible_keys"] > 1 for row in rows),
             keyless_cases=sum(row["compatible_keys"] == 0 for row in rows),
             exact_cases=rows, fresh_43=control))
