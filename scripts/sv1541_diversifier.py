"""Search-order adapters for the frozen E+P Noita practice puzzle solver."""
from array import array
import ctypes
from hashlib import sha256

from pysat.solvers import Cadical300

from sc1409_sat import FixedValues
from cg1426_pool import ProjectedModel


MODES = ("plain", "renumber", "native")


class SearchOrder(Cadical300):
    """Keep the E+P controller's entire interface in logical variable IDs."""

    def __init__(self, mode, variant, after_call=None):
        assert mode in MODES
        self.mode = mode
        self.variant = variant
        self.after_call = after_call
        self.forward = self.reverse = None
        self.literals = array("i")
        self.starts = array("I", [0])
        self.pending_phases = []
        self.phases = []

        super().__init__()

    def configure(self, parameters):
        if self.mode == "native" and "seed" in parameters:
            parameters = dict(parameters, seed=self.variant, shuffle=1, shufflerandom=1)
        elif self.mode == "plain" and "seed" in parameters:
            parameters = dict(parameters, seed=self.variant)
        super().configure(parameters)

    def options(self):
        native = FixedValues(self)
        get = native.library._ZN10CaDiCaL3006Solver3getEPKc
        get.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
        get.restype = ctypes.c_int
        keys = ("seed", "shuffle", "shufflerandom", "shufflequeue", "shufflescores",
                "randec", "lucky", "forcephase")
        return {key: get(native.pointer, key.encode()) for key in keys}

    def add_clause(self, clause, no_return=True):
        if self.mode == "renumber":
            if self.forward is None:
                assert no_return
                self.literals.extend(clause)
                self.starts.append(len(self.literals))
                return None
            clause = self.translate(clause)
        return super().add_clause(clause, no_return=no_return)

    def finalize(self, variables):
        if self.mode != "renumber":
            return
        import numpy as np

        assert self.forward is None
        rng = np.random.Generator(np.random.PCG64(self.variant))
        forward = np.arange(variables + 1, dtype=np.int32)
        rng.shuffle(forward[2:])
        reverse = np.empty_like(forward)
        reverse[forward] = np.arange(len(forward), dtype=np.int32)
        self.forward = forward.tolist()
        self.reverse = reverse.tolist()
        clause_order = rng.permutation(len(self.starts) - 1)
        original = np.frombuffer(self.literals, dtype=np.int32)
        signed = np.concatenate((forward, -forward[:0:-1]))
        translated = signed[original]
        add = super().add_clause
        starts = self.starts
        for index in clause_order.tolist():
            add(translated[starts[index]:starts[index + 1]].tolist())
        del original
        self.literals = self.starts = None
        for phases in self.pending_phases:
            super().set_phases(self.translate(phases))
        self.pending_phases.clear()

    def logical_to_native(self, lit):
        if self.forward is None:
            return lit
        return self.forward[lit] if lit > 0 else -self.forward[-lit]

    def translate(self, literals):
        return [self.logical_to_native(lit) for lit in literals]

    def set_phases(self, literals=()):
        phases = list(literals)
        self.phases.extend(phases)
        if self.mode == "renumber" and self.forward is None:
            self.pending_phases.append(phases)
        else:
            super().set_phases(self.translate(phases))

    def phase_receipt(self):
        sent = self.translate(self.phases)
        if self.reverse is not None:
            assert self.unmap(sent) == self.phases
        logical = array("i", self.phases).tobytes()
        mapped = array("i", sent).tobytes()
        return dict(count=len(self.phases), logical_sha256=sha256(logical).hexdigest(),
                    native_sha256=sha256(mapped).hexdigest(), native_options=self.options())

    def unmap(self, literals):
        if self.reverse is None:
            return literals
        return [self.reverse[lit] if lit > 0 else -self.reverse[-lit] for lit in literals]

    def get_model(self):
        return self.unmap(super().get_model())

    def solve(self, assumptions=()):
        return super().solve(assumptions=self.translate(assumptions))

    def solve_limited(self, assumptions=(), expect_interrupt=False):
        result = super().solve_limited(assumptions=self.translate(assumptions),
                                       expect_interrupt=expect_interrupt)
        if self.after_call is not None:
            self.after_call(self, result)
        return result

    def propagate(self, assumptions=(), phase_saving=0):
        consistent, implied = super().propagate(assumptions=self.translate(assumptions),
                                                phase_saving=phase_saving)
        return consistent, self.unmap(implied)


class LogicalFixed(FixedValues):
    def __init__(self, solver):
        super().__init__(solver)
        self.solver = solver

    def __call__(self, lit):
        return super().__call__(self.solver.logical_to_native(lit))


class LogicalModel(ProjectedModel):
    def __init__(self, fixed):
        super().__init__(fixed)
        self.solver = fixed.solver

    def __contains__(self, lit):
        return super().__contains__(self.solver.logical_to_native(lit))
