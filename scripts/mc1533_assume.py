"""Expose existing move selectors and apply assumptions to frozen E+P."""
from inspect import getsource
from pathlib import Path
import sys
from unittest.mock import patch

import kn25_1493_eager as eager
import sc1409_sat as stock
from sc1409_replay_io import read
from sc1409_replay_sat import FALSE, TRUE, key_variables
from tp1488_types import move_type

TYPE_NAMES = ("identity", "3-cycle", "two swaps")


def selector_builder():
    # Preserve every existing allocation, clause and phase. The only change
    # stores the already allocated literals on their owning permutation.
    source = getsource(key_variables)
    marker = "        formula.exactly_one([identity, triangle, swaps])"
    assert source.count(marker) == 1
    source = source.replace(marker, "        move.type_literals = (identity, triangle, swaps)\n" + marker)
    namespace = dict(key_variables.__globals__)
    exec(compile(source, "<frozen key_variables with selector references>", "exec"), namespace)
    return namespace["key_variables"]


def literals(encoding, pins):
    selected = []
    size = encoding.case.n
    for letter, value in pins:
        move = encoding.moves[letter]
        if isinstance(value, list):
            selected.extend(move.inverse[new].get((old + 1) % size, FALSE)
                            for new, old in enumerate(value))
        elif hasattr(move, "type_literals"):
            selected.append(move.type_literals[value])
        else:
            row = [(old - 1) % size for old in move.selected(set(), inverse=True)]
            selected.append(TRUE if move_type(row) == value else FALSE)
    return list(dict.fromkeys(lit for lit in selected if lit != TRUE))


def solve(case, root, dest, deadline, limit, started, invoked, seed, pins):
    assumptions = []
    base = eager.Cadical300
    build = eager.build

    class Pinned(base):
        def solve_limited(self, **kwargs):
            return super().solve_limited(assumptions=assumptions, **kwargs)

    def bound(solver, *args):
        encoding = build(solver, *args)
        if encoding.names is not None:
            assumptions.extend(literals(encoding, pins))
        return encoding

    with (patch.object(stock, "key_variables", selector_builder()),
          patch.object(eager, "Cadical300", Pinned),
          patch.object(eager, "build", bound),
          patch.object(eager, "SEED", seed)):
        eager.solve(case, root, dest, deadline, limit, started, invoked, "E+P")


if __name__ == "__main__":
    started = eager.awake()
    packet, root, dest, deadline, limit, invoked, seed, pins = sys.argv[1:]
    solve(eager.load_case(packet), read(root), Path(dest), float(deadline), int(limit),
          started, float(invoked), int(seed), read(pins))
