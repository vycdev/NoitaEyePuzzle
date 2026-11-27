"""Independent finite and known-key checks for the shared-row reader."""

from itertools import combinations, permutations, product
from random import Random
from time import process_time

from es1884_load import digest
from fm1577_common import decrypt, encrypt
from fs1883_sources import rng
from nr1897_score import checked_encode
from rs1899_run import ALPHABET, draw_key
from ss1901_clock import check, event, receipt
from ss1901_solver import Reader


def legal_moves(n):
    base = tuple(range(n))
    yield base
    for k in range(2, 5):
        for sites in combinations(base, k):
            for images in permutations(sites):
                if all(a != b for a, b in zip(sites, images, strict=True)):
                    row = list(base)
                    for dst, src in zip(sites, images, strict=True):
                        row[dst] = src
                    yield tuple(row)


def replay(packet, key):
    n, a, r = (packet[name] for name in ("n", "a", "groups"))
    q, moves, readers = (key[name] for name in ("reset", "moves", "readers"))
    assert sorted(q) == list(range(n)) and len(moves) == len(readers) == a
    assert len(set(readers)) == a and all(0 <= s < n and (s + 1) % n not in readers for s in readers)
    assert packet["readers"] is None or packet["readers"] == readers
    assert len(set(map(tuple, moves))) == r
    for x, row in enumerate(moves):
        assert sorted(row) == list(range(n)) and sum(i != j for i, j in enumerate(row)) <= 4
        assert all((row[s] + 1) % n != readers[x] for s in readers)
    plain = decrypt(packet["rows"], q, moves, readers)
    if plain is None or any(p != k for row, crib in zip(plain, packet["crib"], strict=True)
                           for p, k in zip(row, crib, strict=True) if k is not None):
        return None
    assert encrypt(plain, q, moves, readers) == packet["rows"]
    return plain


def signature(key):
    return tuple(key["reset"]), tuple(map(tuple, key["moves"])), tuple(key["readers"])


def brute_full_crib(packet, fixed):
    """Enumerate legal move tuples and every compatible reset using literal deck pulls."""
    n, a, r, sites = (packet[k] for k in ("n", "a", "groups", "readers"))
    all_moves = list(legal_moves(n))
    domains = [[row for row in ([tuple(fixed[x])] if fixed[x] is not None else all_moves)
                if all((row[s] + 1) % n != sites[x] for s in sites)] for x in range(a)]
    count = 0
    output = set()
    for rows in product(*domains):
        if len(set(rows)) != r:
            continue
        count += 1
        reset = {}
        for glyphs, letters in zip(packet["rows"], packet["crib"], strict=True):
            deck = list(range(n))
            for glyph, letter in zip(glyphs, letters, strict=True):
                pos = deck[sites[letter]]
                if reset.get(pos, glyph) != glyph:
                    break
                reset[pos] = glyph
                deck = [deck[(old + 1) % n] for old in rows[letter]]
            else:
                continue
            break
        else:
            named = set(reset.values())
            if len(named) == len(reset):
                missing = [s for s in range(n) if s not in reset]
                for suffix in permutations(sorted(set(range(n)) - named)):
                    q = reset | dict(zip(missing, suffix, strict=True))
                    output.add((tuple(q[s] for s in range(n)), rows, tuple(sites)))
    return output, count


def brute_partial(packet, fixed, reset, layouts):
    n, r = (packet[k] for k in ("n", "groups"))
    a = packet["a"]
    catalog = list(legal_moves(n))
    missing = [s for s, glyph in enumerate(reset) if glyph is None]
    count = 0
    output = set()
    for sites in layouts:
        domains = [[row for row in ([tuple(fixed[x])] if fixed[x] is not None else catalog)
                    if all((row[s] + 1) % n != sites[x] for s in sites)] for x in range(a)]
        for rows in product(*domains):
            if len(set(rows)) != r:
                continue
            count += 1
            for names in permutations(sorted(set(range(n)) - set(reset))):
                q = reset[:]
                for site, glyph in zip(missing, names, strict=True):
                    q[site] = glyph
                key = dict(reset=q, moves=list(map(list, rows)), readers=list(sites))
                if replay(packet, key) is not None:
                    output.add(signature(key))
    return output, count


def sat_keys(packet, fixed, reset=None, readers=None):
    solver = Reader(packet)
    solver.expand()
    facts = solver.key_facts(reset=reset, moves=fixed, readers=readers)
    for lit in facts:
        solver.f.add([lit])
    output = set()
    while solver.f.sat.solve():
        key = solver.key()
        assert replay(packet, key) is not None
        sig = signature(key)
        assert sig not in output
        output.add(sig)
        block = solver.key_facts(**key)
        solver.f.add([-lit for lit in block])
    solver.f.sat.delete()
    return output


