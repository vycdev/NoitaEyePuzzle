"""Exact positive-source projection, with no evaluator access or random bases.

CP-SAT chooses reader sites, common shuffle, effective swap permutations,
reset deck trajectories and latent source choices. Only canonical plaintexts
are blocked by the discovery enumerator. Region F is existentially eliminated:
all legal regions and all recipes have strictly positive prior probability.
"""
import itertools
import time
from ortools.sat.python import cp_model
import common476 as c
c.install()


def domains(n, m):
    recipes = {}
    for ps in itertools.product(list(itertools.combinations(range(n), 2)), repeat=m):
        t = list(range(n))
        for x, y in ps:
            t[x], t[y] = t[y], t[x]
        recipes.setdefault(tuple(t), ps)
    return recipes


class Encoding:
    def __init__(self, packet, source=True, fixed_text=None):
        self.packet = packet
        p = packet['params']
        n, a, m = p['n'], p['a'], p['m']
        assert len(packet['ciphertext']) == 9 and p['f'] >= a
        assert min(p['f'], n-p['f']) >= 2
        self.model = M = cp_model.CpModel()
        V = lambda lo, hi, name: M.new_int_var(lo, hi, name)
        self.S = [V(0, n-1, f'S{x}') for x in range(n)]
        self.R = [V(0, n-1, f'R{j}') for j in range(a)]
        M.add_all_different(self.S)
        M.add_all_different(self.R)
        self.recipes = domains(n, m)
        self.T = [[V(0, n-1, f'T{j}_{x}') for x in range(n)] for j in range(a)]
        self.U = [[V(0, n-1, f'U{j}_{x}') for x in range(n)] for j in range(a)]
        for j in range(a):
            M.add_allowed_assignments(self.T[j], list(self.recipes))
            for x in range(n):
                M.add_element(self.T[j][x], self.S, self.U[j][x])
            M.add_all_different(self.U[j])
            for k in range(a):
                z = V(0, n-1, f'nodouble{j}_{k}')
                M.add_element(self.R[k], self.U[j], z)
                M.add(z != self.R[j])
        self.P = [[V(0, a-1, f'p{b}_{t}') for t in range(len(row))]
                  for b, row in enumerate(packet['ciphertext'])]
        self.flat = [x for row in self.P for x in row]
        M.add(self.flat[0] == 0)
        # Restricted-growth strings give one representative of each alphabet orbit.
        high = 0
        for i, x in enumerate(self.flat[1:], 1):
            M.add(x <= high+1)
            nxt = V(0, a-1, f'max{i}')
            M.add_max_equality(nxt, [high, x])
            high = nxt
        if fixed_text is not None:
            for x, y in zip(self.flat, fixed_text):
                M.add(x == y)
        # Emit d[R[p]], then d'[x] = d[U_p[x]], independently reset per body.
        for b, ct in enumerate(packet['ciphertext']):
            d = list(range(n))
            for t, card in enumerate(ct):
                letter = self.P[b][t]
                r = V(0, n-1, f'emit_site{b}_{t}')
                M.add_element(letter, self.R, r)
                M.add_element(r, d, card)
                if t == len(ct)-1:
                    continue
                nxt = [V(0, n-1, f'd{b}_{t+1}_{x}') for x in range(n)]
                for x in range(n):
                    u = V(0, n-1, f'u{b}_{t}_{x}')
                    M.add_element(letter, [self.U[j][x] for j in range(a)], u)
                    M.add_element(u, d, nxt[x])
                M.add_all_different(nxt)
                d = nxt
        if source:
            self.source()

    def source(self):
        M, P, p = self.model, self.P, self.packet['params']
        a = p['a']
        assert p['motif_offsets'][0] >= p['motif_max'] and p['motif_offsets'][1] >= p['motif_max']
        opens = [0]*9
        k = 0
        for i in range(9):
            for j in range(i+1, 9):
                want = p['prefix'][k]
                opens[i] = max(opens[i], want)
                opens[j] = max(opens[j], want)
                for t in range(want):
                    M.add(P[i][t] == P[j][t])
                M.add(P[i][want] != P[j][want])
                k += 1
        assert max(opens) == 5
        forks = {t: children for t, group, children in p['forks']}
        edits = {2: [[0, 1, 2]], 3: [[3], [5]], 4: [[4]], 5: [[6], [7], [8]]}
        for t in range(6):
            base = M.new_int_var(0, a-1, f'base{t}')
            children = forks.get(t, [])
            vals = [M.new_int_var(0, a-1, f'fork{t}_{j}') for j in range(len(children))]
            if vals:
                M.add_all_different(vals)
            expected = [base]*9
            for ch, val in zip(children, vals):
                for b in ch:
                    expected[b] = val
            choices = edits.get(t, [[]])
            pick = [M.new_bool_var(f'edit{t}_{j}') for j in range(len(choices))]
            M.add_exactly_one(pick)
            for selected, child in zip(pick, choices):
                for b in range(9):
                    if b not in child and t <= opens[b]:
                        M.add(P[b][t] == expected[b]).only_enforce_if(selected)
                for b in child[1:]:
                    M.add(P[b][t] == P[child[0]][t]).only_enforce_if(selected)
        # For SUPPORT the union over motif lengths equals the minimum-length
        # union: truncate a longer witness, which is still a legal shorter start.
        m = p['motif_min']
        child = M.new_int_var(0, 2, 'last_edit_child')
        tokens = [M.new_int_var(0, a-1, f'motif{k}') for k in range(m)]
        for b, offset in zip((1, 2), p['motif_offsets']):
            start = M.new_int_var(6, len(P[b])-m-offset, f'start{b}')
            for shift in (0, offset):
                for k, token in enumerate(tokens):
                    idx = M.new_int_var(6, len(P[b])-1, f'idx{b}_{shift}_{k}')
                    M.add(idx == start+shift+k)
                    obs = M.new_int_var(0, a-1, f'obs{b}_{shift}_{k}')
                    M.add_element(idx, P[b], obs)
                    if shift == 0 and k == 0:
                        edited = M.new_bool_var(f'exempt{b}')
                        at6 = M.new_bool_var(f'at6_{b}')
                        same = M.new_bool_var(f'child{b}')
                        M.add(idx == 6).only_enforce_if(at6)
                        M.add(idx != 6).only_enforce_if(at6.Not())
                        M.add(child == b).only_enforce_if(same)
                        M.add(child != b).only_enforce_if(same.Not())
                        M.add_bool_and([at6, same]).only_enforce_if(edited)
                        M.add_bool_or([at6.Not(), same.Not(), edited])
                        M.add(obs == token).only_enforce_if(edited.Not())
                    else:
                        M.add(obs == token)

    def block_class(self, flat):
        assert tuple(flat) == c.canon(flat)
        self.model.add_forbidden_assignments(self.flat, [flat])

    def witness(self, solver):
        p = self.packet['params']
        n, a = p['n'], p['a']
        R = [solver.value(x) for x in self.R]
        S = [solver.value(x) for x in self.S]
        T = [tuple(solver.value(x) for x in row) for row in self.T]
        F = R+sorted(set(range(n))-set(R))[:p['f']-a]
        return dict(n=n, a=a, m=p['m'], deck=list(range(n)), S=S, read=R,
                    F=sorted(F), actions=[[S[t[x]] for x in range(n)] for t in T],
                    pairs=[[list(pair) for pair in self.recipes[t]] for t in T])


