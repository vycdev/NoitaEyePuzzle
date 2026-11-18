"""Enumerate exact known-prefix support for a single open practice-puzzle row."""

from itertools import combinations, permutations
from math import comb

from op1410_common import (
    G, OLD, R, awake, bankread, bankwrite, check_pin, checkpoint, encrypt,
    known_prefixes, legal, pin, priority, read, readers, run, serialize,
    study_inputs, verified_answer,
)

import numpy as np


def catalogue(n):
    identity = list(range(n))
    rows = [tuple(identity)]
    for i, j, k in combinations(range(n), 3):
        for targets in ((j, k, i), (k, i, j)):
            row = identity.copy()
            row[i], row[j], row[k] = targets
            rows.append(tuple(row))
    for i, j, k, l in combinations(range(n), 4):
        for targets in ((j, i, l, k), (k, l, i, j), (l, k, j, i)):
            row = identity.copy()
            row[i], row[j], row[k], row[l] = targets
            rows.append(tuple(row))
    assert len(rows) == len(set(rows)) == 1 + 2 * comb(n, 3) + 3 * comb(n, 4)
    return np.array(sorted(rows), dtype=np.uint8)


def legal_rows(rows, letter, sites):
    if letter == 0:
        return rows[np.all(rows == np.arange(rows.shape[1]), axis=1)]
    return rows[np.all(rows[:, sites] != (sites[letter] - 1) % rows.shape[1], axis=1)]


def exact_support(rows, background, letter, sites, prefixes, names=None):
    """Return all candidate indices that allow one bijection across all reset prefixes."""
    n = len(background[0])
    fixed_moves = (np.array(background, dtype=np.uint8) + 1) % n
    candidate_moves = (rows + 1) % n
    active = np.arange(len(rows))
    identity = np.arange(n, dtype=np.uint8)
    forward = np.full((len(active), n), -1, dtype=np.int8)
    reverse = np.full_like(forward, -1)
    if names is not None:
        forward[:] = names
        reverse[:] = np.argsort(names)

    for text, cipher in prefixes:
        deck = np.tile(identity, (len(active), 1))
        for pos, (x, y) in enumerate(zip(text, cipher, strict=True)):
            cells = deck[:, sites[x]]
            old_y = forward[np.arange(len(active)), cells]
            old_cell = reverse[:, y]
            keep = ((old_y < 0) | (old_y == y)) & ((old_cell < 0) | (old_cell == cells))
            if not np.all(keep):
                active, cells = active[keep], cells[keep]
                if len(active) == 0:
                    return active
                deck, forward, reverse = deck[keep], forward[keep], reverse[keep]
            forward[np.arange(len(active)), cells] = y
            reverse[:, y] = cells
            if pos + 1 < len(text):
                if x == letter:
                    deck = np.take_along_axis(deck, candidate_moves[active], axis=1)
                else:
                    deck = deck[:, fixed_moves[x]]
    return active


def toy_check():
    n, a = 7, 3
    sites = readers(n, a)
    identity = tuple(range(n))
    all_rows = catalogue(n)
    names = list(permutations(range(n)))
    moves = [identity, (0, 1, 2, 4, 5, 3, 6), (0, 1, 4, 3, 2, 6, 5)]
    assert legal(dict(q=list(identity), T=list(map(list, moves))), n, a)
    plaintext = [[0, 1, 0, 2, 1, 2], [1, 1, 2, 0, 1, 0], [2, 0, 2, 1, 0, 2]]
    q = [2, 5, 1, 6, 0, 3, 4]
    cipher = encrypt(plaintext, dict(q=q, T=moves), n, a)
    damaged = [row.copy() for row in cipher]
    damaged[-1][-1] = (damaged[-1][-1] + 1) % n

    def brute_legal(row, letter):
        if letter == 0:
            return row == identity
        cycles = []
        seen = set()
        for start in range(n):
            step, size = start, 0
            while step not in seen:
                seen.add(step)
                step = row[step]
                size += 1
            if size > 1:
                cycles.append(size)
        return sorted(cycles) in ([], [3], [2, 2]) and not any(
            row[r] == (sites[letter] - 1) % n for r in sites)

    def brute_match(rows, observed, card_names):
        for text, ct in zip(plaintext, observed, strict=True):
            state = card_names
            for x, y in zip(text, ct, strict=True):
                if state[sites[x]] != y:
                    return False
                pull = rows[x]
                state = tuple(state[(pull[i] + 1) % n] for i in identity)
        return True

    checks = []
    for j in range(a):
        candidates = legal_rows(all_rows, j, sites)
        row_tuples = [tuple(map(int, row)) for row in candidates]
        assert set(row_tuples) == {row for row in names if brute_legal(row, j)}
        for label, observed in (("planted", cipher), ("altered", damaged)):
            support = set()
            fixed = set()
            for row in row_tuples:
                replacement = moves.copy()
                replacement[j] = row
                if any(brute_match(replacement, observed, order) for order in names):
                    support.add(row)
                if brute_match(replacement, observed, q):
                    fixed.add(row)
            prefix = list(zip(plaintext, observed, strict=True))
            assert {row_tuples[i] for i in exact_support(candidates, moves, j, sites, prefix)} == support
            assert {row_tuples[i] for i in exact_support(candidates, moves, j, sites, prefix, q)} == fixed
            checks.append(dict(letter=j, input=label, legal=len(candidates), unknown_names=len(support),
                               supplied_names=len(fixed)))
    return checks


