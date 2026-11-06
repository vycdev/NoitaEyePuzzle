"""Explicit monotone local-domain death traces, task-owned copy of1104proofrelations."""
from m90_1108_common import *
def classes(m):return[a%2 for a in range(m['A'])]
def bits(mask):
    while mask:
        b = mask & -mask
        yield (b.bit_length() - 1)
        mask -= b

def matching(dom, n, filter_edges=True):
    """Exact square bipartite matching and alternating-cycle edge support."""
    owner = [-1] * n
    mate = [-1] * n

    def visit(g, seen):
        for s in bits(dom[g]):
            if seen[s]:
                continue
            seen[s] = True
            if owner[s] < 0 or visit(owner[s], seen):
                owner[s] = g
                mate[g] = s
                return True
        return False
    for g in sorted(range(n), key=lambda g: dom[g].bit_count()):
        if not visit(g, [False] * n):
            left = {g}
            right = set()
            todo = [g]
            while todo:
                v = todo.pop()
                for s in bits(dom[v]):
                    if s in right:
                        continue
                    right.add(s)
                    if owner[s] >= 0 and owner[s] not in left:
                        left.add(owner[s])
                        todo.append(owner[s])
            assert len(right) < len(left)
            return (None, dict(kind='HALL', glyphs=sorted(left), sites=sorted(right), deficiency=len(left) - len(right)))
    if not filter_edges:
        return (list(dom), dict(matching=mate))
    graph = [[owner[s] for s in bits(dom[g])] for g in range(n)]
    index = [-1] * n
    low = [0] * n
    stack = []
    on = [False] * n
    comp = [-1] * n
    counter = 0
    cc = 0

    def dfs(v):
        nonlocal counter, cc
        index[v] = low[v] = counter
        counter += 1
        stack.append(v)
        on[v] = True
        for w in graph[v]:
            if index[w] < 0:
                dfs(w)
                low[v] = min(low[v], low[w])
            elif on[w]:
                low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            while True:
                w = stack.pop()
                on[w] = False
                comp[w] = cc
                if w == v:
                    break
            cc += 1
    for v in range(n):
        if index[v] < 0:
            dfs(v)
    filtered = [sum((1 << s for s in bits(dom[g]) if comp[g] == comp[owner[s]])) for g in range(n)]
    return (filtered, dict(matching=mate, components=cc))

