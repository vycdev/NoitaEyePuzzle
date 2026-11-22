"""Compare the exact prefix-key sets, including ties, against brute force."""
import ctypes
from dataclasses import replace
from pathlib import Path
from random import Random
import sys

from cf1583_worker import prefix_packet
from cs1590_toys import SEED, trials
from ep1610_solve import enumerate_prefix
from fm1577_common import write
from fm1577_toys import key_signature, packet
from lg1603_worker import restrict
from wd1579_toys import oracle


def check(mode, output):
    rng = Random(SEED)
    results = []
    for n in (5, 6, 7):
        for label, case, candidates in trials(n, rng):
            data = prefix_packet(packet(case))
            case = replace(case, ciphertext=data["ciphertext"], crib=data["crib"])
            expected = oracle(case, candidates)
            last = {}
            keys = enumerate_prefix(mode, data, case, exhaust=True, publish=last.update)
            actual = [key_signature(key) for key in keys]
            assert len(actual) == len(expected) and set(actual) == expected, (mode, n, label)
            details = last.get("details", {})
            results.append(dict(n=n, label=label, keys=len(actual),
                                return_clauses=details.get("return_clauses", 0),
                                displaced_branches=last.get("preferred_branches") or 0,
                                delayed_links=details.get("early", {}).get("delayed_links", 0)))
    assert len(results) == 84
    write(output, dict(status="PASS", mode=mode, seed=SEED, cases=len(results),
                       prefix_keys=sum(row["keys"] for row in results),
                       impossible=sum(not row["keys"] for row in results),
                       exercised=sum(any(row[k] for k in ("return_clauses", "delayed_links"))
                                     for row in results),
                       displaced_branches=sum(row["displaced_branches"] for row in results),
                       rows=results))


if __name__ == "__main__":
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    output, _, mode = sys.argv[1:]
    output = Path(output)
    restrict([output, output.with_suffix(".json.tmp")])
    check(mode, output)
