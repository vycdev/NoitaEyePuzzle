"""Compare every projected key with the independent step 1593 toy oracle."""
import ctypes
from dataclasses import replace
from pathlib import Path
from random import Random
import sys

from cf1583_worker import prefix_packet
from cg1426_pool import ProjectedModel
from ck1571_transport import CheckedCadical
from cs1590_toys import SEED, trials
from fm1577_common import replay, write
from fm1577_encoding import assumptions, build, witness
from fm1577_toys import key_signature, packet
from fm1577_worker import limit_reads
from fp1602_ports import PortMovePool
from sc1409_replay_sat import TRUE
from sc1409_sat import FixedValues
from wd1579_toys import oracle


def enumerate_keys(case, mode):
    with CheckedCadical() as solver:
        pool = (build(solver, case, "W4") if mode == "direct"
                else PortMovePool(solver, case, linked_plane=mode == "linked"))
        values = ProjectedModel(FixedValues(solver))
        keys = set()
        while solver.solve():
            key, _ = witness(pool, values)
            assert replay(packet(case), key, "W4") == len(case.crib)
            ident = key_signature(key)
            assert ident not in keys
            keys.add(ident)
            solver.add_clause([-lit for lit in assumptions(pool, key["q"], key["T"]) if lit != TRUE])
        return keys, pool.formula.counts()


def main(out):
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    output = Path(out)
    limit_reads([output, output.with_suffix(".json.tmp")])
    rng = Random(SEED)
    rows = []
    for n in (5, 6, 7):
        for label, case, candidates in trials(n, rng):
            clipped = prefix_packet(packet(case))
            prefix = replace(case, ciphertext=clipped["ciphertext"], crib=clipped["crib"])
            expected_full = oracle(case, candidates)
            expected_prefix = oracle(prefix, candidates)
            controls, counts = enumerate_keys(prefix, "direct")
            full_controls, full_counts = enumerate_keys(case, "direct")
            ports_prefix, port_prefix_counts = enumerate_keys(prefix, "ports")
            ports_linked, port_linked_counts = enumerate_keys(prefix, "linked")
            ports_full, port_full_counts = enumerate_keys(case, "ports")
            assert controls == ports_prefix == ports_linked == expected_prefix, (n, label, "prefix")
            assert full_controls == ports_full == expected_full, (n, label, "full")
            assert {(q, moves) for q, moves, _ in ports_full} <= {
                (q, moves) for q, moves, _ in ports_prefix}
            rows.append(dict(cards=n, label=label, candidates=len(candidates), prefix_keys=len(ports_prefix),
                             full_keys=len(ports_full), prefix_cnf=counts, direct_full_cnf=full_counts,
                             ports_prefix_cnf=port_prefix_counts, ports_linked_cnf=port_linked_counts,
                             ports_full_cnf=port_full_counts))
    assert len(rows) == 84 and sum(row["full_keys"] == 0 for row in rows) == 34
    write(output, dict(status="PASS", cases=len(rows), rows=rows, seed=SEED,
                       prefix_matching_keys=sum(row["prefix_keys"] for row in rows),
                       full_matching_keys=sum(row["full_keys"] for row in rows)))


if __name__ == "__main__":
    main(sys.argv[1])
