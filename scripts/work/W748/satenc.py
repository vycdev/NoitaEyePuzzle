"""SAT encodings of the W748 decision (run with the repository .venv python; python-sat already present).

Encoding A ("bits"): per (walk node) letter bit b_t; U_k (rank k used), X_k (bit of rank k).
For every position and every value h of its existing history bits (last <= m letter bits):
    hist==h -> U_r,   hist==h -> (b_t <-> X_r),   r = inv[h][y_t].
Copy: hist_E==a and hist_W==b is forbidden whenever the two forced ranks differ.
Capacity: sum U_k <= cap (pysat cardinality encoding).
Encoding B ("onehot"): written separately: one-hot history variables H[t][h] with explicit transitions,
rank indicators R[t][k] (exactly one), R[t][k] -> U_k, R[t][k] -> (bit_t <-> X_k), equal-rank copies via
R_E[t][k] <-> R_W[t][k], totalizer cardinality.
"""
import itertools as it


def canonical_nodes(ys):
    """Map (panel, t) to a node id; panels with identical y-prefix through t share the node."""
    ids = {}
    node = {}
    for p, y in enumerate(ys):
        for t in range(len(y)):
            key = tuple(y[:t + 1])
            if key not in ids:
                ids[key] = len(ids)
            node[(p, t)] = ids[key]
    return node, len(ids)


def push(h, b, m):
    n = 1 << m
    return 2 * h + b if h < n else n + (2 * h + b) % n


def hist_id(bits, m):
    h = 1
    for b in bits:
        h = push(h, b, m)
    return h


class EncA:
    def __init__(self, inv, m, ys, copies, cap, card='seqcounter'):
        from pysat.formula import CNF, IDPool
        from pysat.card import CardEnc, EncType
        self.inv, self.m, self.ys, self.copies, self.cap = inv, m, ys, copies, cap
        self.pool = IDPool()
        v = self.pool.id
        self.U = [v(('U', k)) for k in range(82)]
        self.X = [v(('X', k)) for k in range(82)]
        node, nn = canonical_nodes(ys)
        self.node = node
        self.b = [v(('b', i)) for i in range(nn)]
        cnf = CNF()
        done = set()
        for p, y in enumerate(ys):
            for t in range(len(y)):
                nid = node[(p, t)]
                if nid in done:
                    continue
                done.add(nid)
                k = min(t, m)
                prev = [self.b[node[(p, t - k + j)]] for j in range(k)]
                for hb in it.product((0, 1), repeat=k):
                    r = inv[hist_id(hb, m)][y[t]]
                    neg = [(-l if bit else l) for l, bit in zip(prev, hb)]  # falsified iff hist==hb
                    cnf.append(neg + [self.U[r]])
                    cnf.append(neg + [-self.b[nid], self.X[r]])
                    cnf.append(neg + [self.b[nid], -self.X[r]])
        for (pa, pb, t) in copies:
            ka, kb = min(t, m), min(t, m)
            la = [self.b[node[(pa, t - ka + j)]] for j in range(ka)]
            lb = [self.b[node[(pb, t - kb + j)]] for j in range(kb)]
            for ha in it.product((0, 1), repeat=ka):
                ra = inv[hist_id(ha, m)][ys[pa][t]]
                for hb in it.product((0, 1), repeat=kb):
                    rb = inv[hist_id(hb, m)][ys[pb][t]]
                    if ra != rb:
                        cl = [(-l if bit else l) for l, bit in zip(la, ha)] + \
                             [(-l if bit else l) for l, bit in zip(lb, hb)]
                        cnf.append(sorted(set(cl)))
        etype = {'seqcounter': EncType.seqcounter, 'totalizer': EncType.totalizer,
                 'cardnetwrk': EncType.cardnetwrk}[card]
        cc = CardEnc.atmost(lits=self.U, bound=cap, vpool=self.pool, encoding=etype)
        cnf.extend(cc.clauses)
        self.cnf = cnf

    def decode(self, model):
        s = set(l for l in model if l > 0)
        return {k: int(self.X[k] in s) for k in range(82) if self.U[k] in s}


