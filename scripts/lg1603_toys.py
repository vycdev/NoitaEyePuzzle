"""Compare both enumeration projections against all 1593 finite toys."""

from dataclasses import replace
from pathlib import Path
from random import Random
import sys

from cf1583_worker import prefix_packet, search
from cs1590_toys import SEED, trials
from fm1577_common import write
from fm1577_toys import key_signature, packet
from lg1603_worker import key_hint, key_stream, restrict
from wd1579_toys import oracle

from lg1603_runtime import configure_worker


def run(out):
    rng, rows = Random(SEED), []
    for n in (5, 6, 7):
        for label, case, candidates in trials(n, rng):
            data = packet(case)
            left = prefix_packet(data)
            prefix = replace(case, ciphertext=left["ciphertext"], crib=left["crib"])
            prior = search("prefix", left, prefix)["certificate"]
            assert bool(prior) == bool(oracle(prefix, candidates))
            expected = oracle(case, candidates)
            expected_text = {row[2] for row in expected}
            seed = key_hint(data, prior)
            assert seed is None or key_signature(seed) in expected
            actual = [key_signature(key) for key in key_stream(data, case, prior, seed, projection="key")]
            ends = [key_signature(key) for key in key_stream(data, case, prior, seed)]
            assert len(actual) == len(expected) and set(actual) == expected, (n, label, "key")
            assert len(ends) == len(expected_text) and {row[2] for row in ends} == expected_text, (n, label, "text")
            assert all(row in expected for row in ends)
            rows.append(dict(cards=n, label=label, legal_keys=len(actual), legal_endings=len(ends),
                             seed_replayed=seed is not None))
    impossible = sum(not row["legal_endings"] for row in rows)
    assert len(rows) == 84 and impossible == 34
    assert any(row["legal_endings"] > 1 for row in rows)
    assert any(row["legal_endings"] and not row["seed_replayed"] for row in rows)
    write(out, dict(status="PASS", cases=len(rows), impossible=impossible, seed=SEED,
                    keys=sum(row["legal_keys"] for row in rows), endings=sum(row["legal_endings"] for row in rows),
                    seeds=sum(row["seed_replayed"] for row in rows), rows=rows))


if __name__ == "__main__":
    configure_worker()
    output, _ = sys.argv[1:]
    output = Path(output)
    restrict([output, output.with_suffix(".json.tmp")])
    run(output)
