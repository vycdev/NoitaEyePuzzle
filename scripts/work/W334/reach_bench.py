"""Check a compiled state-reachability verifier against the sealed wider census."""

import importlib.util
import json
from pathlib import Path
from time import perf_counter
from unittest.mock import patch

from cohort import GEN, RESULTS
from lift import cpu_now
from packets316 import ANCHOR, LABELS, digest, dump, read, utc
from verify316 import streaming_tapes

spec = importlib.util.spec_from_file_location("w334_widen", Path(__file__).with_name("widen.py"))
widen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(widen)
NATIVE = GEN / "radius_reach"


def main():
    out = RESULTS / "reach_cost.json"
    widen.primary.require_absent(out)
    sources, _ = widen.verify_freeze()
    packet_bodies = {p["id"]: p["bodies"] for _, packets, _ in sources for p in packets}
    seal = read(widen.DIRECTORY / "outputs_seal.json")
    path = widen.DIRECTORY / "outputs.json"
    widen.primary.check_digest(path, seal["sha256"])
    original = read(path)
    results = []
    start, wall = cpu_now(), perf_counter()
    for row in original:
        tapes = streaming_tapes(packet_bodies[row["id"]])
        centers = [r["center"] for r in row["centers"]]
        if not centers:
            continue
        began = cpu_now()
        with patch.object(widen, "NATIVE", NATIVE):
            reached = widen.native(tapes, centers, len(LABELS), ANCHOR)
        spent = cpu_now() - began
        expected = [r["all_survivors"] for r in row["centers"]]
        if json.dumps(reached) != json.dumps(expected):
            raise ValueError(f"compiled literal reachability changed the sealed survivor masks for {row['id']}")
        results.append({"id": row["id"], "memberships": row["menu"], "centers": len(centers),
                        "survivors": sum(len(v) for v in reached), "new_cpu": spent,
                        "original_python_cpu": row["census_cpu"]})
    total = sum(r["new_cpu"] for r in results)
    original_cpu = sum(r["original_python_cpu"] for r in results)
    result = {"utc": utc(), "root": seal, "native": digest(NATIVE), "source": digest(Path(__file__)),
              "native_source": digest(Path(__file__).with_name("radius_reach.cpp")), "new_cpu": total,
              "python_cpu": original_cpu, "speedup": original_cpu / total, "passed": original_cpu / total >= 5,
              "script_cpu": cpu_now() - start, "wall": perf_counter() - wall, "rows": results}
    dump(out, result)
    print({k: result[k] for k in ("python_cpu", "new_cpu", "speedup", "passed")}, flush=True)


if __name__ == "__main__":
    main()