class Domain:

    def __init__(self, m, ct, crib=None, supplied=None, given_classmap=None, facts=None, use_matching=True):
        self.m = m
        self.ct = ct
        self.n = n = m['n']
        self.A = A = m['A']
        self.K = K = len(m['actions'])
        self.use_matching = use_matching
        self.values = []
        self.kind = []
        self.changed = 0
        self.trace = []
        self.fail = None
        self.iterations = 0
        self.matching_calls = 0
        self.all = (1 << n) - 1

        def var(mask, kind):
            i = len(self.values)
            self.values.append(mask)
            self.kind.append(kind)
            return i
        self.var = var
        self.initial = [var(1 << s, 'origin') for s in range(n)]
        self.names = [var(self.all if supplied is None else 1 << supplied.index(g), 'naming') for g in range(n)]
        unknown = m['rule'] == 'unknown' and given_classmap is None
        hm = classes(m) if given_classmap is None else given_classmap
        self.H = [var(3 if unknown else 1 << hm[a], 'classmap') for a in range(A)]
        self.trie = [dict(parent=-1, g=-1, depth=0, ch={})]
        self.paths = []
        for bi, row in enumerate(ct):
            node = 0
            path = []
            for t, g in enumerate(row):
                key = g if facts is None else (bi, t)
                if key not in self.trie[node]['ch']:
                    ch = len(self.trie)
                    self.trie[node]['ch'][key] = ch
                    self.trie.append(dict(parent=node, g=g, depth=t + 1, ch={}))
                node = self.trie[node]['ch'][key]
                path.append(node)
            self.paths.append(path)
        self.decks = {0: self.initial}
        self.pre = {}
        self.letters = {}
        self.actions = {}
        self.observations = []
        self.swaps = []
        self.source_rel = []
        allowed_nodes = set(range(1, len(self.trie))) if facts is None else {self.paths[b][t] for b, t in facts}
        taus = [[U[(x - 1) % n] for x in range(n)] for U in m['actions']]
        changed = sorted({s for tau in taus for s in range(n) if tau[s] != s})
        for node in range(1, len(self.trie)):
            info = self.trie[node]
            t = info['depth'] - 1
            deck = self.decks[info['parent']]
            self.pre[node] = deck
            a = var((1 << A) - 1, 'letter')
            p = var((1 << K) - 1, 'action')
            self.letters[node] = a
            self.actions[node] = p
            self.source_rel.append((a, p))
            if node in allowed_nodes:
                self.observations.append((a, self.names[info['g']], [deck[(s + t) % n] for s in m['bank']], node))
            new = deck.copy()
            if info['ch']:
                for s in changed:
                    y = var(self.all, 'origin')
                    new[(s + t) % n] = y
                    self.swaps.append((p, y, [deck[(tau[s] + t) % n] for tau in taus]))
            self.decks[node] = new
        if crib is not None:
            for bi, row in enumerate(crib):
                for t, a in enumerate(row):
                    self.narrow(self.letters[self.paths[bi][t]], 1 << a, dict(kind='CRIB', body=bi, position=t))

    def narrow(self, v, mask, reason=None):
        old = self.values[v]
        new = old & mask
        if new != old:
            self.trace.append(dict(variable=v,old=str(old),new=str(new),reason=reason))
            self.values[v] = new
            self.changed += 1
            if not new and self.fail is None:
                self.fail = dict(kind='EMPTY_VARIABLE', variable=v, variable_kind=self.kind[v], reason=reason)
        return new

    def run(self):
        tick = time.monotonic()
        while self.fail is None:
            before = self.changed
            self.iterations += 1
            d = self.values
            for a, p in self.source_rel:
                support = 0
                ad = 0
                for aa in bits(d[a]):
                    q = d[self.H[aa]] & d[p]
                    if q:
                        support |= q
                        ad |= 1 << aa
                self.narrow(a, ad, 'source-action')
                self.narrow(p, support, 'source-action')
                if d[a] and d[a] & d[a] - 1 == 0:
                    self.narrow(self.H[d[a].bit_length() - 1], d[p], 'singleton-source-action')
            for p, y, xs in self.swaps:
                union = 0
                pm = 0
                for c in bits(d[p]):
                    v = d[y] & d[xs[c]]
                    if v:
                        pm |= 1 << c
                        union |= v
                self.narrow(p, pm, 'conditional-transition')
                self.narrow(y, union, 'conditional-transition')
                if d[p] and d[p] & d[p] - 1 == 0:
                    self.narrow(xs[d[p].bit_length() - 1], d[y], 'forced-transition')
            for a, g, xs, node in self.observations:
                am = 0
                gm = 0
                for aa in bits(d[a]):
                    v = d[g] & d[xs[aa]]
                    if v:
                        am |= 1 << aa
                        gm |= v
                self.narrow(a, am, dict(kind='OBSERVATION', node=node))
                self.narrow(g, gm, dict(kind='OBSERVATION', node=node))
                if d[a] and d[a] & d[a] - 1 == 0:
                    self.narrow(xs[d[a].bit_length() - 1], d[g], 'forced-source-observation')
            if self.fail:
                break
            if self.use_matching:
                out, cert = matching([d[v] for v in self.names], self.n)
                self.matching_calls += 1
                if out is None:
                    self.fail = cert
                    break
                for v, mask in zip(self.names, out):
                    self.narrow(v, mask, 'exact-matching-support')
            if self.changed == before:
                break
        self.seconds = time.monotonic() - tick
        return self

    def summary(self):
        d = self.values
        hist = {}
        for kind in sorted(set(self.kind)):
            hist[kind] = dict(sorted(collections.Counter((d[v].bit_count() for v, k in enumerate(self.kind) if k == kind)).items()))
        pairs = []
        for a, g, xs, node in self.observations:
            pairs.append(sum(((d[g] & d[xs[aa]]).bit_count() for aa in bits(d[a]))))
        return dict(status='EMPTY' if self.fail else 'OPEN', seconds=self.seconds, iterations=self.iterations, matching_calls=self.matching_calls, deletions=self.changed, variables=len(d), trie_nodes=len(self.trie) - 1, histograms=hist, position_pairs=dict(total=sum(pairs), minimum=min(pairs, default=0), maximum=max(pairs, default=0), histogram=dict(sorted(collections.Counter(pairs).items()))), naming_domain_sizes=[d[v].bit_count() for v in self.names], naming_domains=[list(bits(d[v])) for v in self.names], failure=self.fail, relaxation_only=True)

    def witness_check(self, text, naming, h):
        """Every exact physical origin and source value must survive."""
        assert self.fail is None
        for g in range(self.n):
            assert self.values[self.names[g]] >> naming.index(g) & 1
        for a, c in enumerate(h):
            assert self.values[self.H[a]] >> c & 1
        for bi, row in enumerate(text):
            F = list(range(self.n))
            for t, aa in enumerate(row):
                node = self.paths[bi][t]
                assert self.values[self.letters[node]] >> aa & 1
                assert self.values[self.actions[node]] >> h[aa] & 1
                for s, v in enumerate(self.pre[node]):
                    assert self.values[v] >> F[(s - t) % self.n] & 1
                F = [F[x] for x in self.m['actions'][h[aa]]]
        return True
def trace_certificate(m,packet):
 m=dict(m,rule='parity');d=Domain(m,packet).run();assert d.fail is not None
 return dict(kind='full local fixedpoint trace',model=m,failure=d.fail,values=[str(v)for v in d.values],variable_kinds=d.kind,source_action_relations=d.source_rel,conditional_transition_relations=d.swaps,observation_relations=d.observations,naming_variables=d.names,narrowings=d.trace,iterations=d.iterations,implementation=pin(Path(__file__)),proof='Everytraceentryisamonotonedomainintersectionwiththefrozenexactlocalrelations;allnamingedgedeletionsuseexactmatching. No capsorsearchfailurearedeaths.')
