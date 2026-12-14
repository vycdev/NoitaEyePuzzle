"""Follow-up 5. Symbolic reverse paths with two disjoint masks."""
from collections import Counter
import itertools
import json
import time
from boundary import OUT,H,G,P,S,save
from verify import sc

CAP=5000000


def incoming(tape,n,c):
    # List earlier starts u given the successor distance d. op=0 means
    # zero reader, op=r denotes acceptance and op=-r denotes duplicate.
    arcs=[[] for _ in tape]
    for u,r in enumerate(tape):
        if u>=c:
            arcs[u-c].append((u,r))
        if r and u>=n-r:
            arcs[u-(n-r)].append((u,-r))
    return arcs


def reverse(tape,n,c,strict):
    arcs=incoming(tape,n,c)
    states=[set() for _ in tape]
    if tape[c]:
        states[c].add((1<<tape[c],0))
    total=0
    sizes=Counter()
    empty=[]
    reach=[]
    best={a:[0,0] for a in range(1,n)}
    last=0
    for d,active in enumerate(states):
        if not active:
            continue
        if total+len(active)>CAP:
            return dict(capped=True,states=total,through=d-1)
        total+=len(active)
        last=d
        local=0
        for f,need in active:
            m=bin(f).count('1')
            local=max(local,m)
            sizes[m]+=1
            if strict:
                if not need:
                    empty.append((d,m))
                # All earlier accepts already represented by f must be
                # absent on entry, all pending duplicates present.
                t=m+bin(need).count('1')
                best[t][0]=max(best[t][0],d)
                best[t][1]=max(best[t][1],m)
            for u,op in arcs[d]:
                bit=1<<abs(op)
                if f&bit:
                    continue
                if op>0:
                    states[u].add((f|bit,need&~bit))
                elif op<0 and strict:
                    states[u].add((f,need|bit))
                else:
                    states[u].add((f,need))
        reach.append([d,len(active),local])
        active.clear()
    result=dict(capped=False,states=total,sizes=sizes,max_accepts=max(sizes,default=0),
                oldest=last,positions=len(reach),last_positions=reach[-10:])
    if strict:
        assert len(set(d for d,m in empty))==len(empty)
        for t in range(2,n):
            best[t]=list(map(max,zip(best[t-1],best[t])))
        result.update(empty=empty,capacity=best)
    return result


def tiny():
    counts=Counter()
    for n,length in ((3,8),(4,6)):
        for letters in itertools.product(range(n),repeat=length):
            tape=(0,)+letters
            for c in (n-1,n):
                r=reverse(tape,n,c,True)
                empty=[]
                best={j:[0,0] for j in range(1,n)}
                for start in range(1,length+1):
                    for preload in range(1<<(n-1)):
                        counts['suffixes']+=1
                        d=start
                        accepted={i for i in range(1,n) if preload&(1<<(i-1))}
                        new=0
                        while d>0:
                            a=tape[d]
                            if a in accepted:
                                d-=n-a
                            else:
                                d-=c
                                if a:
                                    accepted.add(a)
                                    new+=1
                                    if d==0:
                                        j=len(accepted)
                                        if not preload:
                                            empty.append((start,j))
                                        best[j]=[max(best[j][0],start),max(best[j][1],new)]
                assert r['empty']==empty and r['capacity']==best
                counts['tapes_costs']+=1
    return counts


def main():
    before=time.perf_counter()
    info=dict(tiny=tiny())
    print(info,flush=True)
    tape=[0]+[sc.fy(S*pow(G,-d,P)%P)[0].index(0) for d in range(1,H+1)]
    sizes=json.loads((OUT/'sizes.json').read_text())['cells']
    for c in (82,83):
        for strict in (False,True):
            v=reverse(tape,83,c,strict)
            if strict and not v['capped']:
                assert v['empty']==sorted((d,j) for j in range(1,83) for d in sizes[f'{c}/{j}']['ds'])
            info[f'{c}/{int(strict)}']=v
            print(c,strict,{k:v0 for k,v0 in v.items() if k not in ('sizes','empty','capacity')},flush=True)
    info['seconds']=time.perf_counter()-before
    save('ancestry',info)


if __name__=='__main__':
    main()