def make_toy(n, r, sites, seed):
    gen = Random(seed)
    q = gen.sample(range(n), n)
    catalog = list(legal_moves(n))
    rows = [list(range(n))]
    for x in range(1, r):
        rows.append(list(gen.choice([row for row in catalog if list(row) not in rows and
                                     all((row[s] + 1) % n != sites[x] for s in sites)])))
    if len(sites) > r:
        rows.extend([rows[0]] * (len(sites) - r))
    plain = [[0, *gen.choices(range(len(sites)), k=9)], [0, *gen.choices(range(len(sites)), k=8)],
             gen.choices(range(len(sites)), k=11)]
    cipher = encrypt(plain, q, rows, sites)
    return dict(n=n, a=len(sites), groups=r, readers=sites, rows=cipher, crib=plain), q, rows


def stage1():
    event("stage1_start", build_awake_cap_seconds=3600)
    started = process_time()
    records = []
    cases = [(6, 2, [0, 2], 0), (6, 2, [0, 2, 4], 0), (7, 3, [1, 3, 5], 2),
             (8, 3, [0, 3, 6], 2), (9, 2, [0, 3, 6], 2), (10, 3, [0, 2, 7], 2)]
    # The three-letter six-card and nine-card cases tie different letters to a row.
    for idx, (n, groups, sites, fixed_count) in enumerate(cases):
        check(3600)
        packet, q, moves = make_toy(n, groups, sites, 190100 + idx)
        fixed = [move if x < fixed_count else None for x, move in enumerate(moves)]
        expected, examined = brute_full_crib(packet, fixed)
        found = sat_keys(packet, fixed)
        assert found == expected and signature(dict(reset=q, moves=moves, readers=sites)) in found
        records.append(dict(n=n, groups=groups, alphabet=len(sites), case="full crib",
                            supplied_rows=fixed_count, legal_schedules=examined, legal_keys=len(found),
                            complete_key_set_digest=digest(sorted(found))))
        if n in (6, 8, 10):
            packet["crib"] = [line[:1] + [None] * (len(line) - 1) for line in packet["crib"]]
            reset = [None if s in (1, 2) else glyph for s, glyph in enumerate(q)]
            packet["readers"] = None if n in (8, 10) else sites
            fixed = moves[:-1] + [None]
            layout_domains = ([sites] if packet["readers"] is not None else
                              [[*sites[:-1], s] for s in range(n) if
                               all((s - old) % n not in (0, 1, n-1) for old in sites[:-1])])
            expected, examined = brute_partial(packet, fixed, reset, layout_domains)
            found = sat_keys(packet, fixed, reset, sites[:-1] + [None])
            assert found == expected and signature(dict(reset=q, moves=moves, readers=sites)) in found
            records.append(dict(n=n, groups=groups, alphabet=len(sites), case="sparse crib",
                                readers_withheld=packet["readers"] is None, layouts=len(layout_domains),
                                supplied_rows=len(moves)-1, legal_schedules=examined, legal_keys=len(found),
                                complete_key_set_digest=digest(sorted(found))))
            impossible = reset[:]
            impossible[0] = impossible[-1]
            assert not sat_keys(packet, fixed, impossible, sites[:-1] + [None])
    check(3600)
    key, _, _ = draw_key("R4", "ss1901/v1/stage1/singleton")
    gen = rng("ss1901/v1/stage1/singleton/text")
    lengths = (98, 102, 117, 101, 136, 123, 118, 119, 113)
    plain = [gen.choices(range(len(ALPHABET)), k=n) for n in lengths]
    rows = checked_encode(plain, key, "shared-W4")
    packet = dict(n=83, a=len(ALPHABET), groups=4, readers=key[2], rows=rows,
                  crib=[[None] * len(row) for row in rows])
    known = dict(reset=key[0], moves=key[1], readers=key[2])
    model = Reader(packet)
    for unit in model.key_facts(**known):
        model.f.add([unit])
    topology = model.expand()
    assert model.f.sat.solve()
    decoded = model.key()
    assert signature(decoded) == signature(known)
    assert replay(packet, decoded) == plain
    singleton = dict(messages=len(plain), glyphs=sum(lengths), sha256=digest(rows),
                     topology=topology, telemetry=model.telemetry(), crib_letters=0)
    model.f.sat.delete()
    receipt("STAGE1", dict(toys=records, duplicate_name_negative_cases=sum(r["case"] == "sparse crib" for r in records), singleton=singleton,
                           own_process_cpu_s=process_time()-started))
    check(3600)
    event("stage1_complete", complete=True, exhaustive_toys=len(records), singleton_messages=len(plain))


if __name__ == "__main__":
    stage1()
