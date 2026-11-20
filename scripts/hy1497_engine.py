"""Mix eager deck routes with lazy replay in the 29-card synthetic puzzle."""
from functools import partial
from pathlib import Path
import sys

from hy1497_case import load_case
from hy1497_formula import awake
from hy1497_io import read
from hy1497_paths import add_prefix_paths
from hy1497_pool import MeteredFormula, solve
from hy1497_transport import compact_layout

EAGER_MESSAGES = {"H59": (4, 5, 6, 7, 8), "H14": (0, 1, 2, 3)}


def materialize(encoding, arm):
    if encoding.names is None:
        return
    # B preserves the lazy engine's reset prefix and first hidden emission.
    encoding.prepare("B")
    for index in EAGER_MESSAGES[arm]:
        path = encoding.paths[index]
        encoding.extend(path, len(path) - 1)
    assert all(edge in encoding.letters for index in EAGER_MESSAGES[arm]
               for edge in encoding.paths[index][1:])


def build(solver, case, root, arm, formula_type=MeteredFormula):
    encoding_type, arguments, _, _, _ = compact_layout("adaptive", case, root)
    formula = formula_type(solver)
    encoding = encoding_type(formula, case, root, *arguments)
    materialize(encoding, arm)
    # The E+P prefix paths use only known readings, in both message groups.
    add_prefix_paths(encoding, root)
    return encoding


def search(case, root, output, deadline, limit, started, invoked, arm):
    solve(case, root, output, deadline, limit, started, invoked, "adaptive",
          builder=partial(build, arm=arm), metadata=dict(arm=arm, transport="compact_two_swaps",
                                                        eager_messages=[i + 1 for i in EAGER_MESSAGES[arm]]))


if __name__ == "__main__":
    started = awake()
    packet, root, output, deadline, limit, invoked, arm = sys.argv[1:]
    search(load_case(packet), read(root), Path(output), float(deadline), int(limit), started, float(invoked), arm)
