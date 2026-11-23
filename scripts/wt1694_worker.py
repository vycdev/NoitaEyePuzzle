"""Single-threaded child entry points for the synthetic whole-text runs."""
import ctypes
import json
import os
from pathlib import Path
import sys


def main():
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    job, *args = sys.argv[1:]
    if job == "compile":
        os.execvp("clang++", ["clang++", "-O3", "-std=c++17", *args])

    if job == "exec":
        os.execv(args[0], args)

    import numpy as np
    from ft1578_runtime import awake, read, write
    from wt1694_solver import NativeRanking, limit_search_reads, search, smooth, stock

    if job == "toy":
        from wt1694_checks import toys
        write(args[0], toys())
    elif job == "keyed":
        from wt1694_checks import exact_key
        variant, packet, root, answer, control, output = args
        result = exact_key(stock.load_case(packet), read(root), read(answer),
                           variant, json.loads(control))
        write(output, result)
    elif job == "smooth":
        packet, soft, output = map(Path, args)
        limit_search_reads([packet, soft, output, output.with_suffix(".json.tmp")])
        before = awake()
        stats = smooth(stock.load_case(packet), soft)
        write(output, dict(status="PASS", duration=awake() - before, **stats))
    elif job == "search":
        variant, packet, root, soft, arm, deadline, dest, parent = args
        output = Path(dest)
        limit_search_reads([packet, root, soft, output, output.with_suffix(".json.tmp")])
        search(stock.load_case(packet), read(root), variant, soft, arm,
               float(deadline), output, int(parent))
    elif job == "ranks":
        packet, soft, answer, output = args
        case, truth = stock.load_case(packet), read(answer)
        with np.load(soft, allow_pickle=False) as data:
            ranks, counts = NativeRanking().rows(case, data["moves"], mode=2, target=truth["T"])
        write(output, dict(status="PASS", ranks=ranks, counts=counts))
    else:
        raise ValueError(job)


if __name__ == "__main__":
    main()
