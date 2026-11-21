"""Run frozen E+P with zero or more copy ties and meter its first legal certificate."""
from pathlib import Path
import sys
from time import process_time
from unittest.mock import patch

import ct1544_worker as frozen
import kn25_1493_eager as eager
import tc1549_worker as core


def solve(packet, root, output, stop, launched, ties):
    original_write = eager.write
    first_cpu = None

    def metered_snapshot(path, snapshot):
        nonlocal first_cpu
        if snapshot["certificates"] and first_cpu is None:
            first_cpu = process_time()
        snapshot["first_certificate_cpu_seconds"] = first_cpu
        original_write(path, snapshot)

    with (patch.object(core, "WORK", Path(".")), patch.object(frozen, "load_case", core.local_case),
          patch.object(eager, "write", metered_snapshot)):
        frozen.solve(packet, root, output, float(stop), float(launched), None if ties == "-" else ties)


if __name__ == "__main__":
    solve(*sys.argv[1:])