def answer_free_backgrounds(bank, pool, n, a):
    count, *values = map(int, pool.read_text().split())
    assert count == 6 and len(values) == count * a * n
    result = []
    for start in range(0, len(values), a * n):
        seed = [tuple(values[i:i+n]) for i in range(start, start + a * n, n)]
        background = [target if target in group else min(group, key=lambda row: priority(row, (target,)))
                      for target, group in zip(seed, bank, strict=True)]
        result.append(background)
    return result


def bridge_root_filter(tag, packet, prefixes, bank, letter, rows):
    # The cached solver is used only for sound crib propagation, with no suffix,
    # no branching and no answer. Union support may be smaller than this bound.
    changed = bank.copy()
    changed[letter] = rows
    label = f"{tag}_row{letter}_bridge_root"
    path = G / "banks" / f"{label}.bank"
    bankwrite(path, changed, packet["n"])
    sample = dict(packet, crib=[text for text, _ in prefixes],
                  ciphertext=[ct for _, ct in prefixes])
    source = serialize(sample, label, 120, path)
    out = G / "outputs" / f"{label}.json"
    seconds = run([OLD / "condition", source, out, "types"], label, 150)
    stats = read(out)
    assert stats["status"] in {"ROUND_DONE", "UNSAT"}, stats["status"]
    filtered = out.with_suffix(".json.bank")
    survivor_rows = [] if stats["status"] == "UNSAT" else bankread(filtered)[letter]
    return dict(count=len(survivor_rows), status=stats["status"], seconds=seconds,
                filtered_bank=pin(filtered)), set(survivor_rows)


def main():
    assert read(R / "STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_BEGIN", status="RUNNING")
    began = awake()
    toy = toy_check()
    checkpoint("TOY", cases=toy, cards=7, name_permutations=5040)
    all_rows = catalogue(29)
    cases = []
    for tag, specs in study_inputs().items():
        case_start = awake()
        packet = read(check_pin(specs["packet"]))
        prefixes = known_prefixes(packet)
        n, a, sites = packet["n"], packet["a"], packet["readers"]
        assert n == 29 and a == 27
        counts = [sum(text.count(j) for text, _ in prefixes) for j in range(a)]
        active = set(range(1, a)) - {14}
        controls = [min(active, key=lambda j: (-counts[j], j)),
                    min(active, key=lambda j: (counts[j], j))]
        case = dict(case=tag, known=sum(map(len, (text for text, _ in prefixes))), rows=[])
        bank = bankread(check_pin(specs["bank"]))
        backgrounds = answer_free_backgrounds(bank, check_pin(specs["pool"]), n, a)
        for j in (14, *controls):
            row_start = awake()
            candidates = legal_rows(all_rows, j, sites)
            row_tuples = [tuple(map(int, row)) for row in candidates]
            blind = [exact_support(candidates, background, j, sites, prefixes)
                     for background in backgrounds]
            blind_union = {row_tuples[i] for found in blind for i in found}
            root, root_rows = bridge_root_filter(tag, packet, prefixes, bank, j, row_tuples)
            assert blind_union <= root_rows
            answer = verified_answer(packet, specs["answer"])
            planted = answer["key"]
            target = tuple(planted["T"][j])
            assert (target in bank[j]) == (j != 14)
            oracle = exact_support(candidates, planted["T"], j, sites, prefixes)
            oracle_fixed = exact_support(candidates, planted["T"], j, sites, prefixes, planted["q"])
            index = row_tuples.index(target)
            assert index in oracle_fixed and set(oracle_fixed) <= set(oracle)
            measurement = dict(letter=j, role="missing" if j == 14 else "retained control",
                               known_occurrences=counts[j], full_legal=len(candidates),
                               oracle_other_rows=len(oracle), oracle_supplied_names=len(oracle_fixed),
                               planted_survived_oracle=bool(index in oracle),
                               bridge_seed_background_counts=list(map(len, blind)),
                               bridge_seed_background_union=len(blind_union), bridge_root=root,
                               planted_survived_bridge_root=target in root_rows,
                               seconds=awake() - row_start)
            print(tag, measurement, flush=True)
            case["rows"].append(measurement)
        case["seconds"] = awake() - case_start
        cases.append(case)
        checkpoint(f"STAGE1_{tag}", **case)
    over = [case["case"] for case in cases if case["rows"][0]["oracle_other_rows"] > 200]
    checkpoint("STAGE1", status="STOP_ORACLE_POWER" if over else "GO", over_200=over,
               full_catalogue=len(all_rows), cases=cases, seconds=awake() - began,
               go_rule="Planted row survives and at most 200 rows survive in every missing-row oracle",
               bridge_root="Sound upper bound over all possible Bridge backgrounds, "
               "plus exact counts over six fixed answer-free Bridge seed backgrounds")


if __name__ == "__main__":
    main()
