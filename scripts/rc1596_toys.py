"""Exhaust the step 1594 toys and audit the projection and every core."""
from itertools import permutations
from random import Random

from fm1577_common import awake, encrypt
from fr1587_free import TOY_SEED
from rc1596_loop import reader_search
from rf1594_domains import anchor_letter
from wr1580_toys import brute


def toys(deadline):
    rng = Random(TOY_SEED)
    results = []
    for n in (5, 6, 7, 5):
        readers = list(permutations(range(n), 2))
        moves = [(row, tuple((old+1) % n for old in row))
                 for row in permutations(range(n))
                 if sum(dest != old for dest, old in enumerate(row)) <= 4]
        if len(results) == 4:
            # Extra control exercises nonempty cores even if a frozen toy admits
            # every reader map. Equal adjacent emissions fix one offset here.
            identity = list(range(n))
            text = [[0, 1], [0], [1]]
            q, rows, sites = identity, [identity, identity], (0, n-1)
            plant = dict(n=n, a=2, names=[], moves=list(enumerate(rows)), crib=text,
                         sites=None, lm="-", source_model="-",
                         ciphertext=encrypt(text, q, rows, sites))
            trials = [("known-identity-rows", plant)]
            moves = moves[:1]
        else:
            q = rng.sample(range(n), n)
            rows = [list(range(n)), list(rng.choice(moves)[0])]
            text = [[rng.randrange(2) for _ in range(2*n+2)] for _ in range(4)]
            plant = dict(n=n, a=2, names=[], moves=[], crib=text, sites=None, lm="-",
                         source_model="-", ciphertext=encrypt(text, q, rows, rng.choice(readers)))
            trials = [("plant", plant)]
        if not results:
            a, b = next((i, j) for i in range(len(text)) for j in range(i) if text[i][0] == text[j][0])
            conflict = [body[:] for body in plant["ciphertext"]]
            assert conflict[a][0] == conflict[b][0]
            conflict[a][0] = (conflict[a][0]+1) % n
            trials.append(("conflict", plant | {"ciphertext": conflict}))
        for label, packet in trials:
            started = awake()
            by_map = brute(n, readers, text, packet["ciphertext"], moves)
            expected = {sites for sites, keys in zip(readers, by_map, strict=True) if keys}
            outcome = reader_search(packet, awake(), deadline, lambda _: None, enumerate_maps=True)
            assert outcome["status"] in {"EXHAUSTED", "UNSAT_ROOT", "UNSAT_FREE"}, outcome["status"]
            assert outcome["pending_unresolved"] == 0
            anchor = anchor_letter(packet)
            pinned = {tuple(key["readers"]) for key in outcome["certificates"]}
            assert pinned == {sites for sites in expected if sites[anchor] == 0}
            expanded = {tuple((site+shift) % n for site in sites) for sites in pinned for shift in range(n)}
            assert expanded == expected and n*len(pinned) == len(expected)
            for core in outcome["learned_cores"]:
                for choices in (core["raw"], core["learned"]):
                    assert not any(sites[anchor] == 0 and all(sites[x] == y for x, y in choices)
                                   for sites in expected), (n, core)
            if label == "known-identity-rows":
                assert any(core["learned"] for core in outcome["learned_cores"])
            results.append(dict(cards=n, label=label, anchor=anchor,
                                brute_force_row_pairs=len(readers)*len(moves)**2,
                                brute_force_keys=sum(map(len, by_map)), brute_force_maps=sorted(expected),
                                pinned_maps=sorted(pinned), expanded_maps=sorted(expanded),
                                checked_cores=outcome["learned_cores"], proposals=outcome["proposals"],
                                exhausted=outcome["status"], elapsed_awake_seconds=awake()-started))
    assert [row["brute_force_keys"] for row in results[:4]] == [50, 0, 72, 105]
    return dict(status="PASS", seed=TOY_SEED, trials=results)
