"""Independent finite checks for guarded W4 glyphs and whole-message replay."""
from itertools import combinations, permutations, product
from random import Random
from time import process_time

from ew1864_reader import (certify, constraints, eligible, fixed_witness, hitting_sets, masked_root,
                           neighbours, open_root, query)
from ew1864_runtime import WORK
from ft1578_runtime import awake, read
from fm1577_common import encrypt


def width_rows(n):
    yield list(range(n))
    for size in (2, 3, 4):
        for sites in combinations(range(n), size):
            for images in permutations(sites):
                if any(a == b for a, b in zip(sites, images, strict=True)):
                    continue
                row = list(range(n))
                for a, b in zip(sites, images, strict=True):
                    row[a] = b
                yield row


def corrupt(packet, count, seed):
    rng = Random(seed)
    cipher = [row.copy() for row in packet["ciphertext"]]
    positions = [(m, i) for m, row in enumerate(cipher) for i in range(1, len(row))]
    changes = []
    for m, i in sorted(rng.sample(positions, count)):
        original = cipher[m][i]
        cipher[m][i] = rng.choice(neighbours(packet["n"], original))
        changes.append([m, i, cipher[m][i], original])
    return packet | {"ciphertext": cipher}, changes


def literal(packet):
    """Enumerate every allowed reset, move and concealed letter."""
    n, sites = packet["n"], packet["sites"]
    names = dict(packet["names"])
    missing = sorted(set(range(n)) - set(names))
    unused = sorted(set(range(n)) - set(names.values()))
    fixed = dict(packet["moves"])
    choices = [[row] if (row := fixed.get(x)) is not None else list(width_rows(n))
               for x in range(len(sites))]
    target = packet["ciphertext"]
    best, keys = 4, []
    for trailing in permutations(unused):
        reset = sorted(list(names.items()) + list(zip(missing, trailing, strict=True)))
        q = [g for _, g in reset]
        for rows in product(*choices):
            winners = []
            total = 0
            for plaintext, observed in zip(packet["crib"], target, strict=True):
                possible = []
                for body in product(*([x] if x is not None else range(len(sites)) for x in plaintext)):
                    deck = q
                    cost = 0
                    for i, (letter, wanted) in enumerate(zip(body, observed, strict=True)):
                        emitted = deck[sites[letter]]
                        if emitted != wanted:
                            d = sum((emitted // div) % 5 != (wanted // div) % 5 for div in (25, 5, 1))
                            if not i or d != 1:
                                break
                            cost += 1
                            if cost + total > min(best, 3):
                                break
                        deck = [deck[(old + 1) % n] for old in rows[letter]]
                    else:
                        possible.append((cost, list(body)))
                if not possible:
                    break
                minimum = min(cost for cost, _ in possible)
                winners.append([body for cost, body in possible if cost == minimum])
                total += minimum
            else:
                if total < best:
                    best, keys = total, []
                if total == best:
                    keys.extend(dict(T=list(rows), q=q, plaintext=list(text)) for text in product(*winners))
    return best, keys


def check(assets, model, seed, baseline_packet, baseline_key):
    from ew1864_runtime import ROOT

    spec = read(ROOT / model["source"])
    assert all(neighbours(83, row["label"]) and len(neighbours(83, row["label"])) == row["undetectable"]
               for row in spec["labels"])
    assert sum(len(neighbours(83, g)) for g in range(83)) == spec["total_inside"] == 830
    assert not any(g in neighbours(83, g) for g in range(83))
    rng = Random(seed)
    timer, library = (assets / name for name in ("deadline.dylib", "ew1864_root.dylib"))
    receipts = []
    for trial in range(40):
        n = 6 + trial % 5
        fixed = list(range(n))
        population = list(width_rows(n))
        rows = [fixed, rng.choice(population)]
        sites = [0, 3]
        q = rng.sample(range(n), n)
        text = [[rng.randrange(2) for _ in range(4 + trial % 3)] for _ in range(2)]
        observed = encrypt(text, q, rows, sites)
        hidden = [line[:-1] + [None] if trial % 3 != 0 else line[:] for line in text]
        names = [[slot, q[slot]] for slot in rng.sample(range(n), n - 2 if trial % 3 == 0 else n)]
        packet = dict(n=n, a=2, sites=sites, names=sorted(names), moves=[[0, fixed]],
                      ciphertext=observed, crib=hidden, lm="-", source_model="-")
        planted = trial % 4
        packet, changes = corrupt(packet, planted, rng.randrange(1 << 64))
        truth, keys = literal(packet)
        cores = constraints(packet)
        found = []
        for k in range(4):
            hit = hitting_sets(cores, k)
            if not hit:
                assert k < truth
                continue
            mask = eligible(hit, k)
            # Alternate between independent universal bounds and the patched native root.
            root = (masked_root(packet, WORK / "tmp/ew1864_toy.root", library, mask, 6)
                    if trial % 2 else open_root(packet))
            assert root
            result, key = query(packet, root, mask, k, cores, process_time() + 12, awake() + 20, timer)
            assert result == (k >= truth), (trial, k, result, truth, changes)
            if result:
                assert key in keys and len(certify(packet, key)["changes"]) == truth
                found.append(key)
                witness, second = query(packet, root, mask, k, cores,
                                        process_time() + 12, awake() + 20, timer, exclude=key)
                distinct_keys = any((other["q"], other["T"]) != (key["q"], key["T"]) for other in keys)
                assert witness == distinct_keys, (trial, len(keys), witness)
                if second:
                    assert second in keys and second != key
                break
        receipts.append(dict(toy=trial, cards=n, planted=planted, brute_minimum=truth,
                             legal_witnesses=len(keys), checked=bool(found), changes=changes))
    assert sum(row["legal_witnesses"] > 1 for row in receipts) >= 3
    recovered = fixed_witness(baseline_packet, baseline_key["T"], frozenset(), 0, process_time() + 12)
    assert recovered
    clean = certify(baseline_packet, recovered)
    assert clean["changes"] == [] and clean["messages"] == 9 and clean["letters"] == 1027
    return dict(toys=receipts, neighbour_edges=830, clean={k: clean[k] for k in ("changes", "messages", "letters")},
                several_legal=sum(row["legal_witnesses"] > 1 for row in receipts))
