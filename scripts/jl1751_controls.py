"""Check the opened inputs and run the two 760-letter copy-window controls."""

from pathlib import Path

from jl1751_packets import NULL_SEEDS, ROOT_LIB, null_case, roots
from jl1751_run import (PRIOR, REPORT, checkpoint, deadline, digest, pair, pin, read,
                        run_joint)


def stage0():
    end = deadline()
    replay = read(REPORT / "REGRESSION.json")
    protocol = read(PRIOR / "SEALED_PROTOCOL.json")
    for entry in (*protocol["code"], *protocol["assets"], protocol["native_sat"]):
        assert pin(Path(entry["path"])) == {k: entry[k] for k in ("bytes", "sha256")}, entry["path"]
    assert replay["status"] == "PASS"
    sealed_files = read(REPORT / "STAGE0_START.json")["protected"]["unopened"]
    checkpoint("STAGE0", status="PASS", end_awake=end, regression_sha256=digest(REPORT / "REGRESSION.json"),
               frozen_code_and_asset_pins=len(protocol["code"]) + len(protocol["assets"]) + 1,
               unopened_published_pins=len(sealed_files),
               ledger_audit=dict(
                   files=["notes/IDEAS.md", "data/research-map.json", "notes/EYE_FACTS.md",
                          "results/jointpair_1746_20261124/PRIOR.md", "notes/TC2DEC_20261107.md"],
                   result="No matching synthetic L1249 decoder null found. Step 1165's copy-preserving parent "
                          "nulls tested TC2 legality at Eye horizons, a different comparison.",
                   shuffle_preserved="Crib positions and letters, the crib-prefix glyphs, fixed background "
                                     "positions and per-message glyph counts, with zero adjacent repeats.",
                   shuffle_broke="Copy-window glyph relabellings. No repair branch admitted the shuffled "
                                 "packet and the proof finished before the exact key formula."))


def stage1():
    end = deadline()
    checkpoint("STAGE1_START", status="RUNNING", end_awake=end, workers=1,
               search_cpu_seconds=1200, seeds={k: v for k, v in NULL_SEEDS.items() if k.endswith("760")},
               search_priors="Frozen unrestricted joint formula with no key proposal for out-of-law controls.",
               root_law="Recompute L1249 prefix domains from null ciphertext. Independently search full formula "
                        "with sound unpruned domains if root export rejects or caps.",
               stop_rule="A legal L1249 witness on either null ends the ladder.",
               code={str(p): pin(p) for p in [Path(__file__), Path("scripts/jl1751_run.py"),
                                             Path("scripts/jl1751_packets.py"), ROOT_LIB,
                                             Path("scripts/jp1746_solver.py"), Path("scripts/jp1746_model.py")]})
    intake = read(PRIOR / "OPENED_INPUTS.json")
    parent, _ = pair(intake, "en0")
    answer = Path(intake["commitments"]["en0"]["path"])
    assert digest(answer) == intake["commitments"]["en0"]["sha256"]
    inputs = {}
    for kind in ("near", "far"):
        label = f"{kind}-760"
        paths, checks = null_case(label, parent, answer, kind, NULL_SEEDS[label])
        inputs[label] = (paths, checks | roots(paths, planted=False))
    checkpoint("NULL760_INPUTS", status="ROUNDED_TRIPS_PASSED",
               controls={label: record for label, (_, record) in inputs.items()})
    cases = {}
    for label, (paths, _) in inputs.items():
        end = deadline()
        result, key = run_joint(label, *paths[:2], None, 1200, end)
        cases[label] = result
        checkpoint("STAGE1_PROGRESS", status="RUNNING", cases=cases)
        if key is not None:
            return checkpoint("STAGE1", status="LEGAL_NULL_KEY", cases=cases)
        assert result["status"] in {"PROVED_KEYLESS", "CAPPED"}, result["status"]
    return checkpoint("STAGE1", status="PASS", cases=cases)


if __name__ == "__main__":
    stage0()
    stage1()
