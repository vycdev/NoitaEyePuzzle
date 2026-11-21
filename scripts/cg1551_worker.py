"""Answer-free adapter for the frozen core-tied Noita practice solver."""
from pathlib import Path
import sys
from unittest.mock import patch

import ct1544_worker as frozen
import tc1549_worker as core


def solve(packet, root, output, stop, launched, ties):
    # The export's relative assets directory is the only scoring-table location.
    with patch.object(core, "WORK", Path(".")), patch.object(frozen, "load_case", core.local_case):
        frozen.solve(packet, root, output, float(stop), float(launched), ties)


if __name__ == "__main__":
    solve(*sys.argv[1:])
