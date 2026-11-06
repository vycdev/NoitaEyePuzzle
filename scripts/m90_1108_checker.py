"""Owned native wrapper and separate literal fixed-point implementation."""
from m90_1108_models import *
from m90_1108_profiles import match
import ctypes
import numpy as np

def build():
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/m90_1108_native.cpp'),'-o',str(G/'legality.dylib')],check=True)
 subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts/rt1065_native.cpp'),'-o',str(G/'independent.dylib')],check=True)
class Native:
 def __init__(self):
  self.fn=ctypes.CDLL(str(G/'legality.dylib')).m90_check;self.fn.argtypes=[ctypes.c_void_p,ctypes.c_void_p,*([ctypes.c_int]*3),ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p]
 def check(self,m,packet,tier=2):
  xs=[np.array(sum(packet,[]),dtype=np.int32),np.array(list(map(len,packet)),dtype=np.int32),np.array(m['bank'],dtype=np.int32),np.array(sum(m['actions'],[]),dtype=np.int32),np.zeros(6,dtype=np.int32)]
  tick=time.perf_counter();self.fn(xs[0].ctypes.data,xs[1].ctypes.data,len(packet),m['n'],m['A'],xs[2].ctypes.data,xs[3].ctypes.data,tier,xs[4].ctypes.data)
  out=dict(zip(['tier','glyph','body','clock','rounds','naming_sum'],map(int,xs[4])));out.update(status='EMPTY'if out['tier']else'OPEN',seconds=time.perf_counter()-tick,relaxation_only=True);return out

def origins(m,T):
 n=m['n'];paths=[1<<s for s in range(n)];out=[]
 for t in range(T):
  z=0
  for s in m['bank']:z|=paths[s]
  out.append(z);paths=[paths[m['actions'][0][s]]|paths[m['actions'][1][s]]for s in range(n)]
 return out

def unary(m,packet):
 Rr=origins(m,max(map(len,packet)));dom=[(1<<m['n'])-1]*m['n'];seen=collections.defaultdict(list)
 for b,row in enumerate(packet):
  for t,g in enumerate(row):dom[g]&=Rr[t];seen[g].append([b,t,g])
 cert=match(dom,True)
 if cert['status']=='EMPTY':cert['facts']=[q for g in cert['glyphs']for q in seen[g]];cert['domains']={str(g):str(dom[g])for g in cert['glyphs']}
 return dict(status=cert['status'],certificate=cert,domains=dom)

def brute(m,packet):
 n=m['n'];count=0
 for naming in itertools.permutations(range(n)):
  good=True
  for row in packet:
   cards=list(naming)
   for g in row:
    s=cards.index(g)
    if s not in m['bank']:good=False;break
    a=m['bank'].index(s);cards=[cards[x]for x in m['actions'][a%2]]
   if not good:break
  count+=good
 return count

# A physically literal checker is copied as definitions into this owned module.
# Its domains are sets, actions use direct array positions, bodies are unmerged,
# and matching support is computed with independent alternating reachability.
def naive_match(domains,n):
 assigned={}
 def add(g,seen):
  for s in sorted(domains[g]):
   if s in seen:continue
   seen.add(s)
   if s not in assigned or add(assigned[s],seen):assigned[s]=g;return True
  return False
 for g in sorted(range(n),key=lambda q:len(domains[q])):
  if not add(g,set()):return dict(status='EMPTY')
 return dict(status='OPEN',matching=[next(s for s,g2 in assigned.items()if g2==g)for g in range(n)])

def literal_fixedpoint(model, ct, facts):
    """Separate literal-card conditional-union checker for non-unary cores.

This uses physical slot arrays directly, rather than the production conjugated
swap coordinates. No branching. Matching edge support is computed by transitive
reachability of the alternating graph, separately from production SCCs.
"""
    n = model['n']
    A = model['A']
    vals = []

    def new(s):
        vals.append(set(s))
        return len(vals) - 1
    root = [new({s}) for s in range(n)]
    names = [new(range(n)) for g in range(n)]
    H = [new({0, 1} if False else {a % 2}) for a in range(A)]
    rel = []
    trans = []
    obs = []
    keep = {(b, t): g for b, t, g in facts}
    for b, row in enumerate(ct):
        deck = root.copy()
        for t in range(len(row)):
            a = new(range(A))
            p = new(range(2))
            rel.append((a, p))
            if (b, t) in keep:
                obs.append((a, names[keep[b, t]], [deck[s] for s in model['bank']]))
            out = []
            for s in range(n):
                candidates = [deck[U[s]] for U in model['actions']]
                if candidates[0] == candidates[1]:
                    out.append(candidates[0])
                else:
                    z = new(range(n))
                    trans.append((p, z, candidates))
                    out.append(z)
            deck = out
    iterations = 0
    while True:
        iterations += 1
        changed = False

        def intersect(v, s):
            nonlocal changed
            q = vals[v] & s
            if q != vals[v]:
                changed = True
                vals[v] = q
        for a, p in rel:
            valid = {aa for aa in vals[a] if vals[H[aa]] & vals[p]}
            possible = set().union(*(vals[H[aa]] & vals[p] for aa in valid)) if valid else set()
            intersect(a, valid)
            intersect(p, possible)
            if len(vals[a]) == 1:
                intersect(H[next(iter(vals[a]))], vals[p])
        for p, z, xs in trans:
            valid = {c for c in vals[p] if vals[z] & vals[xs[c]]}
            intersect(p, valid)
            intersect(z, set().union(*(vals[xs[c]] for c in valid)) if valid else set())
            if len(vals[p]) == 1:
                intersect(xs[next(iter(vals[p]))], vals[z])
        for a, g, xs in obs:
            valid = {aa for aa in vals[a] if vals[g] & vals[xs[aa]]}
            intersect(a, valid)
            intersect(g, set().union(*(vals[xs[aa]] for aa in valid)) if valid else set())
            if len(vals[a]) == 1:
                intersect(xs[next(iter(vals[a]))], vals[g])
        if any((not s for s in vals)):
            return dict(status='EMPTY', reason='empty_literal_card_domain', iterations=iterations)
        mat = naive_match([vals[v] for v in names], n)
        if mat['status'] == 'EMPTY':
            return dict(status='EMPTY', reason='Hall', certificate=mat, iterations=iterations)
        mate = mat['matching']
        owner = {s: g for g, s in enumerate(mate)}
        reach = [{owner[s] for s in vals[v]} for v in names]
        for k in range(n):
            for g in range(n):
                if k in reach[g]:
                    reach[g] |= reach[k]
        for g, v in enumerate(names):
            intersect(v, {s for s in vals[v] if g in reach[owner[s]]})
        if not changed:
            return dict(status='OPEN', iterations=iterations, naming_domain_sizes=[len(vals[v]) for v in names])
