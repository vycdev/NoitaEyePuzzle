"""Synthetic-only exactness checks for the local card model."""
import random

from cl1479_model import L1249, W4, emit, pattern, transport
from cl1479_run import ROOT, OUT, WORK, batch, clock, one_child, pin, write

SEED = 14790020261119


def random_rows(rng, n, size, law=L1249, uniform=False):
    rows = []
    shapes = [0, 3, 4] if law == L1249 else [0, 2, 3, 4, 5]
    for _ in range(size):
        # 5 labels a 4-cycle, while 4 labels two disjoint swaps.
        shape = (rng.choices(shapes, weights=[1, n*(n-1)*(n-2)//3,
                   n*(n-1)*(n-2)*(n-3)//8])[0] if uniform else rng.choice(shapes))
        push = list(range(n))
        if shape:
            sites = rng.sample(range(n), min(shape, 4))
            if shape == 4:
                for a, b in (sites[:2], sites[2:]):
                    push[a], push[b] = b, a
            else:
                for a, b in zip(sites, sites[1:]+sites[:1]):
                    push[a] = b
        rows.append(push)
    return rows


def known_deck(n, rng):
    return rng.sample(range(n), n)


def independent_emit(plain, deck, readers, moves):
    # Follow physical positions; the model's replay updates a deck array.
    positions = [deck.index(g) for g in range(len(deck))]
    cipher = []
    for a in plain:
        cipher.append(positions.index(readers[a]))
        positions = [moves[a][(s+1) % len(deck)] for s in positions]
    return cipher


def randomized_relabelling(cipher, n, rng):
    names = known_deck(n, rng)
    return [names[x] for x in cipher]


def trial(plain, first, law, n, second=None):
    return dict(n=n, law=law, crib=plain, copies=[first] if second is None else [first, second],
                replay=True)


def distinct_inputs(rng):
    for i in range(10):
        n = 83
        length = 25 + i
        size = 8 + i % 5
        known = list(range(size)) + rng.choices(range(size), k=length-size)
        rng.shuffle(known)
        readers = rng.sample(range(n), size)
        moves = random_rows(rng, n, size)
        deck = known_deck(n, rng)
        outside = rng.choices(range(size), k=17) + [size, size+1]
        outside_readers = rng.sample(sorted(set(range(n))-set(readers)), 2)
        outside_moves = random_rows(rng, n, 2)
        all_r = readers+outside_readers
        all_moves = moves+outside_moves
        start = deck
        for a in outside:
            start = transport(start, all_moves[a])
        full = independent_emit(outside+known+outside, deck, all_r, all_moves)
        cipher = full[len(outside):len(outside)+length]
        assert cipher == emit(known, start, readers, moves)
        assert full == emit(outside+known+outside, deck, all_r, all_moves)
        both = randomized_relabelling(cipher, n, rng)
        yield f"full_{i}_one", trial(known, cipher, L1249, n)
        yield f"full_{i}_both", trial(known, cipher, L1249, n, both)


def stage0():
    clock("stage0_before", raw_eye_reads=0)
    rng = random.Random(SEED)
    build = one_child("oracle_compile", ["clang++", "-O3", "-std=c++17",
                      ROOT/"scripts/cl1479_oracle.cpp", "-o", WORK/"oracle"], 30)
    assert build.get("verdict") != "TIMEOUT"
    jobs = []
    queries = []
    for i in range(30):
        key_law = L1249 if i < 24 else W4
        known = [0, 1] + rng.choices(range(2), k=6+i%5)
        if i % 4 == 0:
            known = [0, 1, 0, 1] * 3
        deck, readers = known_deck(7, rng), rng.sample(range(7), 2)
        moves = random_rows(rng, 7, 2, key_law)
        glyphs = independent_emit(known, deck, readers, moves)
        assert glyphs == emit(known, deck, readers, moves)
        wrong = [0, 1] + rng.choices(range(2), k=len(known)-2)
        if wrong == list(pattern(known)):
            wrong[-1] = 1-wrong[-1]
        repeated = [0, 1, 0, 1, 0, 1] + [0]*(len(known)-6)
        if repeated == list(pattern(known)):
            repeated[-1] = 1-repeated[-1]
        for j, crib in enumerate([known, [0]*len(known), wrong, repeated]):
            for law in (L1249, W4):
                label = f"toy_{i}_{j}_{law}"
                cases = [crib, glyphs, int(law == W4)]
                queries.append(cases)
                jobs.append((label, trial(crib, glyphs, law, 7) | {"shortcuts": False}))
                # Exercise the actual primary checker including both shortcuts.
                if law == L1249:
                    queries.append(cases)
                    jobs.append((f"fast_{i}_{j}_{law}", trial(crib, glyphs, law, 7)))
    oracle_file = WORK / "oracle.txt"
    oracle_file.write_text(str(len(queries))+"\n"+"\n".join(
        " ".join(["".join(map(str, pattern(a))), "".join(map(str, pattern(b))), str(c)])
        for a, b, c in queries)+"\n")
    oracle = one_child("oracle", [WORK/"oracle", oracle_file], 45)
    assert len(oracle["queries"]) == len(jobs)
    expected = {label: "SAT" if got else "UNSAT"
                for (label, _), got in zip(jobs, oracle["queries"], strict=True)}
    both_yes = randomized_relabelling([0,1,2,0], 7, rng)
    jobs += [
        ("copy_same", trial([0,1,0,1], [0,1,2,0], L1249, 7, both_yes)),
        ("copy_mismatch", trial([0,1,0,1], [0,1,2,0], L1249, 7, [0,1,2,3])),
    ]
    jobs += list(distinct_inputs(rng))
    expected.update(copy_same="SAT", copy_mismatch="UNSAT")
    expected.update({label:"SAT" for label, _ in jobs if label.startswith("full_")})
    values = {}
    for label, result in batch(jobs, job_cap=35):
        values[label] = result | dict(expected=expected[label])
        if len(values) % 24 == 0:
            write(WORK/"stage0_progress.json", values)
    stats = {law: {v: sum(key.startswith("toy_") and key.endswith(law) and
                          row["verdict"] == v for key, row in values.items())
                   for v in ("SAT","UNSAT","TIMEOUT")} for law in (L1249,W4)}
    mismatch = [k for k, v in values.items() if v["verdict"] != v["expected"]]
    true_mismatch = [k for k, v in values.items() if k.startswith("toy_") and k.split("_")[2] == "0"
                     and (k.endswith(W4) or int(k.split("_")[1]) < 24)
                     and v["verdict"] != "SAT"]
    passed = not mismatch and not true_mismatch
    write(OUT/"STAGE0.json", dict(pass_gate=passed, seed=SEED, toys=30,
          L1249_planted_toys=24, W4_planted_toys=6,
          known_83=10, independent_replays=10, stats=stats, mismatch=mismatch,
          true_mismatch=true_mismatch, cases=values, oracle=oracle,
          checks=[pin("scripts/cl1479_model.py"),pin("scripts/cl1479_oracle.cpp"),
                  pin("scripts/cl1479_controls.py")]))
    clock("stage0_after", passed=passed, mismatch=mismatch, true_mismatch=true_mismatch,
          jobs=len(jobs))
