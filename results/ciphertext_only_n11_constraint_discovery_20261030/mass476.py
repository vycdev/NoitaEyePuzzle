"""Exact class-fibre integration without raw-key blocking clauses.

All-solution enumeration is on the source-free, fixed canonical text physical
model. Every auxiliary is then deterministic. Regions and ordered swap recipes
are analytically marginalized, including the full legal normalizers. This can
be expensive: catalogue completion alone never claims posterior completion.
"""
import itertools
import math
import time
from fractions import Fraction as Q
from ortools.sat.python import cp_model
import common476 as c
c.install(); c.history()
from encoder476 import Encoding
from controls349 import exact_domain
from solver270 import legal, physical


def base_mass(p, S, R, F):
    n, a, f = p['n'], p['a'], p['f']
    region = set(F)
    k = sum(S[x] not in region for x in F)
    cross = Q(7836693, 500000000)
    return (Q(math.factorial(k), math.factorial(f)*math.factorial(n-f)*math.perm(max(f, n-f), k))
            *cross**k*(1-cross)**(min(f, n-f)-k)/math.comb(n, a)/math.comb(n-a, f-a))


def fibre(packet, flat, cap, seed):
    started = time.monotonic()
    p = packet['params']
    n, a, f = p['n'], p['a'], p['f']
    E = Encoding(packet, source=False, fixed_text=flat)
    used = max(flat)+1
    for j in range(used, a-1):
        E.model.add(E.R[j] < E.R[j+1])
    domains = {}
    bases = {}

    class Sum(cp_model.CpSolverSolutionCallback):
        def __init__(self):
            super().__init__()
            self.mass = Q(0)
            self.count = 0
        def on_solution_callback(self):
            key = E.witness(self)
            text = c.history().split(flat, p['lengths'])
            assert legal(key) and physical(key, text) == packet['ciphertext']
            assert c.history().old.encode(key, text) == packet['ciphertext']
            S, R = tuple(key['S']), tuple(key['read'])
            T = [tuple(self.value(x) for x in row) for row in E.T]
            subtotal = Q(0)
            for extra in itertools.combinations(sorted(set(range(n))-set(R)), f-a):
                F = tuple(sorted((*R, *extra)))
                if F not in domains:
                    domains[F] = dict(exact_domain(n, f, p['m'], F))
                dom = domains[F]
                if (S, R, F) not in bases:
                    normals = [sum(w for t, w in dom.items()
                                   if all(S[t[r]] != R[j] for r in R)) for j in range(a)]
                    bases[S, R, F] = base_mass(p, S, R, F), normals
                bm, normals = bases[S, R, F]
                contribution = bm
                for j in range(a):
                    contribution *= dom[T[j]]/normals[j]
                subtotal += contribution
            self.mass += subtotal
            self.count += 1

    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.enumerate_all_solutions = True
    solver.parameters.max_time_in_seconds = cap
    solver.parameters.random_seed = seed
    callback = Sum()
    status = solver.solve(E.model, callback)
    return dict(mass=str(callback.mass), effective_keys=callback.count,
                all_witnesses_reencrypted=True,
                complete=status in (cp_model.OPTIMAL, cp_model.INFEASIBLE),
                status=solver.status_name(status), solver_seconds=solver.wall_time,
                seconds=time.monotonic()-started, stats=solver.response_stats())
