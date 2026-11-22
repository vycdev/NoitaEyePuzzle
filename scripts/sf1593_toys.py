"""Compare score-directed W4 search to independent finite key enumeration."""
from dataclasses import replace
from random import Random
from pathlib import Path
import ctypes
import json
import sys

from cf1583_worker import prefix_packet, search as phase_a
from cs1590_toys import SEED, trials
from cs1590_worker import K, text_id
from sf1593_worker import optimize
from fm1577_common import awake, write
from fm1577_toys import key_signature, packet
from fm1577_worker import limit_reads
from lr1434_score import Model
from wd1579_toys import oracle

def main():
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    out, four, five = map(Path, sys.argv[1:])
    limit_reads([out, out.with_suffix(".json.tmp"), four, five])
    rng = Random(SEED)
    rows = []
    restorations = 0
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
            result = optimize(data, case, prior, five, fixed=facts, query_limit=1)
            while result["status"] == "BATCH":
                state = json.loads(json.dumps(result["state"], allow_nan=False))
                result = optimize(data, case, prior, five, fixed=facts, resume=state, query_limit=1)
                restorations += 1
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
    assert len(rows) == 84 and impossible == 34 and restorations > 0
    assert all(any(row["cards"] == n and row["legal_texts"] > 1 for row in rows) for n in (5, 6, 7))
    assert any(row["splits"] for row in rows) and any(row["core_rounds"] for row in rows)
    write(out, dict(status="PASS", seed=SEED, cases=len(rows), impossible=impossible,
                    restored_batches=restorations, multiple=sum(row["legal_texts"] > 1 for row in rows), rows=rows,
                    seconds=awake()-started))


if __name__ == "__main__":
    main()
