"""DS marker is the *next* word's effective shift. Project by common digits."""
from collections import Counter, defaultdict
from functools import lru_cache
import itertools as it
import time
import model as m
import timing
import practice


def decide(rows,n,k,a,cap,deadline):
    bits = [1<<v for v in range(n)]
    branches=nodes=joins=deepest=0

    def tick():
        nonlocal branches
        if branches==m.LIMIT or (branches%128==0 and time.process_time()>deadline):
            raise m.Cap
        branches+=1

    @lru_cache(None)
    def ends(i,p,shift):
        seq=rows[i]
        transitions=[]
        values=0
        total=0
        for t in range(p,min(p+k,len(seq))+1):
            if t==len(seq):
                transitions.append((None,t,values))
                break
            if t>p:
                digit=(seq[t]-a*total)%n
                transitions.append((digit,t+1,values))
            delta=(seq[t]-shift)%n
            if delta==0:
                break
            total+=delta
            if cap<n-1:
                values |= bits[delta]
        return transitions

    def pack(groups,i,used):
        nonlocal joins
        if i==len(groups):
            return True
        for v in groups[i]:
            if (used|v).bit_count()<=cap:
                tick()
                joins+=1
                if pack(groups,i+1,used|v):
                    return True
        return False

    def visit(options,depth,initial):
        nonlocal nodes,deepest
        nodes+=1
        deepest=max(deepest,depth)
        if all(any(pos==len(rows[i]) for pos,u in opt) for i,opt in enumerate(options)):
            if cap>=n-1:
                return True
            groups=sorted([{u for pos,u in opt if pos==len(rows[i])}
                           for i,opt in enumerate(options)],key=len)
            # If no combination works we must still explore nonterminal options.
            if pack(groups,0,0):
                return True
            if all(all(pos==len(rows[i]) for pos,u in opt) for i,opt in enumerate(options)):
                return False
        legal=set(range(n))
        tables=[]
        for i,group in enumerate(options):
            table=defaultdict(set)
            v=rows[i]
            for p,mask in group:
                if p==len(v):
                    table[None].add((p,mask))
                    continue
                shift=v[p-1] if p else initial
                for d,q,u in ends(i,p,shift):
                    if (mask|u).bit_count()<=cap:
                        table[d].add((q,mask|u))
            if not table.get(None):
                legal.intersection_update(table)
                if not legal:
                    return False
            tables.append(table)
        # When all panels can retire, no digit need be consumed. Otherwise
        # at least one transition must be labelled by the next common digit.
        if all(tab.get(None) for tab in tables):
            if cap==n-1:
                return True
            if pack(sorted([{u for p,u in tab[None]} for tab in tables],key=len),0,0):
                return True
        for d in sorted(legal):
            if not any(d in tab for tab in tables):
                continue
            tick()
            nexts=[tab[None]|tab[d] for tab in tables]
            if cap<n-1:
                groups=sorted([{u for p,u in g} for g in nexts],key=len)
                if not pack(groups,0,0):
                    continue
            if visit(nexts,depth+1,initial):
                return True
        return False
    try:
        ok=False
        for d in range(n):
            tick()
            if visit([{(0,0)} for _ in rows],0,d):
                ok=True
                break
    except m.Cap:
        ok=None
    return dict(ok=ok,branches=branches,nodes=nodes,depth=deepest,joins=joins)


def main():
    t0=time.process_time()
    counts=Counter()
    for cap,a in it.product((1,2),range(3)):
        good=timing.oracle(3,(4,3),cap,2,3,a)
        for pk in it.product(*(map(bytes,it.product(range(3),repeat=j)) for j in (4,3))):
            answer=decide(pk,3,2,a,cap,t0+30)
            assert answer["ok"]==(pk in good)
            counts[str(pk in good)]+=1
    for frame,texts,code,digits,a,lang in practice.sample_packets():
        data=[timing.encoded([code[x] for x in s],digits,3,a,82) for s in texts]
        x=decide(data,82,32,a,81,t0+30)
        assert x["ok"] is True
        counts["prose"]+=1
    controls=time.process_time()-t0
    print(counts,controls,flush=True)
    t0=time.process_time()
    target="s82/F3U1/W"
    packet=m.inputs()[1][target][1]
    result={}
    for capacity in (81,36):
        y=decide(packet,82,32,7,capacity,t0+24)
        result[capacity]=y
        print(capacity,y,flush=True)
        if y["ok"] is False:
            break
    m.save("simultaneous.json",dict(target=target,a=7,practice=counts,control_cpu=controls,
                                    results=result,cpu=time.process_time()-t0))


if __name__=="__main__":
    main()
