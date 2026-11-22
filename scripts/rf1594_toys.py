"""Check rotation orbits and return-window projections on frozen W4 toys."""
from itertools import permutations, product
from random import Random

from fm1577_common import awake, encrypt
from fr1587_free import TOY_SEED
from lf1591_paths import return_path_pool
from lf1591_remedies import rotate_key
from lf1591_toys import keys
from rf1594_domains import anchor_letter, canonical, project, r0, r1, survives, windows_by_pair
from wr1580_toys import brute


def rotate(signature, shift):
    readers, q, rows = signature
    moved = rotate_key(dict(readers=readers, q=q, T=rows), shift)
    return tuple(moved["readers"]), tuple(moved["q"]), tuple(map(tuple, moved["T"]))


def window_oracle(n, moves, groups, pair):
    """Brute-force positive and negative local glyph comparisons independently."""
    left, right = pair
    candidates = [0] if left == right else range(1, n)
    allowed = []
    for offset in candidates:
        readers = [0, 0]
        readers[left] = 0
        readers[right if left != right else 1-left] = offset if left != right else 1
        other_sites = (readers,) if left != right else (
            (0, other) if left == 0 else (other, 0) for other in range(1, n))
        for sites in other_sites:
            found = False
            for rows in product(moves, repeat=2):
                if all(matches_window(n, sites, rows, letters, pattern)
                       for letters, pattern in groups[pair]):
                    found = True
                    break
            if found:
                allowed.append(offset)
                break
    return allowed


def matches_window(n, sites, rows, letters, pattern):
    deck = tuple(range(n))
    named = {}
    taken = set()
    for index, (letter, glyph) in enumerate(zip(letters, pattern, strict=True)):
        initial = deck[sites[letter]]
        if glyph in named:
            if named[glyph] != initial:
                return False
        else:
            if initial in taken:
                return False
            taken.add(initial)
            named[glyph] = initial
        if index+1 < len(letters):
            deck = tuple(deck[source] for source in rows[letter][1])
    return True


def toys(solver_factory):
    rng = Random(TOY_SEED)
    results = []
    for n in (5, 6, 7):
        readers = list(permutations(range(n), 2))
        moves = [(row, tuple((old+1) % n for old in row))
                 for row in permutations(range(n))
                 if sum(dest != old for dest, old in enumerate(row)) <= 4]
        q = rng.sample(range(n), n)
        rows = [list(range(n)), list(rng.choice(moves)[0])]
        text = [[rng.randrange(2) for _ in range(2*n+2)] for _ in range(4)]
        planted = dict(q=q, T=rows, readers=rng.choice(readers), plaintext=text)
        plant = dict(n=n, a=2, names=[], moves=[], crib=text, sites=None, lm="-",
                     source_model="-", ciphertext=encrypt(text, q, rows, planted["readers"]))
        trials = [("plant", plant)]
        if n == 5:
            a, b = next((i, j) for i in range(len(text)) for j in range(i) if text[i][0] == text[j][0])
            conflict = [body[:] for body in plant["ciphertext"]]
            assert conflict[a][0] == conflict[b][0]
            conflict[a][0] = (conflict[a][0]+1) % n
            trials.append(("conflict", plant | {"ciphertext": conflict}))
        for label, packet in trials:
            started = awake()
            expected = {(sites, reset, moves_for_key) for sites, keys_for_layout in
                        zip(readers, brute(n, readers, text, packet["ciphertext"], moves), strict=True)
                        for reset, moves_for_key in keys_for_layout}
            anchor = anchor_letter(packet)
            pinned = keys(solver_factory, return_path_pool, packet, lambda _, pool: r0(pool, packet))
            assert all(reader[anchor] == 0 for reader, _, _ in pinned)
            expanded = {rotate(key, shift) for key in pinned for shift in range(n)}
            assert expanded == expected and len(expanded) == n*len(pinned)
            table = project(packet)
            groups = windows_by_pair(packet)
            for row in table["pairs"]:
                pair = tuple(row["letters"])
                if pair in groups:
                    assert row["allowed"] == window_oracle(n, moves, groups, pair), row
            for reader, _, _ in pinned:
                survives(table, reader)
            if label == "plant":
                survives(table, canonical(packet, planted)["readers"])

            def apply_both(_, pool):
                r0(pool, packet)
                r1(pool, packet, table)

            assert keys(solver_factory, return_path_pool, packet, apply_both) == pinned
            results.append(dict(cards=n, label=label, anchor=anchor, full=len(expected),
                                pinned=len(pinned), expanded=len(expanded), windows=table["windows"],
                                pairs=table["pairs"], domains=table["domains"],
                                exact_pair_offset_oracle=True, elapsed=awake()-started))
    assert [row["full"] for row in results] == [50, 0, 72, 105]
    return dict(status="PASS", seed=TOY_SEED, trials=results)
