"""One capped, restartable SAT sweep over a single practice packet."""
from pathlib import Path
import re
import sys
from time import process_time

from jc1962_cases import replay
from jl1966_cases import at_zero
from lc2045_cubes import search, split
from lc2045_runtime import BUILD, pin, read, utc, write
import mf1956_worker as guard


def sweep(packet_path, directory, budget, stop_at_key, fair=False):
    started = process_time()
    case = at_zero(read(packet_path))
    token, bands = split(case)
    spec = dict(packet=pin(packet_path), token=token, bands=bands,
                cpu_cap=budget, stop_at_key=stop_at_key, fair=fair)
    manifest = directory / "MANIFEST.json"
    if manifest.exists():
        assert {"fair": False, **read(manifest)} == spec
    else:
        write(manifest, spec)

    paths = [directory / f"cube-{i:02d}.json" for i in range(1, len(bands) + 1)]
    previous = read(directory / "PROGRESS.json") or {}
    results = [read(path) for path in paths]
    total_closed_cpu = sum(row["cpu_seconds"] for row in results if row is not None)
    if all(row is not None for row in results) or any(
        row is not None and ((row["status"] == "CAPPED" and not fair) or (stop_at_key and row["status"] == "KEY"))
        for row in results
    ):
        return
    # A killed session can lose at most one heartbeat interval of CPU accounting.
    # Charge that interval conservatively; closed cube costs are already durable.
    prior_cpu = max(total_closed_cpu, previous.get("sheet_cpu_seconds", 0))
    if previous.get("active_rank") is not None:
        prior_cpu += 5
    deadline = started + max(0, budget - prior_cpu)
    last_status_at = -5
    progress = directory / "PROGRESS.json"

    def heartbeat(active=None, force=False):
        nonlocal last_status_at
        cpu = process_time() - started
        if force or cpu - last_status_at >= 5:
            write(progress, dict(active_rank=active, sheet_cpu_seconds=round(prior_cpu + cpu, 6),
                                 closed_ranks=[i for i, row in enumerate(results, 1) if row is not None],
                                 utc=utc()))
            last_status_at = cpu

    for rank, (band, path) in enumerate(zip(bands, paths, strict=True), 1):
        existing = results[rank - 1]
        if existing is not None:
            if existing["status"] == "KEY":
                assert existing["witness"]["sites"][token] in band
                assert replay(case, existing["witness"]) == len(case["ciphertext"])
            continue
        if process_time() >= deadline:
            break
        attempts = directory / f"attempts-{rank:02d}.json"
        write(attempts, (read(attempts) or []) + [dict(utc=utc())])
        heartbeat(rank, force=True)
        now = process_time()
        cap = now + (deadline - now) / (len(bands) - rank + 1) if fair else deadline
        result = search(case, token, band, cap, lambda: heartbeat(rank))
        assert result["status"] in {"KEY", "UNSAT", "CAPPED"}
        write(path, dict(rank=rank, **result))
        results[rank - 1] = result
        heartbeat(force=True)
        if (result["status"] == "CAPPED" and not fair) or (stop_at_key and result["status"] == "KEY"):
            break
    heartbeat(force=True)


if __name__ == "__main__":
    packet, directory, budget, stop_at_key, *mode = sys.argv[1:]
    assert re.fullmatch(r"[01]", stop_at_key)
    guard.WORK = BUILD
    guard.check_limit()
    assert mode in ([], ["fair"])
    sweep(Path(packet), Path(directory), float(budget), stop_at_key == "1", bool(mode))
