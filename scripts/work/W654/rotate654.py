"""One preparation on the damaged panel. Preserve the missing token ID."""
from collections import Counter
from common654 import data, cpu, allmoves, solve, save, restore
from audit654 import read
from residual654 import reduced
from join654 import index, panel_signatures
from prep654 import variants
from continuations import canonical
from itertools import permutations
from functools import lru_cache

def candidates(p,m,n,z,rev):
    q=reduced(p,z,[])
    A=index(q,m,rev)
    B=index(q,n,rev)
    common=sorted(A.keys()&B.keys())
    if not common: return
    left=panel_signatures({k:A[k] for k in common},m,rev)
    right=panel_signatures({k:B[k] for k in common},n,rev)
    anchored=set(sum(q['crib'][1:],[]))|set(q['crib'][0][:30])
    blank=sorted(set(range(27))-anchored)
    base=q['crib'][0][30:]
    def coalesce(w):
        codes={}
        a=[]
        for t in w:
            if t not in anchored and t not in codes: codes[t]=blank[len(codes)]
            a.append(codes.get(t,t))
        return tuple(a)
    Aget=lru_cache(120)(left)
    Bget=lru_cache(120)(right)
    for f,k,u in variants(base):
        if k not in anchored and k!=blank[0] and k not in base: continue
        a=Aget(coalesce(u))
        clean=a-Bget(coalesce(u))
        if not clean: continue
        for j,g in permutations(range(6),2):
            short=u[:j]+u[j+1:]
            v=restore(short,g,u[j])
            if v==u: continue
            hits=clean&Bget(coalesce(v))
            if not hits: continue
            for t in sorted(anchored)+blank[:2]:
                hits-=Bget(coalesce(restore(short,j,t)))
                if not hits: break
            if hits:
                code,vals=min(hits)
                groups=[code[i:i+6] for i in range(0,48,6)]
                groups.insert(z,vals)
                sig=canonical(b''.join(groups))
                yield f+30,k,j+30,g+30,u,v,list(sig)

def run():
    start=cpu()
    grids=data()
    obj=[]
    for pair in [2]:
        p,r=grids[pair-1]
        moves,_=allmoves(pair,r)
        pairs=read('project')['rows'][str(pair)]['pairs']
        orders=sorted([(z,x,y) for z,a,b in pairs for x,y in [(a,b),(b,a)]],key=lambda e:(e[1]>8,e[1],e[2],e[0]))
        times=Counter()
        for z,x,y in orders:
            def first(rev): return next(candidates(p,moves[x-1],moves[y-1],z,rev),None)
            try:
                a,t=solve.timed(first,False,limit=30)
                b,u=solve.timed(first,True,limit=30)
                times[x,0]+=t
                times[x,1]+=u
                assert a==b
            except TimeoutError:
                print('UNKNOWN',pair,z,x,y,flush=True)
                obj.append([pair,z,x,y,'UNKNOWN'])
                continue
            obj.append([pair,z,x,y,t,u,a])
            if len(obj)%10==0 or a: print(len(obj),obj[-1][:6],bool(a),cpu()-start,flush=True)
            if a:
                print('hit',a,flush=True)
                assert max(times.values())<30
                save('rotate.json',dict(cpu=cpu()-start,rows=obj))
                return
        assert max(times.values())<30
        save('rotate.json',dict(cpu=cpu()-start,rows=obj))
if __name__=='__main__': run()
