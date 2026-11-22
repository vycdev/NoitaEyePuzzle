"""Compare complete distinct-text pools against finite key enumeration."""
from dataclasses import replace
from itertools import permutations
from random import Random

from cf1583_worker import prefix_packet, search as phase_a
from cl1466_engine import LayoutCase
from cp1589_pins import WORK, checkpoint
from cp1589_worker import LetterPhases, forced_positions, search
from fm1577_common import awake, encrypt, legal
from fm1577_toys import key_signature, packet
from wd1579_toys import oracle

TOY_SEED = 1589007


def trials(n, rng, hints, deadline):
    readers = [n*x//3 for x in range(3)]
    bank = [list(row) for row in permutations(range(n)) if legal(row, 1, readers, "W4", n)]
    q, rows = rng.sample(range(n), n), rng.choices(bank, k=3)
    holes = sorted(rng.sample(range(n), 3))
    names = {j: glyph for j, glyph in enumerate(q) if j not in holes}
    moves = {0: rows[0], 2: rows[2]}
    candidates = []
    for allowed in permutations(q[j] for j in holes):
        reset = q[:]
        for j, value in zip(holes, allowed, strict=True):
            reset[j] = value
        candidates.extend((reset, [rows[0], row, rows[2]]) for row in bank)

    for length, cut in ((2, 1), (5, 2), (10, 5)):
        text = [[1, 1, 0, 2, 1, 2, 0, 1, 0, 2][:length],
                [0, 2, 1, 2, 0, 1, 1, 0, 2, 1][:length]]
        cipher = encrypt(text, q, rows, readers)
        crib = [line[:cut] + [None]*(length-cut) for line in text]
        case = LayoutCase(n, 3, names, moves, cipher, crib, "-", "-", readers)
        variants = [("plant", case),
                    ("wrong-opening", replace(case, crib=[[0] + crib[0][1:], crib[1]]))]
        for glyph in range(n):
            if glyph != cipher[0][-1]:
                altered = [[*cipher[0][:-1], glyph], cipher[1]]
                variants.append(("suffix-change", replace(case, ciphertext=altered)))
        for label, instance in variants:
            assert awake() < deadline
            data = packet(instance)
            prefix = prefix_packet(data)
            prefix_case = replace(instance, ciphertext=prefix["ciphertext"], crib=prefix["crib"])
            prefixes = oracle(prefix_case, candidates)
            legal_keys = oracle(instance, candidates)
            expected = {key[2] for key in legal_keys}
            prior = phase_a("prefix", prefix, prefix_case)["certificate"]
            assert bool(prior) == bool(prefixes)
            rows_found = []
            reference = None
            for order_hint in (None, hints):
                result = search(data, instance, prior, limit=len(candidates)+1, model=order_hint)
                keys = [key_signature(row["certificate"]) for row in result["certificates"]]
                assert set(keys) <= legal_keys
                assert result["status"] == "UNSAT" and len(keys) == len(expected)
                assert {key[2] for key in keys} == expected, (n, label, cut, order_hint is not None)
                assert len(keys) == result["text_blocking_clauses"]
                rows_found.append(dict(hint=order_hint is not None, cores=len(result["core_rounds"]),
                                       drops=result["assumptions_dropped"], closure=result["status"]))
                if keys:
                    reference = result["certificates"][0]["certificate"]
            forced_checked = label == "plant" and reference is not None
            if forced_checked:
                hidden = {(m, i) for m, line in enumerate(instance.crib)
                          for i, value in enumerate(line) if value is None}
                agreement = {(m, i) for m, i in hidden if len({text[m][i] for text in expected}) == 1}
                diagnostic = forced_positions(data, instance, [reference], awake()+25, lambda _: None)
                assert diagnostic["status"] == "RESOLVED"
                assert set(diagnostic["forced"]) == agreement
                assert set(diagnostic["ambiguous"]) == hidden - agreement
            yield dict(cards=n, label=label, length=length, cut=cut, oracle_keys=len(legal_keys),
                       brute_force_keys=len(candidates), legal_texts=len(expected), phases=rows_found,
                       forced_checked=forced_checked)


def main():
    started = awake()
    rng = Random(TOY_SEED)
    hints = LetterPhases(WORK / "assets/S_en.bin")
    rows = [row for n in (5, 6, 7) for row in trials(n, rng, hints, started+2400)]
    assert all(any(row["cards"] == n and row["legal_texts"] > 1 for row in rows) for n in (5, 6, 7))
    assert all(any(row["cards"] == n and row["legal_texts"] == 0 for row in rows) for n in (5, 6, 7))
    checkpoint("TOYS", status="PASS", seed=TOY_SEED, cases=len(rows),
               impossible=sum(row["legal_texts"] == 0 for row in rows),
               multiple=sum(row["legal_texts"] > 1 for row in rows),
               forced_checks=sum(row["forced_checked"] for row in rows),
               total_distinct=sum(row["legal_texts"] for row in rows), rows=rows,
               elapsed=awake()-started)


if __name__ == "__main__":
    main()
