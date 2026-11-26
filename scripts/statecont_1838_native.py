"""Connect the frozen PySAT solver to a private, disk-backed allocation arena."""
from contextlib import contextmanager
import ctypes as ct
import os

import pysolvers
from pysat.solvers import Cadical300

from sc1409_sat import FixedValues


def bind(library, name, arguments, result):
    function = getattr(library, name)
    function.argtypes = arguments
    function.restype = result
    return function


class Arena:
    def __init__(self, library):
        native = ct.CDLL(pysolvers.__file__)
        file = ct.CDLL(str(library))
        symbol = getattr(native, '_ZN10CaDiCaL3006Solver5solveEv')
        bind(file, 'statecont_arena_init', [ct.c_void_p], None)(symbol)
        self.enable = bind(file, 'statecont_arena_active', [ct.c_bool], None)
        self.owns = bind(file, 'statecont_arena_owns', [ct.c_void_p], ct.c_bool)
        self.bytes = bind(file, 'statecont_arena_bytes', [], ct.c_uint64)
        self._library = file
        self.save_file = bind(file, 'statecont_arena_save',
                              [ct.c_char_p, ct.c_size_t, ct.c_size_t], ct.c_bool)
        self.load_file = bind(file, 'statecont_arena_load',
                              [ct.c_char_p, ct.POINTER(ct.c_size_t)], ct.c_int64)
        self.new_capsule = bind(ct.pythonapi, 'PyCapsule_New',
                                [ct.c_void_p, ct.c_char_p, ct.c_void_p], ct.py_object)
        self.get_capsule = bind(ct.pythonapi, 'PyCapsule_GetPointer',
                                [ct.py_object, ct.c_char_p], ct.c_void_p)
        self.val = bind(native, '_ZN10CaDiCaL3006Solver3valEib',
                        [ct.c_void_p, ct.c_int, ct.c_bool], ct.c_int)

    @contextmanager
    def allocating(self):
        self.enable(True)
        try:
            yield
        finally:
            self.enable(False)

    def address(self, solver):
        if solver is None:
            return 0
        ptr = self.get_capsule(solver.cadical, None)
        if not self.owns(ptr):
            raise RuntimeError('Frozen solver did not allocate in the checkpoint arena')
        return ptr

    def save(self, destination, prefix, full):
        if not self.save_file(os.fsencode(destination), self.address(prefix), self.address(full)):
            raise OSError(f'Cannot write native checkpoint {destination}')

    def load(self, source):
        pointers = (ct.c_size_t * 2)()
        moved = self.load_file(os.fsencode(source), pointers)
        if moved < 0:
            raise OSError(f'Cannot read native checkpoint {source}')
        return tuple(pointers), moved

    def clear(self):
        bind(self._library, 'statecont_arena_clear', [], None)()


class KeptSolver(Cadical300):
    def __init__(self, arena, address=0):
        self.arena = arena
        if address:
            # PySAT owns a capsule around the arena's stock Solver object.
            # Its Python attributes only record status and the last assumptions.
            self.cadical = arena.new_capsule(address, None, None)
            self.pengine = self.prfile = self.prfp = self.sync_with = None
            self.status = None
            self.use_timer = False
            self.prev_assumps = []
            self.call_time = self.accu_time = 0.0
        else:
            with arena.allocating():
                super().__init__()
                from sc1409_sat import SEED

                self.configure({'seed': SEED})
        arena.address(self)

    def add_clause(self, clause, no_return=True):
        self.arena.enable(True)
        try:
            return super().add_clause(clause, no_return=no_return)
        finally:
            self.arena.enable(False)

    def set_phases(self, literals=()):
        with self.arena.allocating():
            return super().set_phases(literals)

    def solve_limited(self, assumptions=(), expect_interrupt=False):
        with self.arena.allocating():
            return super().solve_limited(assumptions, expect_interrupt)

    def get_model(self):
        if self.status is True:
            address = self.arena.address(self)
            with self.arena.allocating():
                self.arena.val(address, 1, True)
        return super().get_model()

    def get_core(self):
        with self.arena.allocating():
            return super().get_core()

    @property
    def fixed_values(self):
        return FixedValues(self)
