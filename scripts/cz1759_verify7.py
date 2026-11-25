"""Finish the seven-card check against the complete literal key census."""

from pathlib import Path
import sys
from time import process_time

from cz1759_worker import check_limit


def compare(output):
    from pysat.solvers import Solver

    from cz1759_model import encode, fixed_key, physical_windows
    from cz1759_packets import WORK
    from ft1578_runtime import environment, read, write
    from zr1750_data import keys, witness

    environment(WORK / "cache")
    folder = WORK / "packets"
    packet = read(folder / "tiny-7.packet.json")
    planted = read(folder / "tiny-7.key.json")
    windows = read(folder / "tiny-7.windows.json")
    oracle = set(keys(packet, folder / "tiny-7.brute.bin"))
    assert len(oracle) == 3469
    candidates = [(witness(packet, *key), key) for key in sorted(oracle)]
    checks = []
    for name, active in (("plain", []), ("copied", windows)):
        start = process_time()
        admitted = 0
        with Solver(name="cd195") as solver:
            formula = encode(solver, packet, active)
            for truth, identity in candidates:
                text = truth["plaintext"]
                expected = all(text[i][s:s + w] == text[j][t:t + w] for i, s, j, t, w in active)
                assert expected == (not physical_windows(packet, truth, active))
                valid = solver.solve(assumptions=fixed_key(formula, truth))
                assert valid == expected, identity
                admitted += valid
            assert solver.solve(assumptions=fixed_key(formula, planted))
        checks.append(dict(arm=name, keys=admitted, checked=len(oracle),
                           planted_admitted=True, cpu_seconds=round(process_time() - start, 6)))
    write(output, checks)


def resume():
    import cz1759_run as run
    from cz1759_packets import load

    run.setup()
    rt = run.rt
    assert not (run.OUT / "STAGE0.json").exists()
    start = run.RUNS / "tiny-7-oracle.log"
    assert start.read_text().splitlines()[-1] == "13744080000 3469"
    run.checkpoint("STAGE0_RECOVERY_START", status="RUNNING",
                   capped=dict(label="tiny-7", worker_cpu_seconds=120.102025,
                               awake_seconds=128.355506, returncode=-27,
                               configured_cpu_seconds=120),
                   reason="Independent SAT census capped. Compare SAT membership of every key from the complete literal census, with both formulas unchanged.",
                   code=rt.pin(Path(__file__)), free_bytes=rt.free_disk())
    receipt = run.RUNS / "tiny-7-census-membership.json"
    timing = run.child("tiny-7-census-membership", 300, [
        sys.executable, "-B", Path(__file__), str(run.BIN / "footprint.dylib"),
        str(run.MEMORY), receipt,
    ])
    assert f"FOOTPRINT_ACTIVE {run.MEMORY}" in (
        run.RUNS / "tiny-7-census-membership.log").read_text()
    folder = run.WORK / "packets"
    tiny = rt.read(run.OUT / "TINY.json")["cases"]
    assert [row["cards"] for row in tiny] == [5, 6]
    tiny.append(dict(cards=7, seed=run.seed("tiny/7"), candidates=13744080000,
                     method="SAT membership of all keys from the complete independent literal census",
                     exactness=rt.read(receipt), worker=timing,
                     oracle_log=rt.pin(start), packet=rt.pin(folder / "tiny-7.packet.json"),
                     key=rt.pin(folder / "tiny-7.key.json"), windows=rt.pin(folder / "tiny-7.windows.json"),
                     oracle_keys=rt.pin(folder / "tiny-7.brute.bin")))
    run.checkpoint("TINY", status="PASS", cases=tiny)

    packets = rt.read(run.OUT / "PACKETS.json")
    memberships = []
    for row in [r for r in packets["cases"] if r["kind"] == "plant"] + [packets["seven"]]:
        label = row["label"]
        result, timing = run.worker(f"{label}-membership", "membership", *(
            rt.ROOT / row[f]["path"] for f in ("packet", "detected", "key")))
        assert result["without"]["admitted"]
        assert result["with_windows"]["admitted"] == (not row["detector_key_conflicts"])
        memberships.append(dict(label=label, **result, worker=timing))

    seven = packets["seven"]
    true_windows = run.RUNS / "7-known.planted.json"
    rt.write(true_windows, load(seven["windows"])["planted"])
    result, timing = run.worker("7-known-planted", "membership",
                                rt.ROOT / seven["packet"]["path"], true_windows,
                                rt.ROOT / seven["key"]["path"])
    assert result["without"]["admitted"] and result["with_windows"]["admitted"]
    rejected = [r["label"] for r in memberships if not r["with_windows"]["admitted"]]
    run.checkpoint("STAGE0", status="STOP" if rejected else "PASS", rejected_plants=rejected,
                   tiny=[5, 6, 7], memberships=memberships,
                   seven_planted_windows=dict(**result, worker=timing))
    if not rejected:
        run.stage1()


if __name__ == "__main__":
    if sys.argv[1:] == ["--resume"]:
        resume()
    else:
        library, limit, output = sys.argv[1:]
        check_limit(library, int(limit))
        compare(output)
