"""Compare the ordered W6 reader with literal small-deck permutations."""

from itertools import permutations, product
from random import Random
from time import process_time

from p61851_solver import search


def literal(text, reset, sites, rows):
    deck = reset[:]
    answer = []
    for row in text:
        answer.append(deck[sites[row]])
        deck = deck[1:] + deck[:1]
        deck = [deck[source] for source in rows[row]]
    return answer


def finite_checks():
    rng = Random(18510001)
    menus = {}
    results = []
    before = process_time()
    for n in range(6, 11):
        menus[n] = [row for row in permutations(range(n))
                    if sum(site != src for site, src in enumerate(row)) <= 6]
        for case in range(7):
            reset = rng.sample(range(n), n)
            sites = rng.sample(range(n), 3)
            zero = list(range(n))
            unknown = [1, 2] if case in (1, 4) else [1]
            rows = [zero, rng.choice(menus[n]), rng.choice(menus[n])]
            texts = [[i] * (2 if n == 6 and case == 0 else 3 * n) for i in unknown]
            if case != 0:
                texts += [[rng.randrange(3) for _ in range(n * 2)] for _ in range(3)]
            ciphertext = [literal(text, reset, sites, rows) for text in texts]
            if case == 6:
                ciphertext[0][0] = (ciphertext[0][0] + 1) % n
            options = []
            for i, row in enumerate(unknown):
                options.append([move for move in menus[n]
                                if literal(texts[i], reset, sites, {row: move}) == ciphertext[i]])
            expected = set()
            for choices in product(*options):
                table = dict(enumerate(rows)) | dict(zip(unknown, choices, strict=True))
                if all(literal(text, reset, sites, table) == glyphs
                       for text, glyphs in zip(texts, ciphertext, strict=True)):
                    expected.add(tuple(choices))

            packet = dict(n=n, a=3, sites=sites, crib=texts, ciphertext=ciphertext,
                          moves=[(i, row) for i, row in enumerate(rows) if i not in unknown])
            obtained = []

            def capture(solution):
                table = dict(solution)
                obtained.append(tuple(tuple(table[row]) for row in unknown))

            result = search(packet, reset, unknown, process_time() + 12, lambda _: None, emit=capture)
            assert result["status"] in ("ENUMERATED", "KEYLESS"), (n, case, result)
            assert len(obtained) == len(expected) and set(obtained) == expected, (n, case, result)
            results.append(dict(cards=n, case=case, unknown=unknown, legal_row_permutations=len(menus[n]),
                                candidate_products=[len(group) for group in options], exact_keys=len(expected)))
    multiple = sum(case["exact_keys"] > 1 for case in results)
    assert multiple and any(not case["exact_keys"] for case in results)
    return dict(cases=results, exact_sets=len(results), multi_key_cases=multiple,
                cpu_seconds=round(process_time() - before, 6), seed=18510001)
