"""Check whether wider rankings of unchanged weights would contain absent move rows."""

import ctypes as ct
import resource
import sys
from time import process_time

import numpy as np

from ft1578_runtime import ROOT, environment, free_disk, read
from se1731_panel import checked, confirm_pushed
from wl1796_run import OUT, WORK, checkpoint, remaining
from wr1784_rule import bans


def wider_menu(tag):
    assert tag in {"opened-en0", "opened-fi0"}
    assert remaining() > 600
    free_disk()
    assert read(OUT / "STAGE1.json")["grades"][tag]["status"] == "MISS"
    decision = OUT / f"DECISION_{tag}.json"
    assert confirm_pushed(decision) == read(OUT / "STAGE1.json")["decision_commits"][tag]
    oracle = read(OUT / f"ORACLE_{tag}.json")
    missing = oracle["absent_from_all_menus"]
    if not missing:
        return
    path = OUT / f"WIDER_{tag}.json"
    assert not path.exists()
    budget = 120
    resource.setrlimit(resource.RLIMIT_CPU, (budget + 5, budget + 5))
    start = process_time()
    packet = read(checked(read(decision)["packet"]))
    answer = read(checked(read(OUT / "OPENED_PACKETS.json")["answers"][tag]))
    variants = read(WORK / "solve/proposals-opened.json")[tag]
    limits = read(OUT / "OPENED_PROTOCOL.json")["fixed_starts"]
    asset = next(spec for spec in read(OUT / "BUILD.json")["assets"]
                 if spec["path"].endswith("/sound-rank.dylib"))
    native = ct.CDLL(str(checked(asset))).w83_rank
    ints = np.ctypeslib.ndpointer(np.intc, flags="C_CONTIGUOUS")
    doubles = np.ctypeslib.ndpointer(np.float64, flags="C_CONTIGUOUS")
    native.argtypes = [ct.c_int, ct.c_int, ct.c_int, ints, ct.c_int,
                       ct.c_int, doubles, ct.c_int, ints]
    native.restype = ct.c_int
    n, a, sites = (packet[k] for k in ("n", "a", "sites"))
    forbid = bans(packet["crib"], packet["ciphertext"], a)
    width = 512
    buffer = np.empty((width, n), dtype=np.intc)
    found = {x: {} for x in missing}
    baseline_only = {x: {} for x in missing}
    checked_rows = 0
    for index in limits:
        with np.load(checked(variants[str(index)]["soft"]), allow_pickle=False) as archive:
            weights = archive["moves"]
        for x in missing:
            occupied = np.asarray([sites[y] for y in forbid[x]], dtype=np.intc)
            probabilities = np.ascontiguousarray(weights[x], dtype=np.float64)
            count = native(n, 4, x, occupied, len(occupied), (sites[x] - 1) % n,
                           probabilities, width, buffer)
            assert count == width
            row = np.asarray(answer["T"][x], dtype=np.intc)
            hits = np.flatnonzero(np.all(buffer[:count] == row, axis=1))
            if len(hits):
                rank = int(hits[0]) + 1
                # The continuation may promote other rows ahead of top-ranked
                # moves. Distinguish that effect from widening the score cutoff.
                match = baseline_only if rank <= 128 else found
                match[x][index] = rank
            checked_rows += 1
            if process_time() - start >= budget or remaining() <= 420:
                break
        else:
            continue
        break
    return checkpoint(path.stem, status="COMPLETE" if checked_rows == len(missing) * len(limits) else "CAPPED",
                      diagnostic_only=True, budget_cpu_seconds=budget, cpu_seconds=round(process_time() - start, 6),
                      rankings_checked=checked_rows, wider_menu_limit=width, extra_ranks_129_to_512=found,
                      ranks_already_within_128=baseline_only,
                      absent_rows_added=[x for x, evidence in found.items() if evidence],
                      regraded_cases=0)


if __name__ == "__main__":
    environment(WORK / "tmp")
    wider_menu(sys.argv[1])
