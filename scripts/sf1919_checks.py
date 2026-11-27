"""Check sparse rounds and their cores against every legal key on tiny decks."""
from itertools import chain
from unittest.mock import patch

import cg1914_toys
from cg1914_solver import ROUND_WIDTH, distinct_pairs
from ft1578_runtime import awake, read, verify
from jm1896_toys import encode, exhaustive, legal_moves
from sf1919_intake import begin, checkpoint, receipt, setup
from sf1919_solver import run
from wr1784_rule import bans, row_legal

archived_check = cg1914_toys.checked


def qualify():
    begin("STAGE1_TOYS")
    bridge = verify(read(receipt("STAGE0"))["prior_freeze"])
    bridge = verify(read(bridge["path"])["deadline_bridge"])["path"]
    records = []

    def checked(packet, menus, text):
        old = archived_check(packet, menus, text)
        n, a = packet["n"], packet["a"]
        moves = legal_moves(n)
        observed = bans(packet["crib"], packet["ciphertext"], a)
        domains = [[row for row in moves if row_legal(row, x, packet["sites"], n, observed[x])]
                   for x in range(a)]
        keys = exhaustive(packet, domains)
        missing = {key: {x for x, row in enumerate(key[1]) if list(row) not in menus[x]} for key in keys}

        def admissible(held):
            held = set(held)
            return {key for key in keys if held.isdisjoint(missing[key])}

        mask = [[int(x is not None) for x in line] for line in packet["crib"]]
        rank = distinct_pairs(packet, mask)
        outcome = run(packet, menus, mask, 30, awake() + 100, bridge)
        held = set(range(a))
        for row in outcome["rounds"]:
            assert set(row["assumed"]) == held
            if row["status"] == "LEGAL_KEY":
                assert admissible(held)
                continue
            assert row["status"] == "UNSAT" and not admissible(held)
            core = set(row["raw_core"])
            assert core <= held and not admissible(core)
            for deletion in row["deletion"]:
                trial = core - {deletion["row"]}
                assert deletion["row"] in core
                if admissible(trial):
                    assert deletion["result"] == "LEGAL_KEY"
                else:
                    assert deletion["result"] == "UNSAT"
                    core = set(deletion["proof_core"])
                    assert core <= trial and not admissible(core)
            assert core == set(row["core"])
            assert all(admissible(core - {x}) for x in core)
            expected = sorted(core, key=lambda x: (rank[x], x))[:ROUND_WIDTH]
            assert row["released"] == expected
            held.difference_update(expected)

        key = outcome.get("key")
        assert outcome["status"] == ("LEGAL_KEY" if keys else "PROVED_KEYLESS")
        assert bool(key) == bool(old["full_keys"]) and len(keys) == old["full_keys"]
        if key:
            assert (tuple(key["q"]), tuple(map(tuple, key["T"]))) in admissible(held)
            assert encode(key["plaintext"], key["q"], key["T"], packet["sites"]) == packet["ciphertext"]
        compact = [{k: row[k] for k in ("status", "raw_core", "core", "released") if k in row}
                   for row in outcome["rounds"]]
        records.append(dict(keys=len(keys), reference_rounds=old["rounds"], reference_releases=old["releases"],
                            sparse_rounds=compact, minimum_releases=old["minimum_releases"],
                            checks=sum(len(row.get("deletion", ())) for row in outcome["rounds"]),
                            used_lazy_suffix=any(any(x is None for x in line[:count])
                                                 for row in outcome["rounds"]
                                                 for line, count in zip(packet["crib"],
                                                     row["main"].get("lengths", []))),
                            verdict=outcome["status"]))
        return old

    backend = cg1914_toys.backend()
    with patch.object(cg1914_toys, "checked", checked):
        baseline = cg1914_toys.checks()
    assert len(records) >= 50 and baseline["total_decks"] == 50
    assert any(row["used_lazy_suffix"] for row in records)
    assert {2, 3} <= {row["minimum_releases"] for row in records}
    checkpoint("TOYS", status="PASS", backend=backend, original_cohort=baseline, cases=records,
               comparisons=len(records), sparse_rounds=len(list(chain.from_iterable(
                   row["sparse_rounds"] for row in records))),
               deletion_checks=sum(row["checks"] for row in records),
               keyless=sum(not row["keys"] for row in records))


if __name__ == "__main__":
    setup()
    qualify()
