"""Look for a prepared pair-2 shift on the single-panel projection pairs."""
from common654 import data, cpu, allmoves, solve, save, restore
from audit654 import read
from residual654 import reduced
from join654 import index, panel_signatures
from prep654 import variants
from continuations import canonical
from functools import lru_cache

def candidate(p,m,n,z,rev,strict):
    q=reduced(p,z,[])
    A=index(q,m,rev)
    B=index(q,n,rev)
    common=sorted(A.keys()&B.keys())
    if not common: return
    left=panel_signatures({k:A[k] for k in common},m,rev)
    right=panel_signatures({k:B[k] for k in common},n,rev)
    base=q['crib'][0][30:]
    targets=range(22)
    Bget=lru_cache(120)(right)
    for f,k,u in variants(base):
        if 20<k<26: continue
        a=left(u)-Bget(tuple(u))
        if not a: continue
        for j in range(6):
            short=u[:j]+u[j+1:]
            if not strict and not any(u[l]==u[j] for l in [j-1,j+1] if 0<=l<6): continue
            clean=a.copy()
            for t in [*targets,26]:
                clean-=Bget(tuple(restore(short,j,t)))
                if not clean: break
            if not clean: continue
            for g in range(6):
                if g==j: continue
                if not strict and u[g]!=u[j]: continue
                for t in [*targets,26]:
                    v=restore(short,g,t)
                    if sum(x!=y for x,y in zip(u,v))<1+int(strict): continue
                    hits=clean&Bget(tuple(v))
                    if hits:
                        code,vals=min(hits)
                        groups=[code[i:i+6] for i in range(0,48,6)]
                        groups.insert(z,vals)
                        sig=canonical(b''.join(groups))
                        return f+30,k,j+30,g+30,u,v,list(sig)

def run():
    start=cpu()
    p,r=data()[1]
    moves,_=allmoves(2,r)
    trips=[(z,x[0],choices[0][0]) for x,z,js,choices in read('cross')['events']]
    obj=[]
    for strict in (False,True):
        for z,x,y in trips:
            a,u=solve.timed(candidate,p,moves[x-1],moves[y-1],z,False,strict,limit=30)
            b,v=solve.timed(candidate,p,moves[x-1],moves[y-1],z,True,strict,limit=30)
            assert a==b
            print(strict,z,x,y,u,v,bool(a),flush=True)
            obj.append([strict,z,x,y,u,v,a])
            save('prepcross.json',dict(cpu=cpu()-start,rows=obj))
            if a: break
if __name__=='__main__': run()