class EncB:
    def __init__(self, inv, m, ys, copies, cap):
        from pysat.formula import CNF, IDPool
        from pysat.card import CardEnc, EncType
        self.pool = IDPool()
        v = self.pool.id
        n = 1 << m
        U = [v(('u', k)) for k in range(82)]
        X = [v(('x', k)) for k in range(82)]
        self.U, self.X = U, X
        cnf = CNF()
        H = {}  # (p,t,h) -> var for reachable history ids
        R = {}  # (p,t,k)
        bit = {}
        for p, y in enumerate(ys):
            hs = {1}
            for t in range(len(y)):
                hv = {h: v(('H', p, t, h)) for h in sorted(hs)}
                for h, var in hv.items():
                    H[(p, t, h)] = var
                cnf.append(list(hv.values()))                      # at least one history
                for a, c in it.combinations(hv.values(), 2):
                    cnf.append([-a, -c])                          # at most one
                bt = v(('bit', p, t)); bit[(p, t)] = bt
                ranks = sorted({inv[h][y[t]] for h in hs})
                rv = {k: v(('R', p, t, k)) for k in ranks}
                for k, var in rv.items():
                    R[(p, t, k)] = var
                    cnf.append([-var, U[k]])
                    cnf.append([-var, -bt, X[k]])
                    cnf.append([-var, bt, -X[k]])
                for h, var in hv.items():
                    cnf.append([-var, rv[inv[h][y[t]]]])          # history fixes the rank
                for k, var in rv.items():
                    cnf.append([-var] + [hv[h] for h in hs if inv[h][y[t]] == k])
                nxt = set()
                for h in hs:
                    for b in (0, 1):
                        nxt.add(2 * h + b if h < n else n + (2 * h + b) % n)
                if t + 1 < len(y):
                    hv2 = {h: v(('H', p, t + 1, h)) for h in sorted(nxt)}
                    for h, var in hv.items():
                        for b in (0, 1):
                            h2 = 2 * h + b if h < n else n + (2 * h + b) % n
                            lit_b = bt if b else -bt
                            cnf.append([-var, -lit_b, hv2[h2]])
                hs = nxt
        for (pa, pb, t) in copies:
            ka = {k for (p, tt, k) in R if p == pa and tt == t}
            kb = {k for (p, tt, k) in R if p == pb and tt == t}
            for k in ka | kb:
                a = R.get((pa, t, k)); c = R.get((pb, t, k))
                if a is None:
                    cnf.append([-c])
                elif c is None:
                    cnf.append([-a])
                else:
                    cnf.append([-a, c]); cnf.append([a, -c])
        cc = CardEnc.atmost(lits=U, bound=cap, vpool=self.pool, encoding=EncType.totalizer)
        cnf.extend(cc.clauses)
        self.cnf = cnf

    def decode(self, model):
        s = set(l for l in model if l > 0)
        return {k: int(self.X[k] in s) for k in range(82) if self.U[k] in s}


class EncC:
    """Path encoding with transition variables and forward + backward support (unit propagation keeps
    every walk's history domains arc consistent).  Nodes are shared across panels with equal y-prefix.
    H[n,h]: history at node n;  E[n,h,b]: at node n with history h the letter has bit b (rank inv[h][y]).
      E -> H[n,h], E -> U_r, E -> (X_r == b), E -> H[child, push(h,b)] for every child,
      H[n,h] -> E[n,h,0] v E[n,h,1],  H[child,h'] -> OR E[n,h,b] with push(h,b)=h',
      exactly one history per node (root history = 1).
    Copy: forbid H[a,ha] & H[b,hb] when the two forced ranks differ.  Capacity: totalizer on U."""

    def __init__(self, inv, m, ys, copies, cap, card='totalizer'):
        from pysat.formula import CNF, IDPool
        from pysat.card import CardEnc, EncType
        self.pool = IDPool()
        v = self.pool.id
        n = 1 << m
        psh = lambda h, b: 2 * h + b if h < n else n + (2 * h + b) % n
        self.U = [v(('U', k)) for k in range(82)]
        self.X = [v(('X', k)) for k in range(82)]
        node, nn = canonical_nodes(ys)
        children = {}
        yv = {}
        roots = set()
        for p, y in enumerate(ys):
            for t in range(len(y)):
                a = node[(p, t)]
                yv[a] = y[t]
                if t == 0:
                    roots.add(a)
                if t + 1 < len(y):
                    children.setdefault(a, set()).add(node[(p, t + 1)])
        hsets = {}
        order = []
        for p, y in enumerate(ys):
            hs = {1}
            for t in range(len(y)):
                a = node[(p, t)]
                if a not in hsets:
                    hsets[a] = set(hs); order.append(a)
                hs = {psh(h, b) for h in hs for b in (0, 1)}
        cnf = CNF()
        H = lambda a, h: v(('H', a, h))
        E = lambda a, h, b: v(('E', a, h, b))
        incoming = {}
        for a in order:
            hs = sorted(hsets[a])
            cnf.append([H(a, h) for h in hs])
            for i in range(len(hs)):
                for j in range(i + 1, len(hs)):
                    cnf.append([-H(a, hs[i]), -H(a, hs[j])])
            if a in roots:
                cnf.append([H(a, 1)])
            for h in hs:
                r = inv[h][yv[a]]
                cnf.append([-H(a, h), E(a, h, 0), E(a, h, 1)])
                for b in (0, 1):
                    e = E(a, h, b)
                    cnf.append([-e, H(a, h)])
                    cnf.append([-e, self.U[r]])
                    cnf.append([-e, self.X[r] if b else -self.X[r]])
                    for c in children.get(a, ()):
                        cnf.append([-e, H(c, psh(h, b))])
                        incoming.setdefault((c, psh(h, b)), []).append(e)
        for (c, h2), es in incoming.items():
            cnf.append([-H(c, h2)] + es)
        for (pa, pb, t) in copies:
            a, b = node[(pa, t)], node[(pb, t)]
            for ha in hsets[a]:
                for hb in hsets[b]:
                    if inv[ha][yv[a]] != inv[hb][yv[b]]:
                        cnf.append([-H(a, ha), -H(b, hb)])
        etype = {'seqcounter': EncType.seqcounter, 'totalizer': EncType.totalizer,
                 'cardnetwrk': EncType.cardnetwrk}[card]
        cnf.extend(CardEnc.atmost(lits=self.U, bound=cap, vpool=self.pool, encoding=etype).clauses)
        self.cnf = cnf

    def decode(self, model):
        s = set(l for l in model if l > 0)
        return {k: int(self.X[k] in s) for k in range(82) if self.U[k] in s}
