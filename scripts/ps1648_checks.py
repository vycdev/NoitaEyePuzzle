"""Check the pool API and challenge the independent re-encryption checker."""

from collections import Counter
import math
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory

import numpy as np

from fm1577_common import ROOT, read
from ore1638_search import native_records
from ps1648_selector import ALPHABET, ALPHA, load_model, select_pool, train
from ps1648_worker import verify

WORK = ROOT / "generated/poolselect1648"


def direct_probability(corpora, word):
    if len(word) == 1:
        return (sum(corpus.count(word) for corpus in corpora) + .5) / (
            sum(map(len, corpora)) + ALPHABET * .5)
    counts = Counter(corpus[i:i + len(word)] for corpus in corpora
                     for i in range(len(corpus) - len(word) + 1))
    prefix_count = sum(count for gram, count in counts.items() if gram[:-1] == word[:-1])
    return (counts[word] + ALPHA * direct_probability(corpora, word[1:])) / (prefix_count + ALPHA)


def model_check(path):
    corpora = [bytes([0, 1, 0, 1, 2, 0, 1, 0]), bytes([1, 1, 3, 0, 1, 0])]
    train(corpora, path)
    tables = load_model(path)
    rng = Random(1648031)
    checks = 0
    for order, table in tables.items():
        words = [corpus[:order] for corpus in corpora] + [
            bytes(rng.randrange(4) for _ in range(order)) for _ in range(64)]
        for word in words:
            code = 0
            for x in word:
                code = code * ALPHABET + x
            assert math.isclose(table[code], math.log2(direct_probability(corpora, word)), abs_tol=1e-12)
            checks += 1
    return checks


def selector_check():
    table = np.full(ALPHABET ** 3, -9.0, dtype=np.float64)
    table[1 * ALPHABET**2 + 2 * ALPHABET + 3] = -1.0
    model = {3: table}
    pool = [([0, 1, 2, x],) for x in (4, 5, 3, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23)]
    crib = [[0, 1, 2, None]]
    rule = dict(order=3, min_nulls=2, min_variable=1, null_margin=1.0, min_lift=1.0, min_lead=0.03)
    reference = [{"best": -7.0}, {"best": -6.0}]
    pick = select_pool(pool, crib, model, reference, rule)
    assert pick == select_pool(list(reversed(pool)) + pool[:2], crib, model, reference, rule)
    assert pick[0] == (bytes([0, 1, 2, 3]),)
    assert select_pool(pool, crib, model, reference[:1], rule)[0] is None
    assert select_pool(pool, crib, model, [{"best": -1.5}] + reference, rule)[0] is None
    assert select_pool([], crib, model, reference, rule)[0] is None
    assert select_pool(pool[:1], crib, model, reference, rule)[0] is None
    table[1 * ALPHABET**2 + 2 * ALPHABET + 4] = -1.0
    assert select_pool(pool, crib, model, reference, rule)[0] is None
    return 7


def replay_check():
    packet_path = WORK / "parity-en-plant-input.json"
    hits = WORK / "parity-en-plant-output.hits"
    request = read(packet_path)
    packet, key, fixed, weak = (request[x] for x in ("packet", "key", "fixed", "weak"))
    changed, row, text = next(native_records(hits, packet["n"]))
    args = (packet, key, fixed, weak)
    changed = np.array([changed if changed >= 0 else 255], dtype=np.uint8)
    rows = np.array([row or list(range(packet["n"]))], dtype=np.uint8)
    text = np.array([text], dtype=np.uint8)
    assert verify(*args, changed, rows, text) == 9
    corrupt_text = text.copy()
    corrupt_text[0, -1] = (int(text[0, -1]) + 1) % ALPHABET
    invalid_row = np.zeros_like(rows)
    endpoints = [(changed, rows, corrupt_text), (np.array([0], dtype=np.uint8), invalid_row, text)]
    for case in endpoints:
        try:
            verify(*args, *case)
        except AssertionError:
            continue
        raise AssertionError("Independent forward verifier passed a corrupted witness")
    return len(endpoints)


if __name__ == "__main__":
    from fm1577_common import write

    with TemporaryDirectory(dir=WORK) as tmp:
        result = dict(model_direct_checks=model_check(Path(tmp) / "counts.gz"),
                      selector_checks=selector_check(), rejected_corrupt_witnesses=replay_check())
    write(sys.argv[1], result)
