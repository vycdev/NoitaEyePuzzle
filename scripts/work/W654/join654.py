"""Resolve a displaced two-or-more-cell collision on a prepared panel."""
from collections import defaultdict
from common654 import data, cpu, solve, save, digest, restore
from cached654 import prepared, clockmask
from filter654 import records, emit
from double654 import extensions, certify, prepare
from continuations import canonical
from forward654 import advance
from itertools import permutations
import transport

def index(q,m,rev):
    other=q['crib'][1:]
    active=set(sum(other,[]))
    result=defaultdict(list)
    for s,bs in records(q,m,rev):
        for sites in extensions(s,m,active,rev):
            sig=[v for b,r in zip(bs[1:],other) for v in emit(b,sites,m,r[30:],rev)]
            names={}
            code=bytes(names.setdefault(t,83+len(names)) if t>=83 else t for t in sig)
            # Do not keep arbitrary completions for unused reader names.
            fixed={t:sites[t] for t in active|s.keys()}
            root=bytes(names.get(t,170+t-83) if t>=83 else t for t in bs[0])
            free=tuple(x for x in range(83) if m[x]!=82 and all((x+i)%83 not in fixed.values() for i in (-1,0,1)))
            result[code].append((fixed,free,root))
    return result

def panel_signatures(index,m,rev):
    cache={}
    def table(root,mask):
        if (root,mask) not in cache:
            row=[26 if mask>>j&1 else 0 for j in range(6)]
            b=root
            tables=[]
            for j,t in enumerate(row):
                if rev:
                    tables.append(bytes(root[transport.trace(m,row,j,x)] for x in range(83)))
                else:
                    tables.append(b)
                    b=bytes(advance(b,m,t==26))
            cache[root,mask]=tables
        return cache[root,mask]
    def get(row):
        mask=clockmask(row)
        values=set()
        for code,group in index.items():
            for fixed,free,root in group:
                board=table(root,mask)
                unknown=sorted(set(row)-fixed.keys())
                for xs in permutations(free,len(unknown)):
                    if len(xs)>1 and any(x+1 in xs for x in xs): continue
                    s=fixed|dict(zip(unknown,xs))
                    names={}
                    raw=[b[s[t]] for b,t in zip(board,row)]
                    obs=bytes(names.setdefault(v,170+len(names)) if v>=170 else v for v in raw)
                    values.add((code,obs))
        return values
    return get

def reduce_names(item):
    z,k,j,g,t=item
    names={}
    def f(u): return names.setdefault(u,22+len(names)) if u in range(22,26) else u
    return z,f(k),j,g,f(t)

def compute(p,r,x,rev):
    m,n=r['offers'][x-1],r['offers'][2-x]
    options=prepared(p,r,rev,x)
    groups=defaultdict(list)
    for item in options: groups[reduce_names(item)].append(item)
    q=solve.change(p,(5,33,1))
    a=index(q,m,rev)
    b=index(q,n,rev)
    common=sorted(a.keys()&b.keys())
    A=panel_signatures({k:a[k] for k in common},m,rev)
    B=panel_signatures({k:b[k] for k in common},n,rev)
    memo={}
    positives=[]
    for z,k,j,g,t in sorted(groups):
        q=prepare(p,z,k)
        w=q['crib'][0]
        short=w[:j]+w[j+1:]
        alt=restore(short,g,t)
        if (z,k) not in memo: memo[z,k]=A(w[30:])
        overlap=memo[z,k]&B(alt[30:])
        if not overlap: continue
        joint=sorted(canonical(first+code) for code,first in overlap)
        positives.append(([z,k,j,g,t],len(joint),digest([s.hex() for s in joint])))
        for sig in joint:
            hit=certify(q,r,sig,j,x,True)
            if hit: return dict(options=len(options),groups=len(groups),common=len(common),positives=positives,witness=hit|dict(preparation=[z,k]))
    return dict(options=len(options),groups=len(groups),common=len(common),positives=positives,witness=None)

def run():
    start=cpu()
    p,r=data()[6]
    obj={}
    for x in (1,2):
        a,u=solve.timed(compute,p,r,x,False,limit=30)
        print(x,'forward',u,len(a['positives']),bool(a['witness']),flush=True)
        b,v=solve.timed(compute,p,r,x,True,limit=30)
        assert a==b
        print(x,'reverse',v,flush=True)
        obj[x]=a|dict(cpu=[u,v])
        save('joined.json',dict(cpu=cpu()-start,rows=obj))
        if a['witness']: break
if __name__=='__main__': run()
