"""Simultaneous assignment. Use union of attainable per-letter sizes,
then branch on one optional bit. Unobserved names are interchangeable.
"""
import time
from common import domains, check

pop = int.bit_count if hasattr(int,'bit_count') else lambda v:bin(v).count('1')


class Limit:
    def __init__(self,deadline=None,nodes=5000000,joins=2000000):
        self.nodes=self.joins=0
        self.maxnodes=nodes;self.maxjoins=joins
        self.deadline=time.process_time()+1500 if deadline is None else deadline

    def visit(self,join=False):
        if time.process_time()>=self.deadline:raise TimeoutError('cpu')
        if join:
            if self.joins>=self.maxjoins:raise TimeoutError('joins')
            self.joins+=1
        else:
            if self.nodes>=self.maxnodes:raise TimeoutError('nodes')
            self.nodes+=1


def solve(p,s,lim):
    code,opts=domains(p,s)
    assert (code,opts)==domains(p,s,True)
    if code!=3:return code,None
    n,A=p.n,p.A
    whole=(1<<n)-1
    own=[0]*A
    req=[[] for _ in range(A)]
    arcs=[[] for _ in range(A)]
    for x,a,b,q in p.events(s):
        req[x].append((a,b,q))
        own[x]|=1<<b
        z=((1<<a)-1)^((1<<b)-1)
        z=z if a<=b else whole^z
        arcs[x].append((z,q))
        arcs[x].append((whole^z,[m-d for m,d in enumerate(q)]))
    observed=[x for x in range(A) if own[x]]
    unseen=[x for x in range(A) if not own[x]]
    for x in observed:
        arcs[x].append((whole,range(n+1)))

    if unseen:
        from branch import with_unseen
        result=with_unseen(n,A,req,arcs,own,observed,unseen,opts,lim)
        if result is not None:check(p,s,result)
        return (3 if result is None else 4),result

    def search(fixed,can,sizes):
        lim.visit()
        while True:
            used=sum(fixed)
            free=whole^used
            if pop(free)<len(unseen):return
            must=[0]*A
            todo=None
            union=0;overlap=0;changed=False
            for x in observed:
                pool=fixed[x]
                can[x]&=free
                before=can[x]
                limits=[(mask&can[x],pop(mask&pool),pop(mask&can[x]),q) for mask,q in arcs[x]]
                ms=[m for m in sizes[x] if all(c<=q[m]<=c+u for _,c,u,q in limits)]
                if not ms:return
                sizes[x]=ms
                for z,c,u,q in limits:
                    if not u:continue
                    if all(q[m]==c for m in ms):can[x]&=~z
                    elif all(q[m]==c+u for m in ms):must[x]|=z
                    elif all(q[m]>c for m in ms) and (todo is None or u<todo[0]):
                        todo=(u,z,x)
                changed |= (before!=can[x])
                overlap|=union&can[x]
                union|=can[x]
            if not unseen:
                if union!=free:return
                for x in observed:must[x]|=can[x]&~overlap
            already=0
            for x in observed:
                if must[x]&(~can[x]|already):return
                already|=must[x]
                fixed[x]|=must[x]
            if already or changed:continue
            if sum(min(sizes[x]) for x in observed)+len(unseen)>n:return
            if unseen or not free:
                if all(pop(fixed[x]) in sizes[x] for x in observed):
                    result=[-1]*n
                    for x in observed:
                        for i in range(n):
                            if fixed[x]>>i&1:result[i]=x
                    holes=[i for i,v in enumerate(result) if v<0]
                    for j,i in enumerate(holes):result[i]=unseen[j%len(unseen)]
                    check(p,s,result)
                    return result
            if not union:return
            if todo is None or not todo[1]&can[todo[2]]:
                x=min((x for x in observed if can[x]),key=lambda x:pop(can[x]))
                z=can[x]
            else:
                _,z,x=todo
                z&=can[x]
            b=z&-z
            yes=fixed.copy(); yes[x]|=b
            r=search(yes,can.copy(),sizes.copy())
            if r is not None:return r
            can[x]&=~b
            return search(fixed,can,sizes)
    result=search(own,[whole]*A,opts)
    return (3 if result is None else 4),result
