"""Read CaDiCaL's root-fixed sites and retained learned clauses without probing."""
from ctypes import CDLL, c_char_p, c_int, c_int64, c_void_p, py_object, pythonapi

import pysolvers


class CadicalMetrics:
    def __init__(self, solver):
        capsule = pythonapi.PyCapsule_GetPointer
        capsule.argtypes = [py_object, c_char_p]
        capsule.restype = c_void_p
        self.handle = capsule(solver.solver.cadical, None)
        self.library = CDLL(pysolvers.__file__)
        self.fixed = getattr(self.library, "_ZNK10CaDiCaL1956Solver5fixedEi")
        self.fixed.argtypes = [c_void_p, c_int]
        self.fixed.restype = c_int
        self.redundant = getattr(self.library, "_ZNK10CaDiCaL1956Solver9redundantEv")
        self.redundant.argtypes = [c_void_p]
        self.redundant.restype = c_int64

    def read(self, domains):
        fixed = {}
        available = 0
        for a, choices in enumerate(domains):
            still_possible = []
            for p, lit in choices.items():
                status = self.fixed(self.handle, lit)
                if status > 0:
                    fixed[a] = p
                if status >= 0:
                    still_possible.append(p)
            available += len(still_possible)
            if len(still_possible) == 1:
                fixed[a] = still_possible[0]
        return dict(bound_reader_sites=fixed, bound_reader_count=len(fixed),
                    remaining_reader_choices=available,
                    retained_learned_clauses=self.redundant(self.handle))


def check():
    from pysat.solvers import Solver

    with Solver(name="cadical195", bootstrap_with=[[1], [-2], [3, 4]]) as solver:
        metrics = CadicalMetrics(solver)
        solver.solve()
        row = metrics.read([{7: 1, 8: 2}, {4: 3, 5: 4}])
        assert row["bound_reader_sites"] == {0: 7}
        assert row["remaining_reader_choices"] == 3
        assert row["retained_learned_clauses"] == 0
    return row