def propose(packet, stem, cap, seed, source=True, fixed_text=None, max_classes=None):
    start = time.monotonic()
    E = Encoding(packet, source=source, fixed_text=fixed_text)
    built = time.monotonic()
    E.model.export_to_file(str(c.ROOT/f'generated/solver/{stem}.pbtxt'))
    records = []
    totals = dict(conflicts=0, branches=0, binary_propagations=0, integer_propagations=0,
                  solver_seconds=0., deterministic_time=0.)
    complete = False
    calls = []
    # cap measures the accumulated native solver wall seconds. Encoding,
    # physical replay and Fraction scoring are separately measured overhead.
    while totals['solver_seconds'] < cap:
        solver = cp_model.CpSolver()
        solver.parameters.num_search_workers = 1
        solver.parameters.max_time_in_seconds = cap-totals['solver_seconds']
        solver.parameters.random_seed = seed
        solver.parameters.log_search_progress = True
        solver.parameters.log_to_stdout = False
        logs = []
        solver.log_callback = logs.append
        status = solver.solve(E.model)
        response = solver.response_proto
        for name in ('conflicts', 'branches'):
            totals[name] += getattr(response, 'num_'+name)
        for name in ('binary_propagations', 'integer_propagations'):
            totals[name] += getattr(response, 'num_'+name)
        totals['solver_seconds'] += solver.wall_time
        totals['deterministic_time'] += response.deterministic_time
        calls.append(dict(status=solver.status_name(status), seconds=solver.wall_time,
                          stats=solver.response_stats()))
        (c.ROOT/f'generated/solver/{stem}.log').open('a').write(''.join(logs))
        if status == cp_model.INFEASIBLE:
            complete = True
            break
        if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            break
        flat = tuple(solver.value(x) for x in E.flat)
        assert flat == c.canon(flat)
        key = E.witness(solver)
        # Frozen v4 physics and unchanged exact source are the acceptance
        # authority. CP-SAT proposals cannot bypass either replay.
        from solver270 import physical, legal
        oracle = c.history()
        text = oracle.split(flat, packet['params']['lengths'])
        assert legal(key) and physical(key, text) == packet['ciphertext']
        assert oracle.old.encode(key, text) == packet['ciphertext']
        assert oracle.old.decode(key, packet['ciphertext']) == text
        from source_probability import probability
        likelihood = probability(packet['params'], text)
        assert likelihood > 0 or not source
        records.append(dict(plaintext=flat, key=key, source=str(likelihood)))
        E.block_class(flat)
        c.save(f'generated/solver/{stem}.progress.json', dict(classes=records, stats=totals))
        if max_classes and len(records) >= max_classes:
            break
    out = dict(tag=packet['tag'], classes=records, complete=complete, calls=calls,
               stats=totals, encoding_seconds=built-start,
               overhead_seconds=time.monotonic()-start-totals['solver_seconds'],
               seconds=time.monotonic()-start,
               variables=len(E.model.proto.variables), constraints=len(E.model.proto.constraints),
               posterior_complete=False,
               note='Discovery catalogue only; full posterior also requires exact class-fibre key masses.')
    c.save(f'generated/solver/{stem}.output.json', out)
    return out
