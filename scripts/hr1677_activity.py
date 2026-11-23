"""Measure per-row occurrences in clauses exported by the native solver."""

from contextlib import contextmanager
import ctypes as c

from hr1677_common import row_variables
from sc1409_sat import FixedValues


@contextmanager
def telemetry(solver, bridge, pool, types, fixed=(), learn=False):
    pointer = c.c_void_p

    def binding(library, name, inputs, output=None):
        function = getattr(library, name)
        function.argtypes, function.restype = inputs, output
        return function

    native = FixedValues(solver)
    bridge = c.CDLL(str(bridge))
    make = binding(bridge, "hr1677_new", [c.POINTER(c.c_int), c.c_int, c.c_int], pointer)
    as_term = binding(bridge, "hr1677_as_terminator", [pointer], pointer)
    as_learner = binding(bridge, "hr1677_as_learner", [pointer], pointer)
    arm = binding(bridge, "hr1677_arm", [pointer, c.c_double])
    stopped = binding(bridge, "hr1677_stop", [pointer], c.c_int)
    count = binding(bridge, "hr1677_count", [pointer, c.c_int, c.c_bool], c.c_uint64)
    release = binding(bridge, "hr1677_delete", [pointer])
    connect_term = binding(native.library, "_ZN10CaDiCaL3006Solver18connect_terminatorEPNS_10TerminatorE",
                           [pointer, pointer])
    disconnect_term = binding(native.library, "_ZN10CaDiCaL3006Solver21disconnect_terminatorEv", [pointer])
    connect_learner = binding(native.library, "_ZN10CaDiCaL3006Solver15connect_learnerEPNS_7LearnerE",
                              [pointer, pointer])
    disconnect_learner = binding(native.library, "_ZN10CaDiCaL3006Solver18disconnect_learnerEv", [pointer])
    rows = len(pool.moves)
    limit = pool.formula.variables + 1 if learn else 1
    owners = (c.c_int * limit)()
    c.memset(c.addressof(owners), 255, c.sizeof(owners))
    if learn:
        for row, variables in row_variables(pool, types).items():
            for variable in variables:
                assert owners[variable] == -1
                owners[variable] = -row - 2 if variable in fixed or native(variable) else row
    probe = make(owners, limit, rows)
    connect_term(native.pointer, as_term(probe))
    if learn:
        connect_learner(native.pointer, as_learner(probe))
    try:
        def counts():
            return dict(learned_clauses=count(probe, -1, False), learned_literals=count(probe, -2, False),
                        literals_by_row=[count(probe, x, False) for x in range(rows)],
                        unforced_literals_by_row=[count(probe, x, True) for x in range(rows)])

        yield lambda end: arm(probe, end), lambda: stopped(probe), counts
    finally:
        if learn:
            disconnect_learner(native.pointer)
        disconnect_term(native.pointer)
        release(probe)
