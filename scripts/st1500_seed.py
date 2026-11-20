"""Shuffle a frozen puzzle formula and map solver results back to its symbols."""
from array import array
from contextlib import contextmanager
import ctypes
from functools import cache
from hashlib import sha256

from pysat.solvers import Cadical300

from cg1426_pool import ProjectedModel
from sc1409_sat import FixedValues
from st1500_common import WORK


class Clauses:
    """Record the ordered clause stream in two compact integer arrays."""

    def __init__(self):
        self.ends = array("I", [0])
        self.literals = array("i")

    def add_clause(self, clause):
        self.literals.extend(clause)
        self.ends.append(len(self.literals))

    def signature(self):
        return dict(clauses=len(self.ends) - 1, literals=len(self.literals),
                    clause_boundaries_sha256=sha256(self.ends).hexdigest(),
                    signed_literals_sha256=sha256(self.literals).hexdigest())


@cache
def loader():
    library = ctypes.CDLL(str((WORK / "cache/clause_shuffle.dylib").resolve()))
    function = library.load_seeded
    function.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint64,
                         ctypes.POINTER(ctypes.c_uint32), ctypes.POINTER(ctypes.c_int32), ctypes.c_uint32,
                         ctypes.POINTER(ctypes.c_uint32), ctypes.c_uint32]
    function.restype = None
    return function


def load_clauses(add, pointer, source, seed, variables):
    number = array("I", [0]) * (variables + 1)
    loader()(ctypes.cast(add, ctypes.c_void_p), pointer, seed,
             (ctypes.c_uint32 * len(source.ends)).from_buffer(source.ends),
             (ctypes.c_int32 * len(source.literals)).from_buffer(source.literals),
             len(source.ends) - 1, (ctypes.c_uint32 * len(number)).from_buffer(number), variables)
    return number


class SeededSolver:
    """Present the frozen encoding with its original literal numbers."""

    def __init__(self, encoding, source, seed):
        self.solver = Cadical300()
        try:
            self.solver.configure({"seed": seed})
            self.fixed = FixedValues(self.solver)
            self.model = ProjectedModel(self.fixed)
            add = self.fixed.library._ZN10CaDiCaL3006Solver3addEi
            self.number = load_clauses(add, self.fixed.pointer, source, seed, encoding.formula.variables)
            self.solver.set_phases(self.map_clause(encoding.formula.phases))
        except BaseException:
            self.solver.delete()
            raise

    def literal(self, literal):
        return self.number[literal] if literal > 0 else -self.number[-literal]

    def map_clause(self, clause):
        number = self.number
        return [number[lit] if lit > 0 else -number[-lit] for lit in clause]

    def add_clause(self, clause):
        self.solver.add_clause(self.map_clause(clause))

    def __contains__(self, literal):
        if abs(literal) == 1:
            return literal == 1
        mapped = self.literal(literal)
        # ProjectedModel's public method treats native variable 1 as a
        # constant. Call the native accessor for the mapped genuine variable.
        return self.model.val(self.model.pointer, mapped, True) == mapped

    def close(self):
        self.solver.delete()


@contextmanager
def seeded(build, case, root, seed, arm="E+P"):
    source = Clauses()
    encoding = build(source, case, root, arm)
    signature = source.signature()
    translated = SeededSolver(encoding, source, seed)
    encoding.formula.solver = translated
    del source
    try:
        yield encoding, signature, translated
    finally:
        translated.close()
