"""Observe learned sizes at export and current redundant clauses at checkpoints."""
import ctypes

from cg1426_pool import NativeCounts
from sc1409_sat import FixedValues


class Telemetry:
    def __init__(self, solver, library):
        self.fixed = FixedValues(solver)
        self.native = NativeCounts(self.fixed)
        self.library = ctypes.CDLL(str(library))
        self.disconnect = self.fixed.library._ZN10CaDiCaL3006Solver18disconnect_learnerEv
        connect = self.fixed.library._ZN10CaDiCaL3006Solver15connect_learnerEPNS_7LearnerE
        for function, arguments, result in (
            (connect, [ctypes.c_void_p, ctypes.c_void_p], None),
            (self.disconnect, [ctypes.c_void_p], None),
            (self.library.fp1602_new, [], ctypes.c_void_p),
            (self.library.fp1602_delete, [ctypes.c_void_p], None),
            (self.library.fp1602_read, [ctypes.c_void_p, ctypes.POINTER(ctypes.c_uint64)], None),
        ):
            function.argtypes, function.restype = arguments, result
        self.counters = self.library.fp1602_new()
        connect(self.fixed.pointer, self.counters)

    def close(self):
        self.disconnect(self.fixed.pointer)
        self.library.fp1602_delete(self.counters)

    def counts(self):
        values = (ctypes.c_uint64 * 40)()
        self.library.fp1602_read(self.counters, values)
        count, literals, maximum, *hist = values
        assert count == sum(hist)
        return dict(native=self.native.counts(), learned_exported=count, learned_literals=literals,
                    learned_maximum_size=maximum, learned_mean_size=literals/count if count else None,
                    histogram_sizes_1_to_32_then_64_128_256_512_unbounded=hist)
