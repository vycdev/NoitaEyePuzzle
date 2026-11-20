"""Load an explicit reader layout before entering a frozen or empty-emission-guarded union engine."""
from pathlib import Path
import sys

from cl1466_engine import load_case
from sc1409_replay_io import read
from sc1409_replay_sat import awake


def main():
    started = awake()
    arm, packet, root, output, deadline, limit, invoked = sys.argv[1:]
    if arm == "lazy":
        from kn25_1493_lazy import solve
        mode = "adaptive"
    else:
        assert arm == "eager"
        from ro25b_eager import solve
        mode = "E+P"
    solve(load_case(packet), read(root), Path(output), float(deadline), int(limit),
          started, float(invoked), mode)


if __name__ == "__main__":
    main()
