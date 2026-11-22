"""Run the frozen practice searches with a shared exact move-width setting."""
from contextlib import contextmanager
import ctypes
from pathlib import Path
import sys
from unittest.mock import patch

import cf1583_worker as prefix
import lg1603_worker as ending
from cl1466_engine import load_case
from fm1577_common import LAWS, read, replay, write
from fm1577_encoding import build
from sc1409_sat import SEED
from wd1579_lazy import LazyMovePool

WIDTHS = (4, 5)


def law_name(width):
    assert width in WIDTHS
    return f"W{width}"


@contextmanager
def move_width(width):
    """Bind the width at the construction and physical validation boundaries."""
    law = law_name(width)

    def prefix_build(solver, case, _stock_law):
        return build(solver, case, law)

    def physical_replay(packet, key, _stock_law):
        return replay(packet, key, law)

    def initialize(solver, case):
        solver.configure({"seed": SEED})
        # W4 uses the frozen sparse suffix channels. W5 uses the existing
        # general route multiplexer, which follows the explicit permutation.
        pool = LazyMovePool(solver, case, law)
        if pool.names is not None:
            for slot in range(case.n):
                pool.decks[()].bits(slot)
            pool.register_bits()
        solver.set_phases(pool.formula.phases)
        return pool

    with (patch.dict(LAWS, {law: width}),
          patch.object(prefix, "build", prefix_build),
          patch.object(prefix, "replay", physical_replay),
          patch.object(ending, "replay", physical_replay),
          patch.object(ending, "initialize", initialize)):
        yield law


def run(output, stop, phase, width, packet, prior, assets, language):
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    c1 = ending.c1
    c1.ASSETS = assets
    allowed = [packet, prior, output, output.with_suffix(".json.tmp")]
    if phase == "ending":
        allowed += [Path(c1.GUARDS), *map(Path, c1.paths(language))]
    ending.restrict(allowed)
    with move_width(width):
        if phase == "prefix":
            assert prior is None
            data, case = read(packet), load_case(packet)
            assert not case.names and not case.moves
            assert all(None not in line for line in case.crib)
            prefix.search("prefix", data, case, deadline=stop,
                          publish=lambda result: write(output, result))
        else:
            assert phase == "ending"
            ending.search(packet, prior, output, stop, language)


if __name__ == "__main__":
    output, stop, phase, width, packet, prior, assets, language = sys.argv[1:]
    run(Path(output), float(stop), phase, int(width), Path(packet),
        None if prior == "-" else Path(prior), Path(assets), language)
