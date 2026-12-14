"""Refine each directed comparison at every possible gap and space branch.
Compare the original and restored predictions where both readers are old.
The inserted position is deliberately left free, even for an inserted space.
"""
from collections import defaultdict
from common654 import data, cpu, allmoves, solve, save, OUT, damaged, restore
from forward654 import fixed, advance
from continuations import canonical
import transport, json

def records(p,m,reverse):
    old={x for r in p['crib'] for x in r[:30]}
    text=[r[:30] for r in p['crib']]
    wire=[r[:30] for r in p['glyphs']]
    if reverse:
        tab=transport.tables(text,m)
        rows=transport.fits(text,wire,m,tab)
    else:
        rows=((s,{x:g for g,x in d.items()}) for s,d in fixed(text,wire,m,27))
    result=[]
    for s,deck in rows:
        boards=[]
        for i,r in enumerate(text):
            if reverse:
                b=[deck.get(a,83+a) for a in [transport.trace(m,r,len(r),x) for x in range(83)]]
            else:
                b=[deck.get(x,83+x) for x in range(83)]
                for t in r: b=advance(b,m,t==26)
            boards.append(bytes(b))
        result.append((s,boards))
    return result

def emit(b,s,m,r,reverse):
    out=[]
    for j,t in enumerate(r):
        if t in s:
            out.append(b[transport.trace(m,r,j,s[t])] if reverse else b[s[t]])
        else: out.append(None)
        if not reverse: b=advance(b,m,t==26)
    return out

def agree(a,b,rev):
    if not rev:
        return canonical([x for x,y in zip(a,b) if x!=None and y!=None])==canonical([y for x,y in zip(a,b) if x!=None and y!=None])
    left={}
    right={}
    for x,y in zip(a,b,strict=True):
        if x is None or y is None: continue
        if x<83 or y<83:
            if x!=y: return False
        elif left.setdefault(x,y)!=y or right.setdefault(y,x)!=x: return False
    return True

def filter_options(p,i,A,B,m,n,rev):
    def predictions(records,m):
        for s,boards in records:
            original=[emit(b,s,m,r[30:],rev) for b,r in zip(boards,p['crib'])]
            yield sum(original[:i]+original[i+1:],[]),original[i],s,boards[i]
    got=set()
    orig=list(predictions(A,m))
    for other,_,s,b in predictions(B,n):
        for a,t,_,_ in orig:
            if not agree(a,other,rev): continue
            for z,short in enumerate(damaged(p['crib'][i],30)):
                for gap in range(30,36):
                    for tag in (0,26):
                        u=emit(b,s,n,restore(short,gap,tag)[30:],rev)
                        u[gap-30]=None
                        if agree(t+a,u+other,rev): got.add((z,gap,tag))
    return sorted(got)

def run():
    start=cpu()
    projections=json.loads((OUT/'project.json').read_text())['rows']
    report={}
    for k,(p,r) in enumerate(data(),1):
        if str(k) not in projections: continue
        moves,_=allmoves(k,r)
        pairs=projections[str(k)]['pairs']
        rows=[]
        times=defaultdict(float)
        for rev in (False,True):
            banks={}
            def get(x):
                if x not in banks:
                    banks[x],u=solve.timed(records,p,moves[x-1],rev,limit=30)
                    times[x]+=u
                return banks[x]
            opts=[]
            for i,a,b in pairs:
                for x,y in [(a,b),(b,a)]:
                    choices,t=solve.timed(filter_options,p,i,get(x),get(y),moves[x-1],moves[y-1],rev,limit=30)
                    times[y]+=t
                    if choices: opts.append((i,x,y,choices))
            rows.append(opts)
        assert rows[0]==rows[1] and max(times.values(),default=0)<30
        print(k,len(rows[0]),sum(len(o[3]) for o in rows[0]),cpu()-start,flush=True)
        report[k]=dict(directed=rows[0],combinedCPU=times)
        save('filter.json',dict(cpu=cpu()-start,rows=report))
if __name__=='__main__': run()
