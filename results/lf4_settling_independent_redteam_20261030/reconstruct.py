#!/usr/bin/env python3
"""Rebuild frozen scientific carriers in a new empty owned directory.

Only the delivery clock is reset for a new replay session. Frozen physical law,
algorithms, caps, roots and expected scientific seals are unchanged. No original
receipt or source is overwritten. Producer code is never imported.
"""
import sys
sys.dont_write_bytecode = True
import argparse
from pathlib import Path
import redteam as rt
import compare as comparison


def rebuild_one(out, deck_engine):
    out.mkdir(parents=True, exist_ok=False)
    summaries = {}
    for n, a in rt.CELLS:
        rt.check_clock(f"replay_{out.name}_N{n}_A{a}")
        g = rt.build_literal(n, a, deck_engine=deck_engine)
        summaries[f"N{n}_A{a}"] = rt.emit_bundle(out/f"N{n}_A{a}", g)
    rt.write(out/"LIFT.json", rt.lift_check(out))
    rt.write(out/"WITNESS_TRACES.json", rt.traces(out))
    rt.write(out/"ALL_SUMMARIES.json", summaries)
    (out/"NUMERICAL_PROSE.txt").write_text("".join(rt.prose(s) for s in summaries.values()))
    rt.write(out/"SCIENCE_SEAL.json", rt.manifest(out))


def main(out):
    assert not out.exists(), "reconstruction destination must be empty/nonexistent"
    assert out.resolve().is_relative_to((rt.BASE/"generated").resolve())
    frozen = rt.read(rt.BASE/"FREEZE.json")
    assert rt.sha(rt.BASE/"redteam.py") == frozen["code_sha256"]
    assert rt.sha(rt.BASE/"PROTOCOL.md") == frozen["protocol_sha256"]
    # Historical task START is recorded in FREEZE; replay gets a fresh clock only.
    rt.START = rt.utc()
    out.mkdir(parents=True)
    began = rt.time.monotonic()
    physical = rt.physical_controls()
    assert physical == rt.read(rt.BASE/"CONTROLS.json")["physical"]
    controls = []
    for g in rt.fixtures():
        first, second = out/"fixtures"/g["name"], out/"fixtures_rebuild"/g["name"]
        rt.emit_bundle(first, g)
        rt.emit_bundle(second, rt.copy.deepcopy(g))
        assert rt.manifest(first) == rt.manifest(second)
        bad1, budget = [], [0]
        for v in range(len(g["states"])):
            word, _ = rt.map_product(rt.rows(g), v, g["N"], budget)
            bad1.append(word is not None)
        bad2, _ = rt.viable_permutation_bad(rt.rows(g), g["N"])
        assert bad1 == bad2
        controls.append(g["name"])
    faults = rt.fault_controls(out/"fixtures"/"finite_positive_bound", out/"mutations")
    rebuild_one(out/"locations", False)
    rebuild_one(out/"decks", True)
    first_manifest = rt.manifest(out/"locations")
    assert first_manifest == rt.manifest(out/"decks")
    assert rt.sha(out/"locations"/"SCIENCE_SEAL.json") == rt.sha(rt.BASE/"OWN_SCIENCE_SEAL.json")
    comparison.compare(out/"locations", out/"comparison")
    comparison.compare(out/"decks", out/"comparison_rebuild")
    assert rt.manifest(out/"comparison") == rt.manifest(out/"comparison_rebuild")
    assert rt.read(out/"comparison"/"COMPARISON.json") == rt.read(rt.BASE/"COMPARISON.json")
    receipt = dict(status="PASS", utc=rt.utc(), elapsed_seconds=rt.time.monotonic()-began,
                   only_replay_clock_reset=True, physical_counts=physical,
                   artificial_machines=controls, rehashed_semantic_faults=len(faults),
                   scientific_files_identical=len(first_manifest), comparisons_identical=True,
                   frozen_code_sha256=rt.sha(rt.BASE/"redteam.py"),
                   comparison_code_sha256=rt.sha(rt.BASE/"compare.py"),
                   reconstruction_code_sha256=rt.sha(Path(__file__)),
                   scientific_seal_sha256=rt.sha(out/"locations"/"SCIENCE_SEAL.json"),
                   owned_generated_bytes=rt.owned_size())
    assert receipt["owned_generated_bytes"] < rt.CAPS["storage"]
    rt.write(out/"RECONSTRUCTION_RECEIPT.json", receipt)
    print(rt.json.dumps(receipt), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    main(parser.parse_args().out)
