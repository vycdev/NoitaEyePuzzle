#!/usr/bin/env python3
"""Independent physical and projected SAT model, derived from the written law."""
import itertools, math, json, random, time
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType

def actions(n, reader, reads):
    candidates=[tuple(range(n))]
    for x,y,z in itertools.combinations(range(n),3):
        for cycle in ((x,y,z),(x,z,y)):
            t=list(range(n))
            for i in range(3): t[cycle[i]]=cycle[(i+1)%3]
            candidates.append(tuple(t))
    return [t for t in candidates if all((t[b]+1)%n != reader for b in reads)]

def gather(deck, t):
    n=len(deck); return tuple(deck[(t[p]+1)%n] for p in range(n))

def positions(deck, t):
    n=len(deck); loc=[0]*n
    for p,c in enumerate(deck): loc[c]=p
    inv=[0]*n
    for p,q in enumerate(t): inv[q]=p
    return tuple(inv[(loc[c]-1)%n] for c in range(n))

def physical(packet,key, trajectories=False):
    n=packet['n']; reads=packet['reads']; deck,ts=key
    if sorted(deck)!=list(range(n)) or len(ts)!=len(reads): return None
    if any(tuple(t) not in actions(n,reads[a],reads) for a,t in enumerate(ts)): return None
    out=[]; traces=[]
    for word in packet['words']:
        d=tuple(deck); body=[]; trace=[d]
        for a in word:
            body.append(d[reads[a]])
            loc=positions(d,ts[a]); d=gather(d,ts[a])
            assert all(d[loc[c]]==c for c in range(n))
            trace.append(d)
        out.append(body); traces.append(trace)
    return (out,traces) if trajectories else out

def canonical(deck, unseen):
    d=list(deck); sites=sorted(d.index(c) for c in unseen)
    for s,c in zip(sites,sorted(unseen)): d[s]=c
    return tuple(d)

def unseen(packet):
    return sorted(set(range(packet['n']))-set(itertools.chain.from_iterable(packet['cipher'])))

class Encoding:
    def __init__(self, packet, broken=False, supplied=None):
        self.p=packet; self.n=packet['n']; n=self.n; self.reads=packet['reads']; self.cnf=[]; self.top=0
        self.acts=[actions(n,r,self.reads) for r in self.reads]
        def variable(): self.top+=1; return self.top
        self.v=variable
        def one(xs):
            c=CardEnc.equals(lits=xs,bound=1,top_id=self.top,encoding=EncType.seqcounter)
            self.top=c.nv; self.cnf.extend(c.clauses)
        self.deck=[[variable() for p in range(n)] for c in range(n)]
        for row in self.deck: one(row)
        for p in range(n): one([self.deck[c][p] for c in range(n)])
        self.choice=[]; maps=[]
        for opts in self.acts:
            ch=[variable() for _ in opts]; self.choice.append(ch); one(ch)
            m=[[variable() for q in range(n)] for p in range(n)]; maps.append(m)
            for p in range(n): one(m[p])
            for lit,t in zip(ch,opts):
                for p in range(n): self.cnf.append([-lit,m[p][(t[p]+1)%n]])
        observed=sorted(set(itertools.chain.from_iterable(packet['cipher'])))
        for word,cipher in zip(packet['words'],packet['cipher']):
            states=[{c:self.deck[c] for c in observed}]
            for j,a in enumerate(word):
                old=states[-1]; new={c:[variable() for _ in range(n)] for c in observed}
                for c in observed:
                    one(new[c])
                    for p in range(n):
                        for q in range(n): self.cnf.append([-maps[a][p][q],-old[c][q],new[c][p]])
                self.cnf.append([old[cipher[j]][self.reads[a]]]); states.append(new)
        self.extra=0
        if broken:
            us=unseen(packet)
            for u,v in zip(us,us[1:]):
                for x in range(n):
                    for y in range(x+1): self.cnf.append([-self.deck[u][x],-self.deck[v][y]]); self.extra+=1
        if supplied is not None:
            deck,ts=supplied
            for p,c in enumerate(deck): self.cnf.append([self.deck[c][p]])
            for a,t in enumerate(ts): self.cnf.append([self.choice[a][self.acts[a].index(tuple(t))]])
    def model_key(self,model):
        positive=set(x for x in model if x>0); n=self.n
        deck=[None]*n
        for c in range(n):
            p=next(p for p in range(n) if self.deck[c][p] in positive); deck[p]=c
        ts=[self.acts[a][next(i for i,v in enumerate(ch) if v in positive)] for a,ch in enumerate(self.choice)]
        return (tuple(deck),tuple(ts))
    def solve(self, enumerate_all=False):
        keys=[]
        with Solver(name='cadical195',bootstrap_with=self.cnf) as solver:
            while solver.solve():
                key=self.model_key(solver.get_model()); keys.append(key)
                if not enumerate_all: break
                deck,ts=key
                block=[-self.deck[c][p] for p,c in enumerate(deck)]
                block += [-self.choice[a][self.acts[a].index(t)] for a,t in enumerate(ts)]
                solver.add_clause(block)
        return keys

def make(seed,n,a):
    rng=random.Random(seed); reads=list(range(0,2*a,2)); opts=[actions(n,r,reads) for r in reads]
    deck=list(range(n)); rng.shuffle(deck); ts=[rng.choice(x) for x in opts]
    shared=[i%a for i in range(8)]+[rng.randrange(a) for _ in range(8)]
    words=[shared[:k]+[rng.randrange(a) for _ in range(length-k)] for length,k in [(40,16),(48,16),(56,8)]]
    p={'n':n,'reads':reads,'shuffle':list(range(1,n))+[0], 'words':words,'cipher':[]}
    key=(tuple(deck),tuple(ts)); p['cipher']=physical(p,key)
    return p,key
