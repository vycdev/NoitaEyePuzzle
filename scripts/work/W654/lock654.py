"""Generate matching wire paths synchronously with a one-token buffer."""
from common654 import data, cpu, solve, save, replace
from join654 import index
from forward654 import advance
from double654 import certify
from continuations import canonical
from itertools import product, permutations
from collections import Counter

def full(leg):
    s,free,b=leg
    s=s.copy()
    for t in range(27):
        if t not in s:
            s[t]=next(x for x in free if not any((x+i)%83 in s.values() for i in (-1,0,1)))
    return s,(),b

def edges(s,free,b):
    # All unassigned IDs may name any free site. Use the smallest unused
    # ID jointly on both sides when it has not appeared on either side.
    for t,x in s.items(): yield t,x,b[x]
    if free:
        for t in range(22,26):
            if t not in s:
                for x in free: yield t,x,b[x]

def next_state(s,free,b,t,x,m):
    if t not in s:
        s=s|{t:x}
        free=tuple(y for y in free if abs(y-x)>1)
    return s,free,bytes(advance(b,m,t==26))

def synth(m,n,left,right,code,j,g,base):
    def dfs(A,B,one,two,raw,eq,back,cost):
        at=len(one)
        if at==6:
            if cost!=2 or sum(x!=y for x,y in zip(one,two))<2: return
            if one[:j]+one[j+1:]==two[:j]+two[j+1:]: return
            assert one[:j]+one[j+1:]==two[:g]+two[g+1:]
            yield one,two,canonical(bytes(raw)+code)
            return
        before=at<min(j,g) or at>max(j,g)
        forcedA=two[-1] if j<at<=g else None
        forcedB=one[-1] if g<at<=j else None
        lookup={}
        for u,y,v in edges(*B):
            if forcedB is not None and u!=forcedB: continue
            tag=back.get(v,-1) if v>=170 else v
            lookup.setdefault(tag,[]).append((u,y,v))
        used=set(one+two)
        for t,x,h in edges(*A):
            if forcedA is not None and t!=forcedA: continue
            d=cost+(t!=base[at])
            if d>2 or d+5-at<2: continue
            if A[1] and t>=22 and t<26 and t not in used and t!=min(set(range(22,26))-used): continue
            tag=h if h<170 or h in eq else -1
            for u,y,v in lookup.get(tag,()):
                if before and t!=u: continue
                new=used|{t}
                if B[1] and 22<=u<26 and u not in new and u!=min(set(range(22,26))-new): continue
                if h>=170 and (h in eq and eq[h]!=v or v in back and back[v]!=h): continue
                na=next_state(*A,t,x,m)
                nb=next_state(*B,u,y,n)
                yield from dfs(na,nb,one+[t],two+[u],raw+[h],eq|{h:v},back|{v:h},d)
    yield from dfs(left,right,[],[],[],{},{},0)

def find(p,r,x,lazy,start,stats):
    q=solve.change(p,(5,33,1))
    m,n=r['offers'][x-1],r['offers'][2-x]
    A=index(q,m,False)
    B=index(q,n,False)
    base=q['crib'][0][30:]
    seen=set()
    pairs=sorted(permutations(range(6),2),key=lambda jg:(3 not in jg,abs(jg[0]-jg[1]),jg))
    for code in sorted(A.keys()&B.keys()):
        for left,right in product(A[code],B[code]):
            if not lazy: left,right=full(left),full(right)
            for j,g in pairs:
                stats['attempts']+=1
                if cpu()-start>27: return
                for one,two,sig in synth(m,n,left,right,code,j,g,base):
                    if cpu()-start>27: return
                    stats['emitted']+=1
                    k=(tuple(one),j,sig)
                    if k in seen: continue
                    seen.add(k)
                    stats['checked']+=1
                    edited=replace(q,0,q['crib'][0][:30]+one)
                    hit=certify(edited,r,sig,30+j,x,True)
                    if hit: return hit
    stats['complete']=1

def run():
    start=cpu()
    p,r=data()[6]
    obj={}
    for lazy in [False,True]:
        for x in (1,2):
            stats=Counter()
            try: hit,t=solve.timed(find,p,r,x,lazy,cpu(),stats,limit=30)
            except TimeoutError: hit,t=None,'UNKNOWN'
            print(lazy,x,t,stats,bool(hit),flush=True)
            obj[str((lazy,x))]=dict(stats=stats,cpu=t,witness=hit)
            save('lock.json',dict(cpu=cpu()-start,runs=obj))
            if hit: return
if __name__=='__main__': run()
