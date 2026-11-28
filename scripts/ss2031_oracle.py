"""Independent complete toy enumeration for step 2031."""

from collections import Counter
from itertools import combinations, permutations
from random import Random
from time import process_time

from ss2031_model import PuzzleSAT


def literal_encode(text, deck, move, bank):
    cipher = []
    for body in text:
        physical = list(deck)
        result = []
        for letter in body:
            result.append(physical[bank[letter]])
            shift = physical[1:] + physical[:1]
            physical = [shift[p] for p in move] if letter == len(bank) - 1 else shift
        cipher.append(result)
    return cipher


def legal_banks(n, size, move):
    banks = {}
    for occupied in combinations(range(n), size):
        if any((p + 1) % n in occupied for p in occupied):
            continue
        for separator in occupied:
            if all((move[p] + 1) % n != separator for p in occupied):
                banks.setdefault(separator, []).append(frozenset(occupied))
    return banks


def toy(seed, index):
    rng = Random(seed + index)
    n = 5 + index % 3
    size = 3 if n == 7 and index % 2 == 0 else 2
    while True:
        move = rng.sample(range(n), n)
        if move == list(range(n)):
            continue
        allowed = legal_banks(n, size, move)
        if not allowed:
            continue
        space = rng.choice(sorted(allowed))
        occupied = rng.choice(allowed[space])
        bank = sorted(occupied - {space}) + [space]
        break
    deck = rng.sample(range(n), n)
    prefix = [rng.randrange(size) for _ in range(1 + index % 3)]
    window = [size - 1, *[rng.randrange(size) for _ in range(2 + index % 3)]]
    left, right = 4 + index % 3, 5 + index % 3
    a = prefix + [0] + [rng.randrange(size) for _ in range(left - len(prefix) - 1)]
    b = prefix + [1] + [rng.randrange(size) for _ in range(right - len(prefix) - 1)]
    text = [a + window + [rng.randrange(size)], b + window]
    if index % 3 == 0:
        text.append([*prefix, 0, *[rng.randrange(size) for _ in range(5)]])
    cipher = literal_encode(text, deck, move, bank)
    return dict(ciphertext=cipher, move=move, readers=size,
                windows=[[0, left, 1, right, len(window)]],
                cuts=[left, right] + ([len(text[2])] if len(text) > 2 else [])), deck, space


def brute(packet, ties):
    """Every labelled deck and every separator site uniquely induce a schedule."""
    move, rows = packet["move"], packet["ciphertext"]
    n = len(move)
    allowed = legal_banks(n, packet["readers"], move)
    solutions = {}
    candidates = 0
    for deck in permutations(range(n)):
        for space, banks in allowed.items():
            candidates += 1
            traces = []
            needed = {space}
            for row in rows:
                physical = list(deck)
                used = []
                for glyph in row:
                    p = physical.index(glyph)
                    used.append(p)
                    needed.add(p)
                    if not any(needed <= bank for bank in banks):
                        break
                    rotated = physical[1:] + physical[:1]
                    physical = [rotated[k] for k in move] if p == space else rotated
                else:
                    traces.append(used)
                    continue
                break
            if len(traces) != len(rows):
                continue
            if ties and any(traces[i][a:a + k] != traces[j][b:b + k]
                            for i, a, j, b, k in packet["windows"]):
                continue
            solutions[deck, space] = traces
    return solutions, candidates


def controls(packet, index):
    different = {**packet, "ciphertext": [row.copy() for row in packet["ciphertext"]]}
    row = different["ciphertext"][1]
    row[-1] = (row[-1] + 1 + index % 2) % len(packet["move"])
    return different


def run_oracle(seed, deadline):
    started = process_time()
    receipts = []
    for index in range(24):
        packet, key, space = toy(seed, index)
        for arm, active, instance in [
            ("ties", True, packet), ("off", False, packet),
            *(([("perturbed", True, controls(packet, index))]) if index % 3 == 0 else []),
        ]:
            expected, attempts = brute(instance, active)
            if arm != "perturbed":
                assert (tuple(key), space) in expected
            begin = process_time()
            solver = PuzzleSAT(instance, active, deadline)
            positives = [solver.true_literals(deck, sep, trace)
                         for (deck, sep), trace in expected.items()]
            checked = Counter()

            def audit(clause, raw):
                for assignment in positives:
                    assert any((lit in assignment) if lit > 0 else (-lit not in assignment)
                               for lit in clause), (seed, index, arm, clause)
                checked["evaluations"] += len(positives)

            try:
                result = solver.search(begin, 120, enumerate_all=True, callback=audit)
                assert result["status"] == "ENUMERATED", (index, arm, result["status"])
                observed = {(tuple(s["deck"]), s["space_site"]): s["trace"]
                            for s in result["solutions"]}
                assert len(observed) == len(result["solutions"])
                assert observed == expected, (seed, index, arm, len(observed), len(expected))
                for candidate in result["solutions"]:
                    assert candidate["schedule"] == [[int(p == candidate["space_site"]) for p in row]
                                                     for row in candidate["trace"]]
                receipts.append(dict(index=index, cards=len(instance["move"]), arm=arm,
                                     candidates=attempts, solutions=len(expected),
                                     learned=result["replay_clauses"],
                                     clause_solution_checks=checked["evaluations"],
                                     phase=result["phase_clauses"], cpu_s=result["cpu_s"]))
            finally:
                solver.close()
    return dict(seed=seed, sheets=24, runs=receipts, cpu_s=round(process_time() - started, 6),
                totals={k: sum(row[k] for row in receipts)
                        for k in ("candidates", "solutions", "learned", "clause_solution_checks")})
