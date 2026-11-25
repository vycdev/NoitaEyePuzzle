"""Puzzle rule, exact generator adapter, and independent nine-message replay."""
from dataclasses import asdict
from hashlib import sha256
from math import comb, factorial
from random import Random
from unittest.mock import patch

from ft1578_runtime import ROOT, pin, read, write
from w83_1758_runtime import WORK

N = 83
A = 27
READERS = [N * x // A for x in range(A)]
WIDTHS = (4, 6, 8)


def legal_row(row, letter, readers, n, width):
    return (len(row) == n and sorted(row) == list(range(n))
            and sum(i != old for i, old in enumerate(row)) <= (width if letter else 0)
            and all((row[i] + 1) % n != readers[letter] for i in readers))


def generator(banks):
    from wt1694_solver import archived_functions

    scope = dict(random=__import__("random"), banks=lambda n, a: banks)
    archived_functions("wd1259_model.py", {"wide_local", "wide_legal", "wide_key"}, scope)
    return scope["wide_key"]


def menu_count(n, readers, letter, width):
    """Count legal permutations without constructing the move bank."""
    if letter == 0:
        return 1
    # Every forbidden arc ends at the one predecessor of this reader.
    # That site is not itself a reader in the spaced layout.
    assert (readers[letter] - 1) % n not in readers
    total = 1
    for k in range(2, width + 1):
        derangements = sum((-1)**j * factorial(k) // factorial(j) for j in range(k + 1))
        total += comb(n, k)*derangements - len(readers)*comb(n-2, k-2)*derangements//(k-1)
    return total


def replay(packet, key, width):
    import nj1606_common as independent

    def law(row, letter, readers, _, n):
        return legal_row(row, letter, readers, n, width)

    with patch.object(independent, "legal", law):
        return independent.replay(packet, key, f"W{width}")


def grade(packet, key, answer, width):
    physical = replay(packet, key, width)
    replay(packet, answer, width)
    discrepancies = [[m, t, before, after]
                     for m, (left, right) in enumerate(zip(answer["plaintext"], key["plaintext"], strict=True))
                     for t, (before, after) in enumerate(zip(left, right, strict=True)) if before != after]
    return dict(**physical, correct=1027-len(discrepancies), total=1027,
                residuals=discrepancies, ciphertext_equivalent=True,
                qualifies=1027-len(discrepancies) >= 1007,
                text_sha256=sha256(bytes(x for line in key["plaintext"] for x in line)).hexdigest())


def plant(tag, book, key_seed, text_seed, width):
    from sd1716_packets import plant as archived_plant

    def draw(n, readers, seed):
        assert n == N and readers == READERS
        return generator(readers)(seed, width)

    with patch("rr1702_inputs.generate_key", draw):
        return archived_plant(tag, book, text_seed, key_seed)


def predicate_checks():
    original = generator(list(range(0, 81, 3)))
    floor = generator(READERS)
    checks = {}
    for width in WIDTHS:
        distributions = {}
        for label, readers, draw in (("1262", list(range(0, 81, 3)), original),
                                     ("floor", READERS, floor)):
            accepted = rejected = 0
            for batch in range((10000 + A - 2) // (A - 1)):
                seed = 1758000000 + width * 1000 + batch
                for letter, (row, miss) in enumerate(zip(draw(seed, width)["T"], draw(seed, width+1)["T"]), 0):
                    if not letter or accepted == 10000:
                        continue
                    assert legal_row(row, letter, readers, N, width)
                    assert not legal_row(miss, letter, readers, N, width)
                    assert legal_row(miss, letter, readers, N, width+1)
                    accepted += 1
                    rejected += 1
            distributions[label] = dict(valid_accepted=accepted, width_plus_one_rejected=rejected,
                                        rows_per_nonzero_letter=menu_count(N, readers, 1, width))
        checks[f"W{width}"] = distributions
    return checks


def files(tag):
    return tuple(WORK / "inputs" / f"{tag}.{suffix}.json" for suffix in ("packet", "root"))


def answer_path(tag):
    return WORK / "evaluator" / f"{tag}.answer.json"


def create(tag, width, book, text_seed, key_seed):
    packet, answer = plant(tag, book, key_seed, text_seed, width)
    path, _ = files(tag)
    out = answer_path(tag)
    assert not out.exists() and not path.exists()
    evidence = replay(packet, answer, width)
    write(path, packet)
    write(out, answer)
    out.chmod(0o600)
    return dict(packet=pin(path), evaluator_commitment=pin(out), replay=evidence)
