"""Check the actual two-phase search against independent finite enumeration."""
from dataclasses import replace
from itertools import permutations
from random import Random

from cf1583_pins import OUT, checkpoint
from cf1583_worker import prefix_packet, search
from cl1466_engine import LayoutCase
from fm1577_common import awake, encrypt, legal
from fm1577_toys import key_signature, packet
from wd1579_toys import oracle, projected

SEED = 1583007


def toys(n, rng):
    readers = [n*x//3 for x in range(3)]
    bank = [list(row) for row in permutations(range(n)) if legal(row, 1, readers, "W4", n)]
    q = rng.sample(range(n), n)
    rows = rng.choices(bank, k=3)
    holes = sorted(rng.sample(range(n), 3))
    names = {j: glyph for j, glyph in enumerate(q) if j not in holes}
    moves = {0: rows[0], 2: rows[2]}
    candidates = []
    for allowed in permutations(q[j] for j in holes):
        reset = q[:]
        for j, value in zip(holes, allowed, strict=True):
            reset[j] = value
        candidates.extend((reset, [rows[0], row, rows[2]]) for row in bank)

    checks = []
    for length, cut in ((2, 1), (5, 2), (10, 5)):
        text = [[1, 1, 0, 2, 1, 2, 0, 1, 0, 2][:length],
                [0, 2, 1, 2, 0, 1, 1, 0, 2, 1][:length]]
        cipher = encrypt(text, q, rows, readers)
        crib = [body[:cut] + [None]*(length-cut) for body in text]
        case = LayoutCase(n, 3, names, moves, cipher, crib, "-", "-", readers)
        planted = oracle(case, candidates)
        assert planted
        mutations = []
        for glyph in range(n):
            if glyph == cipher[0][-1]:
                continue
            changed = [line[:] for line in cipher]
            changed[0][-1] = glyph
            mutations.append(replace(case, ciphertext=changed))
        contradiction = replace(case, crib=[[0] + crib[0][1:], crib[1]])
        tests = [("plant", case, planted),
                 ("prefix-contradiction", contradiction, oracle(contradiction, candidates))]
        tests.extend(("tail-mutation", changed, oracle(changed, candidates)) for changed in mutations)
        for label, full, expected in tests:
            data = packet(full)
            prefix_data = prefix_packet(data)
            truncated = replace(full, crib=prefix_data["crib"], ciphertext=prefix_data["ciphertext"])
            expected_prefix = oracle(truncated, candidates)
            eager, _ = projected(full, "W4", lazy=False)
            assert eager == expected
            plain = search("plain", data, full)
            prefix = search("prefix", prefix_data, truncated)
            result = prefix
            assert (prefix["status"] == "SAT") == bool(expected_prefix)
            if prefix["certificate"]:
                assert key_signature(prefix["certificate"]) in expected_prefix
                result = search("completion", data, full, prefix["certificate"])
            assert result["status"] == plain["status"] == ("SAT" if expected else "UNSAT")
            alternate = None
            if result["certificate"]:
                key = key_signature(result["certificate"])
                assert key in expected
                alternate = search("second", data, full, result["certificate"])
                other_texts = {item[2] for item in expected} - {key[2]}
                assert alternate["status"] == ("SAT" if other_texts else "UNSAT")
                if alternate["certificate"]:
                    second_key = key_signature(alternate["certificate"])
                    assert second_key in expected and second_key[2] in other_texts
            checks.append(dict(cards=n, cut=cut, length=length, case=label,
                               brute_force_keys=len(candidates), prefix_keys=len(expected_prefix),
                               full_keys=len(expected), status=result["status"],
                               core_rounds=result["core_rounds"],
                               assumptions_dropped=result["assumptions_dropped"],
                               core_sizes=[len(row["dropped"]) for row in result["core_history"]],
                               initial_assumptions=result["initial_assumptions"],
                               refinement_rounds=result["refinement_rounds"],
                               second=alternate["status"] if alternate else None))
    return checks


def main():
    start = awake()
    rng = Random(SEED)
    rows = [row for n in (5, 6, 7) for row in toys(n, rng)]
    assert all(any(row["cards"] == n and row["full_keys"] > 1 for row in rows) for n in (5, 6, 7))
    assert all(any(row["cards"] == n and row["status"] == "UNSAT" for row in rows) for n in (5, 6, 7))
    assert any(row["status"] == "SAT" and row["core_rounds"] for row in rows)
    assert any(row["status"] == "UNSAT" and row["prefix_keys"] for row in rows)
    assert any(row["second"] == "SAT" for row in rows)
    checkpoint("TOYS", status="PASS", seed=SEED, elapsed=awake()-start, rows=rows,
               cases=len(rows), sat=sum(row["status"] == "SAT" for row in rows),
               unsat=sum(row["status"] == "UNSAT" for row in rows),
               core_rounds=sum(row["core_rounds"] for row in rows),
               assumptions_dropped=sum(row["assumptions_dropped"] for row in rows))


if __name__ == "__main__":
    main()
