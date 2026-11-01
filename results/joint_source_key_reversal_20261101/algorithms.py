"""A: chronological paths; B: independently composed inverse-endpoint paths."""
from fractions import Fraction as F
from itertools import product
import math

def source_A(k,a):
    if not a:return F(1)
    p=k['nu'][a[0]]
    for x,y in zip(a,a[1:]):p*=k['T'][x][y]
    return p
def source_B(k,a):
    factors=([k['nu'][a[0]]]+[k['T'][a[t-1]][a[t]] for t in range(1,len(a))]) if a else []
    return F(math.prod(x.numerator for x in factors),math.prod(x.denominator for x in factors))
def schedules(m,n):
    if m['policy']=='persistent':
        for j,w in enumerate(m['weights']):yield (j,)*(n+1),w
    else:
        for ks in product(range(len(m['keys'])),repeat=n+1):
            yield ks,math.prod(m['weights'][j] for j in ks)
def paths_A(m):
    for n in range(m['maxn']+1):
        for a in product(range(2),repeat=n):
            for ks,w in schedules(m,n):
                k=m['keys'][ks[0]]; q=source_A(k,a)
                for x in range(m['n']):
                    path=[x]
                    for t,b in enumerate(a):path.append(m['keys'][ks[t+1]]['U'][b][path[-1]])
                    yield dict(n=n,a=list(a),ks=list(ks),x0=x,path=path,mass=w*q*k['rho'][x])
def paths_B(m):
    for n in range(m['maxn']+1):
        for a in product(range(2),repeat=n):
            for ks,w in schedules(m,n):
                inverses=[]; forward=list(range(m['n']))
                for t,b in enumerate(a):
                    p=m['keys'][ks[t+1]]['U'][b]; inv=[p.index(y) for y in range(m['n'])]
                    inverses.append(inv); forward=[p[y] for y in forward]
                rows=[]; k=m['keys'][ks[0]]
                for terminal in range(m['n']):
                    rev=[terminal]
                    for inv in reversed(inverses):rev.append(inv[rev[-1]])
                    trace=list(reversed(rev)); initial=forward.index(terminal)
                    assert initial==trace[0]
                    mass=w*source_B(k,a)*k['rho'][initial]
                    rows.append(dict(n=n,a=list(a),ks=list(ks),x0=initial,path=trace,mass=mass))
                yield from sorted(rows,key=lambda r:r['x0'])
def emit(m,r,oi):
    o=m['observers'][oi]; p=r['path']; ks=r['ks']
    def reader(t):return m['keys'][ks[t]]['readers'][oi] if m['keys'][ks[t]]['readers'] is not None else o['reader']
    if o['timing']=='edge':return tuple(reader(t)[x][y] for t,(x,y) in enumerate(zip(p,p[1:])))
    ts=range(len(p)) if o['timing']=='boundary' else range(len(p)-1) if o['timing']=='pre' else range(1,len(p))
    return tuple(reader(t)[p[t]] for t in ts)
def rowkeys(m):
    for oi,o in enumerate(m['observers']):
        for n in range(m['maxn']+1):
            length=n+1 if o['timing']=='boundary' else n
            for y in product(range(o['alphabet']),repeat=length):yield oi,n,y
def calculate(m,method):
    rows=list(paths_A(m) if method=='A' else paths_B(m))
    law={z:F(0) for z in rowkeys(m)}
    if method=='A':
        for r in rows:
            for oi in range(len(m['observers'])):law[oi,r['n'],emit(m,r,oi)]+=r['mass']
    else:
        # Independent inverse traces, then fiber/path-mass inner products per word.
        for oi,n,y in rowkeys(m):
            law[oi,n,y]=sum((r['mass'] for r in rows if r['n']==n and emit(m,r,oi)==y),F(0))
    return rows,law

def premises(m):
    """Finite sufficient specialization, preserving theta and key pairing."""
    inv=True;src=True;rho=True;weights=True;reader=True
    th=m['theta'];bar=m['kbar'];star=m['star'];N=m['n']
    for j,k in enumerate(m['keys']):
        h=m['keys'][bar[j]]
        weights &= m['weights'][j]==m['weights'][bar[j]]
        for a in range(2):
            p=k['U'][a]
            inv &= all(h['U'][star[a]][th[p[x]]]==th[x] for x in range(N))
            rho &= all(k['rho'][p[x]]==k['rho'][x] for x in range(N))
            src &= k['nu'][a]==h['nu'][star[a]]
            src &= sum(k['nu'][b]*k['T'][b][a] for b in range(2))==k['nu'][a]
            for b in range(2):src &= k['nu'][a]*k['T'][a][b]==h['nu'][star[b]]*h['T'][star[b]][star[a]]
        rho &= all(h['rho'][th[x]]==k['rho'][x] for x in range(N))
        for oi,o in enumerate(m['observers']):
            g=k['readers'][oi] if k['readers'] is not None else o['reader']
            z=h['readers'][oi] if h['readers'] is not None else o['reader']
            if o['timing']=='edge':reader &= all(g[x][y]==z[th[y]][th[x]] for x in range(N) for y in range(N))
            else:reader &= all(g[x]==z[th[x]] for x in range(N))
    return dict(inverse_pair=bool(inv),full_markov_source_factor=bool(src),invariant_independent_reset=bool(rho),
                key_pair_weights=bool(weights),even_unchanged_reader=bool(reader),persistent_key=m['policy']=='persistent')
def decision(m,law):
    pp=premises(m); diff=[]
    for oi,n,y in rowkeys(m):
        if (oi,n,y) in law and (oi,n,y[::-1]) in law and law[oi,n,y]!=law[oi,n,y[::-1]]:
            diff.append([oi,n,list(y),str(law[oi,n,y]),str(law[oi,n,y[::-1]])])
    contract=all(pp.values())
    return dict(premises=pp,contract=contract,prediction='REVERSIBLE' if contract else 'NO_CONTRACT',
                finite_reversible=not diff,discrepancies=diff,exact=m['complete'],rows=len(law))
