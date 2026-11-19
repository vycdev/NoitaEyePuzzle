"""Run the baseline or the exact compact clause variant on a synthetic packet."""
from dataclasses import dataclass
from pathlib import Path
import sys

import cs1464_engine as baseline
from sc1409_replay_io import Case, parse, read
from sc1409_replay_sat import awake


@dataclass
class LayoutCase(Case):
    sites: list

    @property
    def readers(self):
        return self.sites


def load_case(packet):
    if Path(packet).suffix != ".json":
        return parse(packet)
    packet = read(packet)
    return LayoutCase(**(packet | {field: dict(packet[field]) for field in ("moves", "names")}))


if __name__ == "__main__":
    started = awake()
    command, packet, root_path, output, deadline, limit, invoked, mode = sys.argv[1:]
    assert command == "solve"
    case, root = load_case(packet), read(root_path)
    args = case, root, Path(output), float(deadline), int(limit), started, float(invoked)
    if mode == "profile":
        from cl1466_profile import run
        run(*args)
    else:
        if mode == "lean":
            from cl1466_lean import lean_layout
            baseline.layout = lean_layout
        else:
            assert mode == "old"
        baseline.solve(*args, "adaptive")
