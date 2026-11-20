"""Run the frozen hybrid search with a 31-card synthetic puzzle packet."""
from pathlib import Path
import sys

from hy1497_case import load_case
from hy1497_engine import search
from hy1497_formula import awake
from hy1497_io import read


if __name__ == "__main__":
    started = awake()
    packet, root, output, deadline, limit, invoked, arm = sys.argv[1:]
    case = load_case(packet)
    assert (case.n, case.a) == (31, 27)
    assert case.readers == [31 * x // 27 for x in range(27)]
    search(case, read(root), Path(output), float(deadline), int(limit), started, float(invoked), arm)
