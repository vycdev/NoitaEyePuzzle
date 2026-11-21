"""Change the next-variable choice in the E+P practice puzzle search."""
from array import array
import ctypes
from functools import cache
from hashlib import file_digest, sha256

import pysolvers

from pysat.solvers import Cadical300
from sc1409_sat import FixedValues


D1 = dict(randec=1, randecinit=2, randecint=0, randeclength=1,
          randecfocused=1, randecstable=1)


class DecisionOrder(Cadical300):
    """Pass through clauses, assumptions, models and signed phases unchanged."""

    def __init__(self, mode, seed, after_call=None):
        assert mode in ("plain", "D1")
        self.mode = mode
        self.seed = seed
        self.after_call = after_call
        self.phases = []
        super().__init__()

    def configure(self, parameters):
        if "seed" in parameters:
            parameters = dict(parameters, seed=self.seed)
            if self.mode == "D1":
                parameters.update(D1)
        super().configure(parameters)

    def set_phases(self, literals=()):
        self.phases.extend(literals)
        super().set_phases(literals)

    def solve_limited(self, assumptions=(), expect_interrupt=False):
        result = super().solve_limited(assumptions, expect_interrupt)
        if self.after_call:
            self.after_call(self, result)
        return result

    def phase_receipt(self):
        native = FixedValues(self)
        get = native.library._ZN10CaDiCaL3006Solver3getEPKc
        get.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
        get.restype = ctypes.c_int
        keys = ("seed", *D1, "shuffle", "lucky", "forcephase")
        options = {key: get(native.pointer, key.encode()) for key in keys}
        phase_hash = sha256(array("i", self.phases).tobytes()).hexdigest()
        return dict(count=len(self.phases), native_sha256=phase_hash,
                    native_options=options)

    def random_counts(self):
        """Read two counters from the exact arm64 binary during preflight."""
        audit_counter_layout()
        native = FixedValues(self)
        # Solver::get_statistic_value loads Internal* from Solver+0x8.
        internal = ctypes.c_void_p.from_address(native.pointer + 0x8).value
        assert internal
        stats = self.accum_stats()

        def field(offset):
            return ctypes.c_int64.from_address(internal + offset).value

        assert stats["conflicts"] == field(0x1208) and stats["decisions"] == field(0x1210)
        # Internal::next_random_decision and start_random_sequence increment these.
        decisions, phases = field(0x1AF8), field(0x1B00)
        assert 0 <= phases <= decisions <= stats["decisions"]
        return dict(phases=phases, decisions=decisions)


@cache
def audit_counter_layout():
    with open(pysolvers.__file__, "rb") as stream:
        observed = file_digest(stream, "sha256").hexdigest()
    assert observed == "fc2aa4067deb4acae5143c8d0bf255825fc8bf27242d36a664124441da95f3c5"
