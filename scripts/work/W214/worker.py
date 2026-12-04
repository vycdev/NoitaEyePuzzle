"""Solve one opaque W214 packet using trained counts and the frozen cutoff."""

import argparse
from pathlib import Path

from core import read, write
from solve import budgeted_solve, compile_models


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("models", type=Path)
    parser.add_argument("packets", type=Path)
    parser.add_argument("packet_id")
    parser.add_argument("cutoff", type=float)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    model = compile_models(read(args.models))
    packet = read(args.packets)["packets"][args.packet_id]
    if packet is None:
        result = {"status": "generation incomplete", "tail_survivors": None,
                  "candidates": [], "offered": False, "cpu_seconds": 0}
    else:
        result = budgeted_solve(packet, model, args.cutoff)
    write(args.output, result)


if __name__ == "__main__":
    main()
