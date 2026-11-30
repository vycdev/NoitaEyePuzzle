"""Verify the pinned builds, replay both relabelings and check a new physical sheet."""

from itertools import pairwise
from random import Random
from unittest.mock import patch

import cd2089_run as generator
from cp2106_engine import verify_key
from ct2127_common import (OUT, SIZES, archived_crib, canonical, check, checkpoint,
                           opened_dev, packet, permutation, pin, pinned, rename, rename_witness,
                           setup, stage, write)
from ct2127_range import REFUTED, WarmWorker, snapshot
from dr2012_model import LENGTHS, replay
from ec2122_engine import mach_scale
from ft1578_runtime import read


def bridge(label, case, witness, size, archived, worker):
    original = archived_crib(witness)
    canonical_opening, first = canonical(original)
    random = permutation(label)
    cases = {}
    for name, mapping in (("original", dict(enumerate(range(27)))),
                          ("random", random), ("canonical", first)):
        opening = rename(original, mapping)
        test, bridge_map = canonical(opening)
        assert test == case["pattern"] == canonical_opening
        remapped = rename_witness(witness, mapping)
        physical_case = dict(case, width=size, pattern=opening)
        assert verify_key(physical_case, remapped)
        standardized = rename_witness(remapped, bridge_map)
        assert verify_key(dict(case, width=size), standardized)
        inverse = {v: k for k, v in bridge_map.items()}
        assert rename_witness(standardized, inverse) == remapped
        # A crib leaves some reader names anonymous. Compare their occupied
        # sites as a set and keep the exact supplied rename for full key replay.
        assert standardized["q"] == witness["q"]
        assert standardized["separator_row"] == witness["separator_row"]
        observed = set(sum(test, []))
        reference = rename_witness(witness, first)
        assert all(standardized["sites"][a] == reference["sites"][a] for a in observed)
        assert sorted(standardized["sites"][a] for a in range(27) if a not in observed) == sorted(
            reference["sites"][a] for a in range(27) if a not in observed)
        cases[name] = packet(case["ciphertext"], opening)
    assert cases["original"] == cases["random"] == cases["canonical"]
    range_rows = {name: worker.call(value) for name, value in cases.items()}
    signatures = {(r["status"], r.get("consistent_size")) for r in range_rows.values()}
    assert len(signatures) == 1 and all(row["status"] != REFUTED for row in range_rows.values())
    # The same canonical packet is the exact input of the released native run.
    # Bind each of its fixed-size outcomes, including all independent LRAT logs.
    proof_rows = {}
    assert set(map(int, archived["proofs"])) == set(SIZES)
    for width, row in archived["proofs"].items():
        if row["status"] == "KEYLESS":
            assert "s VERIFIED" in pinned(row["certificate"]["checker_log"]).read_text()
        proof_rows[width] = row["status"]
    assert proof_rows[str(size)] != "KEYLESS"
    return dict(range=range_rows, proof_states=proof_rows, identical_engine_packets=True,
                checked_proofs=sum(state == "KEYLESS" for state in proof_rows.values()),
                reencrypted=9, observed_classes=len(observed) - 1, recovered_size=size)


def known_key(witness, deadline):
    geometry = read(generator.GEOMETRY)
    rng = Random("ct2127/fresh-known-key")
    # Use the released synthetic crib as a fork template. The new tails and
    # all physical key components are independent draws.
    plaintext = [head + rng.choices(range(27), k=length - len(head))
                 for head, length in zip(archived_crib(witness), LENGTHS, strict=True)]
    with patch.object(generator, "check", lambda: check(deadline)):
        key, glyphs, draws = generator.draw_cipher(plaintext, "ct2127/fresh-known-key", "known", 16)
    assert generator.tree_ok(glyphs, geometry) and generator.tree_ok(plaintext, geometry)
    assert not any(a == b for row in glyphs for a, b in pairwise(row))
    assert replay(key, plaintext, glyphs) == LENGTHS
    data = dict(key=key, plaintext=plaintext, glyphs=glyphs, move_draws=draws)
    write(OUT / "KNOWN.json", data)
    return dict(size=16, bodies=9, cells=sum(LENGTHS), doubles=0, sheet=pin(OUT / "KNOWN.json"))


def main():
    deadline = stage("STAGE0", 1500)
    snapshot()
    assert abs(mach_scale() - 125 / 3) < 1e-12
    complete = {}
    with WarmWorker(deadline) as worker:
        for label, case, witness, size, archived in opened_dev():
            complete[label] = bridge(label, case, witness, size, archived, worker)
    report = known_key(witness, deadline)
    checkpoint("STAGE0", status="PASS", disk_free_bytes=check(deadline), watchdog_ticks_to_ns=mach_scale(),
               relabel_bridge=complete, known_round_trip=report)


if __name__ == "__main__":
    setup()
    try:
        main()
    except Exception as error:
        checkpoint("STAGE0_ERROR", status="STOPPED", reason=f"{type(error).__name__}: {error}")
        raise
