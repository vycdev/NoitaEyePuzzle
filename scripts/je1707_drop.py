"""Run the stock exact puzzle search with named proposal rows left free."""

import argparse
from pathlib import Path
from unittest.mock import patch

import ss1686_worker as stock


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("packet", "root", "proposal", "bridge", "freeze", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("started", type=float)
    parser.add_argument("cap", type=float)
    parser.add_argument("parent", type=int)
    parser.add_argument("drop", type=int, nargs="+")
    args = parser.parse_args()
    dropped = set(args.drop)
    assert len(dropped) == len(args.drop) and 1 <= len(dropped) <= 2
    frequency = stock.frequency

    def remaining(packet):
        ordered, counts = frequency(packet)
        assert dropped <= set(ordered[:8])
        return [row for row in ordered[:8] if row not in dropped], counts

    args.arm = "P"
    args.width = 8 - len(dropped)
    with patch.object(stock, "frequency", remaining):
        stock.exact(args)


if __name__ == "__main__":
    main()
