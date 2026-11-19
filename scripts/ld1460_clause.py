"""Supply reader coordinates to the unchanged READSAT clamped solve."""
from pathlib import Path
import sys

from dataclasses import replace
from lf1458_refute import ClampedCase
from rs1455_solve import solve
from sc1409_replay_io import native_input, parse, read


def case_with_readers(packet, readers):
    return ClampedCase(**vars(parse(packet)), sites=tuple(readers))


def prepare_root(packet, readers, target):
    case = case_with_readers(packet, readers)
    widths = [sum(x is not None for x in row) for row in case.crib]
    prefix = replace(case, crib=[row[:n] for row, n in zip(case.crib, widths, strict=True)],
                     ciphertext=[row[:n] for row, n in zip(case.ciphertext, widths, strict=True)])
    native_input(prefix, target, 90)


if __name__ == "__main__":
    command, mode, packet, root, output, deadline, invoked, sites = sys.argv[1:]
    assert command == "solve"
    case = case_with_readers(packet, read(sites))
    solve(case, read(root), Path(output), float(deadline), float(invoked), mode, 0)
