"""Compare score-directed W4 search to independent finite key enumeration."""
from dataclasses import replace
from itertools import permutations
from random import Random
from pathlib import Path
import ctypes
import sys

from cf1583_worker import prefix_packet, search as phase_a
from cl1466_engine import LayoutCase
from cs1590_worker import K, optimize, text_id
from fm1577_common import awake, encrypt, legal, write
from fm1577_toys import key_signature, packet
from fm1577_worker import limit_reads
from lr1434_score import Model
from wd1579_toys import oracle

SEED = 1590007


def trials(n, rng):
    readers = [n*x//3 for x in range(3)]
    bank = [list(row) for row in permutations(range(n)) if legal(row, 1, readers, "W4", n)]
    q, rows = rng.sample(range(n), n), rng.choices(bank, k=3)
    holes = sorted(rng.sample(range(n), 3))
    names = {j: glyph for j, glyph in enumerate(q) if j not in holes}
    candidates = []
    for allowed in permutations(q[j] for j in holes):
        reset = q[:]
        for j, value in zip(holes, allowed, strict=True):
            reset[j] = value
        candidates.extend((reset, [rows[0], row, rows[2]]) for row in bank)
    for length, cut in ((2, 1), (5, 2), (10, 5), (11, 3)):
        text = [[1, 1, 0, 2, 1, 2, 0, 1, 0, 2, 1][:length],
                [0, 2, 1, 2, 0, 1, 1, 0, 2, 1, 0][:length]]
        cipher = encrypt(text, q, rows, readers)
        crib = [line[:cut] + [None]*(length-cut) for line in text]
        case = LayoutCase(n, 3, names, {0: rows[0], 2: rows[2]}, cipher, crib, "-", "-", readers)
        yield "plant", case, candidates
        yield "wrong-opening", replace(case, crib=[[0] + crib[0][1:], crib[1]]), candidates
        for glyph in range(n):
            if glyph != cipher[0][-1]:
                altered = [[*cipher[0][:-1], glyph], cipher[1]]
                yield "suffix-change", replace(case, ciphertext=altered), candidates


def main():
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    out, four, five = map(Path, sys.argv[1:])
    limit_reads([out, out.with_suffix(".json.tmp"), four, five])
    rng = Random(SEED)
    rows = []
    started = awake()
    for n in (5, 6, 7):
        for label, case, candidates in trials(n, rng):
            case.lm, case.source_model = four, five
            data = packet(case)
            prefix = prefix_packet(data)
            prefix_case = replace(case, ciphertext=prefix["ciphertext"], crib=prefix["crib"])
            prior = phase_a("prefix", prefix, prefix_case)["certificate"]
            assert bool(prior) == bool(oracle(prefix_case, candidates))
            keys = oracle(case, candidates)
            texts = {line for _, _, line in keys}
            model = Model(case)
            ranking = sorted(((-model.score(text), text_id(text)) for text in texts))
            facts = []
            if texts and len(rows) % 2 == 0:
                for m, body in enumerate(case.crib):
                    for t, known in enumerate(body):
                        variants = {line[m][t] for line in texts}
                        if known is None and len(variants) == 1:
                            facts.append([m, t, variants.pop()])
            result = optimize(data, case, prior, five, fixed=facts)
            actual = [(-record["score"], text_id(record["certificate"]["plaintext"]))
                      for record in result["certificates"]]
            assert actual == ranking[:K], (n, label, ranking[:1], actual[:1])
            assert all(key_signature(record["certificate"]) in keys for record in result["certificates"])
            if ranking:
                assert result["status"] == "OPTIMAL" and result["proved_best"]
                assert result["lower"] == result["upper"] == -ranking[0][0]
            else:
                assert result["status"] == "UNSAT" and not actual
                assert result["lower"] is None and result["upper"] is None
            stats = result.get("stat", {})
            rows.append(dict(cards=n, label=label, legal_texts=len(texts), keys=len(keys),
                             enumerated_keys=len(candidates), optimum=result["lower"],
                             core_rounds=stats.get("core_rounds", 0), splits=stats.get("splits", 0),
                             facts=len(facts), status=result["status"]))
    impossible = sum(not row["legal_texts"] for row in rows)
    assert len(rows) >= 40 and impossible >= 10
    assert all(any(row["cards"] == n and row["legal_texts"] > 1 for row in rows) for n in (5, 6, 7))
    assert any(row["splits"] for row in rows) and any(row["core_rounds"] for row in rows)
    write(out, dict(status="PASS", seed=SEED, cases=len(rows), impossible=impossible,
                    multiple=sum(row["legal_texts"] > 1 for row in rows), rows=rows,
                    seconds=awake()-started))


if __name__ == "__main__":
    main()
