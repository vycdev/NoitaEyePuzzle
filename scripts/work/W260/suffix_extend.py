"""Try to lengthen a fixed, physically verified three-mark mismatch suffix."""

import argparse
from collections import Counter
from hashlib import sha256
from heapq import nsmallest
from itertools import combinations, product
from pathlib import Path
import resource
from time import process_time

from construct import actions_of, insert, key_of, rank_key, slots, verify
from extend_maximum import start_template
from physical import READERS, forward_ranks, trace
from run import OUT, freeze, payload, save
from tail import verify as check_tail


HEADER = "Follow-up 16 — Try to extend the literal lag-55 suffix past its terminal cut"
WIDTH = 64


def insert_free(key, fixed):
    root, first, third = key
    n = len(first)
    front = [site for site in range(n + 1) if site not in fixed[0]]
    back = [site for site in range(n + 1) if site not in fixed[1]]
    for a, b in product(front, back):
        yield root, insert(first, a), insert(third, b)


def rotate_free(key, fixed):
    n = len(key[1])
    for which, pins in enumerate(fixed, start=1):
        free = [site for site in range(n) if site not in pins]
        for a, b, c in combinations(free, 3):
            for spin in ((a, b, c), (a, c, b)):
                rows = list(key)
                base = list(key[which])
                for before, after in zip(spin, spin[1:] + spin[:1]):
                    base[before] = key[which][after]
                rows[which] = tuple(base)
                yield tuple(rows)


def advance_word(root, moves, word):
    a, b, c = root
    for letter in word:
        reader = READERS[letter]
        if reader != a and reader != b and reader != c:
            return None
        row = moves[letter]
        a, b, c = row[a], row[b], row[c]
    return a, b, c


def consider(keys, word, fixed, seen, counts):
    for key in keys:
        counts["proposed"] += 1
        if key in seen:
            counts["duplicates"] += 1
            continue
        seen.add(key)
        moves = actions_of(key)
        assert all(moves[letter][source] == target for letter, row in zip((0, 2), fixed)
                   for source, target in row.items())
        end = advance_word(key[0], moves, word)
        if end is None:
            counts["prefix_died"] += 1
            continue
        full = rank_key(key, moves)
        if not full:
            counts["cyclic"] += 1
            continue
        continuation = rank_key((end, key[1], key[2]), moves)
        score = len(word) + continuation
        assert 55 <= score <= full <= 79
        counts["finite_prefix_preserved"] += 1
        yield -score, -full, key


def certify_prefix(key, score, full, word_string):
    record = verify(key, full)
    actions = tuple(tuple(row) for row in record["actions"])
    prefix = trace(actions, word_string)
    assert all(a != b for a, b in prefix["emissions"])
    end = prefix["supports"][-1]
    reachable = {end}
    pending = [end]
    for state in pending:
        for target in record["graph"][state]:
            if target and target not in reachable:
                reachable.add(target)
                pending.append(target)
    subgraph = {state: record["graph"][state] for state in reachable}
    extension_lag, order, ranks, continuation = forward_ranks(end, subgraph)
    assert score == len(word_string) + extension_lag
    combined = word_string + continuation
    trials = [trace(actions, combined + str(letter)) for letter in range(3)]
    assert all([a == b for a, b in trial["emissions"]] == [False] * (score - 1) + [True] for trial in trials)
    assert check_tail(actions, key[0], record["longest_live"]) is not None
    assert set(slots(end)) == set(advance_word(key[0], actions_of(key), tuple(map(int, word_string))))
    return {"fixed_prefix": word_string, "continuation": continuation, "continuation_lag": score,
            "continuation_order": order, "continuation_ranks": ranks, "continuation_traces": trials, **record}


def run():
    n13 = payload(OUT / "NEW_MAX_N13.json")
    source = n13["witnesses"]["55"]
    word_string = source["longest_live"]
    word = tuple(map(int, word_string))
    assert len(word) == 54
    root, _, first, third = start_template()
    parents = [key_of(root, source["actions"])]
    fixed = first, third
    expected_minimum = 55
    results = {}
    for n in range(14, 19):
        seen = set()
        counts = Counter()
        additions = (key for parent in parents for key in insert_free(parent, fixed))
        beam = nsmallest(WIDTH, consider(additions, word, fixed, seen, counts))
        assert -beam[0][0] >= expected_minimum
        for _ in range(2):
            variants = (child for _, _, key in beam for child in rotate_free(key, fixed))
            beam = nsmallest(WIDTH, [*beam, *consider(variants, word, fixed, seen, counts)])
        score, full, key = beam[0]
        expected_minimum = -score
        results[n] = {"candidates": counts, "witness": certify_prefix(key, -score, -full, word_string)}
        parents = [key for _, _, key in beam]
    extension = None
    if expected_minimum > 55:
        while len(key[1]) < 48:
            cycle, first, third = key
            key = cycle, first + (len(first),), third + (len(third),)
        extension = certify_prefix(key, -score, -full, word_string)
    return {"results": results, "n48_extension": extension, "longest_with_fixed_prefix": expected_minimum}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "run"))
    parser.add_argument("utc")
    args = parser.parse_args()
    protocol = freeze(HEADER, 260)
    inputs = [Path(__file__), Path(__file__).with_name("extend_maximum.py"), Path(__file__).with_name("construct.py"),
              OUT / "NEW_MAX_N13.json", OUT / "NINE_CHAIN_N11.json"]
    protocol["followup_sources"] = {p.name: sha256(p.read_bytes()).hexdigest() for p in inputs}
    if args.stage == "freeze":
        save("SUFFIX_EXTEND_FREEZE.json", {"utc": args.utc, "protocol": protocol})
        return
    assert payload(OUT / "SUFFIX_EXTEND_FREEZE.json")["protocol"] == protocol
    resource.setrlimit(resource.RLIMIT_CPU, (260, 260))
    started = process_time()
    result = run()
    save("SUFFIX_EXTEND.json", {"utc_start": args.utc, "cpu_seconds": process_time() - started, **result})


if __name__ == "__main__":
    main()
