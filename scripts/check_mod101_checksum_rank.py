"""Verify a retrospective checksum-table obstruction; never load message bodies.

For a zero-diagonal 3x3 matrix, det = A+B for the two directed-cycle
products. If det=0, the product P of all six off-diagonal entries is
AB=-A**2. A nonsquare -P therefore forbids rank <= 2 in every ordering.
This is a necessary condition only: a square -P does not ensure a fit.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "results/construction.json"
PRIME = 101
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3",
         "east4", "west4", "east5")


def rank_mod(matrix: list[list[int]], prime: int) -> int:
    """Independent elimination check, without the cycle-product formula."""
    rows = [[x % prime for x in row] for row in matrix]
    rank = 0
    for col in range(3):
        pivot = next((r for r in range(rank, 3) if rows[r][col]), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        scale = pow(rows[rank][col], -1, prime)
        rows[rank] = [(x * scale) % prime for x in rows[rank]]
        for r in range(3):
            if r != rank:
                coefficient = rows[r][col]
                rows[r] = [(a - coefficient * b) % prime
                           for a, b in zip(rows[r], rows[rank])]
        rank += 1
    return rank


def off_diagonal_matrix(values: tuple[int, ...]) -> list[list[int]]:
    a, b, c, d, e, f = values
    return [[0, a, b], [c, 0, d], [e, f, 0]]


def obstruction(values: tuple[int, ...], prime: int) -> dict:
    product = 1
    for value in values:
        product = product * value % prime
    negative = (-product) % prime
    euler = pow(negative, (prime - 1) // 2, prime)
    return {"product": product, "negative_product": negative,
            "euler_criterion": euler, "nonsquare": euler == prime - 1}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    # A rank-two difference table must not be rejected. Conversely, the
    # all-ones off-diagonal table has square -P but rank three: no converse.
    difference = [[i - j for j in range(3)] for i in range(3)]
    difference_values = tuple(difference[i][j] for i in range(3)
                              for j in range(3) if i != j)
    assert rank_mod(difference, PRIME) == 2
    assert not obstruction(difference_values, PRIME)["nonsquare"]
    ones = (1,) * 6
    assert not obstruction(ones, PRIME)["nonsquare"]
    assert rank_mod(off_diagonal_matrix(ones), PRIME) == 3

    raw = INPUT.read_bytes()
    totals = json.loads(raw.decode("utf-8-sig"))["checksums"]["message_sums"]
    assert set(totals) == set(NAMES)
    residues = {name: totals[name] % PRIME for name in NAMES}
    zeros = [name for name in NAMES if residues[name] == 0]
    values = tuple(residues[name] for name in NAMES if residues[name] != 0)
    assert len(zeros) == 3 and len(values) == 6, "Outside declared table framing"
    arithmetic = obstruction(values, PRIME)

    # This finite replay verifies the implementation independently of the
    # algebraic proof. The proof, rather than this replay, quantifies the
    # arbitrary latent potentials and row/column scale parameters.
    assignments = set(itertools.permutations(values))
    ranks: dict[int, int] = {}
    for assignment in assignments:
        rank = rank_mod(off_diagonal_matrix(assignment), PRIME)
        ranks[rank] = ranks.get(rank, 0) + 1
    if arithmetic["nonsquare"]:
        assert ranks == {3: len(assignments)}

    result = {
        "status": "VERIFIED_RANK_TWO_AGGREGATE_OBSTRUCTION"
        if arithmetic["nonsquare"] else "NONRESIDUE_CRITERION_INCONCLUSIVE",
        "input": "results/construction.json:checksums.message_sums",
        "input_file_sha256": hashlib.sha256(raw).hexdigest(),
        "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "prime": PRIME, "full_message_residues": residues,
        "zero_residue_messages": zeros, "off_diagonal_residues": values,
        "arithmetic": arithmetic,
        "independent_elimination": {"assignments": len(assignments),
                                    "rank_counts": ranks},
        "controls": {"difference_table_rank": 2,
                     "square_condition_not_sufficient_rank": 3,
                     "passed": True},
        "scope": "Any 3x3 aggregate table over F101 with the three zero full-message residues on the diagonal and the other six residues used once each off diagonal has rank 3. In particular, M_ij=a_i*b_j*(u_i-u_j) cannot fit for any parameters or assignment.",
        "limits": "The diagonal/matched-pair interpretation is a hypothesis, not an established cipher fact. This does not exclude higher-rank, nonlinear, altered-framing or general mod101/deck encoders. All nine sums were already published and inspected: retrospective deterministic check, no fresh holdout, message-body read or recovery run."
    }
    text = json.dumps(result, indent=2) + "\n"
    if args.output:
        with args.output.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(text)
    print(text, end="")


if __name__ == "__main__":
    main()
