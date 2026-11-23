"""Single-threaded workers for proposal, oracle and exact puzzle search."""

from pathlib import Path
import os
import sys

from ft1578_runtime import read, write
from he1699_engine import ASSETS


def restrict(*paths):
    from fm1577_worker import limit_reads
    from wt1694_solver import limit_search_reads

    limit_search_reads(paths)
    limit_reads(paths)


def candidate(packet, root, output, spec):
    import numpy as np
    import he1699_engine as archive
    import wt1694_solver as original
    from ms1705_moves import prefix_assignment, smooth_start
    from ss1686_moves import prefix_hits

    case = original.stock.load_case(packet)
    original.BINARY = archive.ASSETS / "rank.dylib"
    soft = output.with_suffix(".npz")
    if spec["method"] == "archive":
        stats = original.smooth(case, soft)
        with np.load(soft, allow_pickle=False) as result:
            moves, q = result["moves"], result["q"].tolist()
        qmask = None
    else:
        moves, q, qmask, stats = smooth_start(case, read(root) if spec["root"] else None, spec)
        q = q.tolist()
        np.savez(soft, q=q, moves=moves)
    rankings, counts = original.NativeRanking().rows(case, moves)
    rows = [r[0] for r in rankings]
    for letter, fixed in case.moves.items():
        assert rows[letter] == fixed
    packet_data = read(packet)
    raw_hits = prefix_hits(packet_data, dict(q=q, T=rows))
    use_assignment = False
    if qmask is not None:
        reassigned, hits = prefix_assignment(original.adapt(case), case.readers, rows, qmask)
        use_assignment = hits > raw_hits
        if use_assignment:
            q = reassigned.tolist()
            assert hits == prefix_hits(packet_data, dict(q=q, T=rows))
    write(output, dict(q=q, T=rows, rankings=rankings, menu_counts=counts, stats=stats,
                       prefix_hits=hits if use_assignment else raw_hits,
                       rounded_name_hits=raw_hits, names_reassigned=use_assignment))


def start(packet, root, schedule, output, index):
    from ms1705_moves import archived  # Load dependencies before the file guard.

    restrict(packet, root, schedule, output, output.with_suffix(".json.tmp"),
             output.with_suffix(".npz"), ASSETS / "rank.dylib")
    spec = read(schedule)["starts"][index]
    candidate(packet, root, output, spec)


def run(action, *args):
    if action == "start":
        start(*map(Path, args[:-1]), int(args[-1]))
    elif action == "tiny":
        from ms1705_checks import tiny
        write(Path(args[0]), tiny())
    elif action == "oracle-names":
        from ms1705_oracle import fixed_names
        fixed_names(*map(Path, args))
    elif action == "oracle-admit":
        from ms1705_oracle import admit
        admit(*map(Path, args[:-3]), float(args[-3]), float(args[-2]), int(args[-1]))
    else:
        raise ValueError(action)


if __name__ == "__main__":
    run(*sys.argv[1:])
