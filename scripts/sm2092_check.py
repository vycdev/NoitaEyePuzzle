"""Compare each toy omission window and score with exhaustive physical replay."""

from collections import Counter
from itertools import combinations, permutations, pairwise
from random import Random

from sm2092_run import NO_SCORE, build_solver, invert, native, setup, wire
from sm2092_runtime import PROGRAM, WORK, begin, check, checkpoint, pin, read
from tr2087_checks import toy_move
from tr2087_model import bank_legal, physical_paths, reference


def four_card_moves(n):
    for sites in combinations(range(n), 4):
        for dest in permutations(sites):
            if any(a == b for a, b in zip(sites, dest, strict=True)):
                continue
            push = list(range(n))
            for a, b in zip(sites, dest, strict=True):
                push[a] = b
            yield push


def encode(deck, source, space, extra, pull1, pull2):
    result = []
    n = len(deck)
    for body in source:
        row, cards = [], deck[:]
        for p in body:
            row.append(cards[p])
            pull = pull1 if p == space else pull2 if p == extra else range(n)
            cards = [cards[(q + 1) % n] for q in pull]
        result.append(row)
    return result


def grammar(body, space, word):
    return sum(a == b == space for a, b in pairwise(body)) + sum(
        space not in body[i:i + word + 1] for i in range(len(body) - word))


def toy_case(index, rng, end):
    n = (10, 11, 12)[index % 3]
    space, extra = 0, 3
    wanted = (space, extra, 6, 8)
    deck = rng.sample(range(n), n)
    pull1 = toy_move(rng, n, 4, space, wanted)
    pull2 = toy_move(rng, n, 4, extra, wanted)
    identity = list(range(n))
    source = [
        [space, 6, extra, *rng.choices(wanted, k=12), space],
        [6, space, 8, 6, space, 8],
        [extra, 8, 6, space, *rng.choices(wanted, k=8)],
    ]
    glyphs = encode(deck, source, space, extra, pull1, pull2)
    packet = dict(seed=index, deck=deck, space_pull=pull1, glyphs=glyphs, space=space, extra=extra)
    moves = list(four_card_moves(n))
    data = wire(packet, "A", 120, end, n=n, readers=len(wanted)) + "".join(
        " ".join(map(str, row)) + "\n" for row in moves)
    cave = WORK / "toys"
    output, timer = native([str(PROGRAM)], data, cave, f"toy-{index:02d}", end)
    residual, bank, *remaining = output.read_text().splitlines()
    *comparisons, cpu = remaining
    assert cpu.startswith("cpu ")
    assert len(comparisons) == len(moves)
    bank = tuple(map(int, bank.split()[1:]))
    shadow = physical_paths(glyphs, deck, space, pull1, -1, identity)
    assert extra not in shadow[1]
    prefixes, offsets = Counter(), []
    for path in shadow:
        offset = path.index(extra) + 1 if extra in path else len(path)
        offsets.append(offset)
        prefixes.update(path[:offset])
    required = set(prefixes) | {space, extra}
    assert required <= set(wanted)
    shadow_count = Counter(p for path in shadow for p in path)
    blocked_space = pull1.index((space - 1) % n)
    raw_banks = [row for row in combinations(range(n), len(wanted))
                 if {space, extra} <= set(row) and blocked_space not in row
                 and all((p + 1) % n not in row for p in row)]
    exact_banks = [[row for row in raw_banks if key not in row] for key in range(n)]

    def weighted(row):
        return sum(shadow_count[p] + 4096 * (p in required) for p in row)

    assert bank in raw_banks and weighted(bank) == max(map(weighted, raw_banks))
    score, _, _ = reference(glyphs, deck, space, pull1, -1, identity, len(wanted), brute=True)
    _, shadow_score, residual_cells, early_cells, windows, prefix_size, clean = residual.split()
    assert int(shadow_score) == score and int(windows) == 2 and int(clean) == 1
    assert int(prefix_size) == len(required)
    contradictions = early_contradictions = 0
    for path, offset in zip(shadow, offsets, strict=True):
        age = -1
        stop = False
        for t, site in enumerate(path):
            bad = (site not in bank) or (age == 0 if site == space else age >= 20)
            age = 0 if site == space else max(age, 0) + 1
            contradictions += bad
            if offset <= t < offset + 28 and not stop:
                early_contradictions += bad
                stop = site == extra
    assert int(residual_cells) == contradictions
    assert int(early_cells) == early_contradictions
    zero = []
    for push, line in zip(moves, comparisons, strict=True):
        check(end)
        kind, value, *sites = line.split()
        assert kind == "audit"
        observed = [[]]
        for site in map(int, sites):
            if site == -1:
                observed.append([])
            else:
                observed[-1].append(site)
        expected = physical_paths(glyphs, deck, space, pull1, extra, invert(push))
        assert observed == [expected[i][offset:] for i, offset in enumerate(offsets)] + [[]]
        banks = exact_banks[push[(extra - 1) % n]]
        counts = Counter(p for path in expected for p in path)
        brute = (counts.total() - max(sum(counts[p] for p in row) for row in banks)
                 + sum(grammar(path, space, 20) for path in expected)) if banks else NO_SCORE
        assert int(value) == brute
        if brute == 0:
            zero.append(push)
    planted = invert(pull2)
    assert physical_paths(glyphs, deck, space, pull1, extra, pull2) == source
    assert bank_legal(wanted, n, space, pull1, extra, pull2)
    # A few deliberately repeated spaces exercise the grammar term. Score-zero
    # status is checked on all legal toy completions including those plants.
    assert (planted in zero) == (sum(grammar(path, space, 20) for path in source) == 0)
    return dict(n=n, comparisons=len(comparisons), exact_zero_keys=len(zero), absent_second_bodies=1,
                overlap=sum(p != a and p != b for p, (a, b) in enumerate(zip(pull1, pull2, strict=True))),
                files=timer, cpu_s=timer["cpu_s"])


def run(end):
    build = build_solver(end)
    rng = Random(209200)
    rows = [toy_case(i, rng, end) for i in range(24)]
    assert sum(row["overlap"] > 0 for row in rows) >= 15
    checkpoint("TOYS", status="PASS", solver=build, rows=rows, cases=len(rows),
               comparisons=sum(row["comparisons"] for row in rows),
               overlap_cases=sum(row["overlap"] > 0 for row in rows),
               absent_body_cases=sum(row["absent_second_bodies"] for row in rows))


if __name__ == "__main__":
    setup()
    run(begin("TOYS"))
