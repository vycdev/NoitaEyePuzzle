"""Thin ctypes adapter for the already installed Z3 SAT tactic and its text proof."""

import ctypes as C
from os import environ
from pathlib import Path
from time import process_time


P = C.c_void_p
S = C.c_char_p
U = C.c_uint


class Engine:
    def __init__(self):
        installed = sorted(Path('/nix/store').glob('*-z3-5.4.1-lib/lib/libz3.dylib'))
        path = environ.get('W371_Z3_LIBRARY') or installed[0]
        self.lib = C.CDLL(str(path))
        specs = (
            ('get_full_version', S), ('mk_config', P), ('del_config', None, P),
            ('mk_context', P, P), ('del_context', None, P),
            ('mk_tactic', P, P, S), ('mk_solver_from_tactic', P, P, P),
            ('solver_inc_ref', None, P, P), ('solver_dec_ref', None, P, P),
            ('mk_params', P, P), ('params_inc_ref', None, P, P), ('params_dec_ref', None, P, P),
            ('mk_string_symbol', P, P, S), ('mk_int_symbol', P, P, C.c_int),
            ('params_set_bool', None, P, P, P, C.c_bool), ('params_set_uint', None, P, P, P, U),
            ('params_set_symbol', None, P, P, P, P), ('solver_set_params', None, P, P, P),
            ('mk_bool_sort', P, P), ('mk_const', P, P, P, P), ('mk_not', P, P, P),
            ('mk_or', P, P, U, C.POINTER(P)), ('mk_false', P, P), ('mk_true', P, P),
            ('solver_assert', None, P, P, P), ('solver_set_initial_value', None, P, P, P, P),
            ('solver_check', C.c_int, P, P), ('solver_get_model', P, P, P),
            ('model_eval', C.c_bool, P, P, P, C.c_bool, C.POINTER(P)),
            ('get_bool_value', C.c_int, P, P), ('solver_get_reason_unknown', S, P, P),
        )
        for name, result, *arguments in specs:
            func = getattr(self.lib, 'Z3_' + name)
            func.restype = result
            func.argtypes = arguments
            setattr(self, name, func)
        self.version = self.get_full_version().decode()

    def solve(self, formula, seconds, proof_path, phases=None):
        began = process_time()
        settings = self.mk_config()
        ctx = self.mk_context(settings)
        self.del_config(settings)
        tactic = self.mk_tactic(ctx, b'sat')
        solver = self.mk_solver_from_tactic(ctx, tactic)
        self.solver_inc_ref(ctx, solver)
        params = self.mk_params(ctx)
        self.params_inc_ref(ctx, params)

        def symbol(name):
            return self.mk_string_symbol(ctx, name.encode())

        # Keep the text trace in the resolution/RUP subset. A separate checker
        # rejects any allegedly derived clause that cannot be replayed as RUP.
        for key in ('elim_vars', 'scc', 'scc.tr', 'ate', 'bce', 'acce', 'abce', 'cce', 'asymm_branch',
                    'probing', 'dyn_sub_res', 'cardinality.solver', 'subsumption'):
            self.params_set_bool(ctx, params, symbol(key), False)
        self.params_set_uint(ctx, params, symbol('threads'), 1)
        self.params_set_uint(ctx, params, symbol('simplify.delay'), 2147483647)
        self.params_set_uint(ctx, params, symbol('timeout'), max(1, int(seconds * 1000)))
        self.params_set_symbol(ctx, params, symbol('drat.file'), symbol(str(proof_path)))
        self.solver_set_params(ctx, solver, params)
        self.params_dec_ref(ctx, params)

        sort = self.mk_bool_sort(ctx)
        atoms = [None] + [self.mk_const(ctx, self.mk_int_symbol(ctx, i), sort)
                          for i in range(1, formula.size + 2)]
        negative = [None] + [self.mk_not(ctx, a) for a in atoms[1:]]
        registration = tuple(range(1, formula.size + 2))
        registry = (P * len(registration))(*(atoms[v] for v in registration))
        self.solver_assert(ctx, solver, self.mk_or(ctx, len(registration), registry))
        self.solver_assert(ctx, solver, atoms[-1])
        for row in formula.clauses:
            literals = [(atoms[v] if v > 0 else negative[-v]) for v in row]
            if not literals:
                ast = self.mk_false(ctx)
            elif len(literals) == 1:
                ast = literals[0]
            else:
                ast = self.mk_or(ctx, len(literals), (P * len(literals))(*literals))
            self.solver_assert(ctx, solver, ast)
        if phases:
            for variable, value in phases.items():
                phase = self.mk_true(ctx) if value else self.mk_false(ctx)
                self.solver_set_initial_value(ctx, solver, atoms[variable], phase)
        try:
            result = self.solver_check(ctx, solver)
            receipt = {'status': {-1: 'UNSAT', 0: 'UNKNOWN', 1: 'SAT'}[result]}
            if result == 1:
                model = self.solver_get_model(ctx, solver)
                value = P()
                assignment = {}
                for variable in range(1, len(atoms) - 1):
                    assert self.model_eval(ctx, model, atoms[variable], True, C.byref(value))
                    answer = self.get_bool_value(ctx, value)
                    assert answer in (-1, 1)
                    assignment[variable] = answer == 1
                assert formula.accepts(assignment)
                receipt['assignment'] = assignment
            elif result == 0:
                receipt['reason'] = self.solver_get_reason_unknown(ctx, solver).decode()
        finally:
            self.solver_dec_ref(ctx, solver)
            self.del_context(ctx)
        receipt['cpu_seconds'] = process_time() - began
        return receipt
