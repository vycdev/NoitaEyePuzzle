"""Recompute each selected G1 score after sealing, independently of incremental paths."""

from time import process_time

from ft1578_runtime import ROOT, environment, pin, read, verify
from sl2033_model import Layout, Scorer, grade_reference, native
from sl2033_run import BUILD, OUT, WORK, checkpoint, clock, witness_audit
from sl2033_search import G1, checked


def audit():
    limit = clock(closeout=True)
    start = process_time()
    config = checked()
    seal, stage, inputs = (read(OUT / name) for name in
                           ("G1_SEAL.json", "STAGE2.json", "G1_PACKETS.json"))
    assert set(seal["outputs"]) == set(stage["rows"])
    dll = native(BUILD)
    checks = {}
    for tag, spec in seal["outputs"].items():
        clock(closeout=True)
        packet = read(ROOT / verify(inputs["packets"][tag])["path"])
        result = read(ROOT / verify(spec)["path"])
        if result["best_bits"] is None:
            continue
        bits = int(result["best_bits"], 16)
        grid = Layout(packet["ciphertext"])
        assert grid.legal(bits) and result["best_V"] == stage["rows"][tag]["best_V"]
        with Scorer(dll, grid, packet["move"], 27, limit) as scorer:
            val = scorer.load(bits)
            assert val == result["best_V"]
            if val == 0:
                witness_audit(scorer, bits)
        reference = grade_reference(grid, bits, packet["move"], result["witness"] is not None)
        assert val == reference
        checks[tag] = dict(V=val, decisions=grid.size, spaces=bits.bit_count(), output=pin(G1 / f"{tag}.sealed.json"))
    checkpoint("G1_AUDIT", status="PASS", checks=checks, cpu_s=process_time() - start,
               scripts=pin(ROOT / "scripts/sl2033_audit.py"), build=config["build"])


if __name__ == "__main__":
    environment(WORK / "tmp")
    audit()
