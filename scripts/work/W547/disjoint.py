"""Word-slot exact cover replay. Also allow arbitrary starts and partial lines."""
from base import *
from free import joined
from replay import windows,parse
from itertools import product, permutations,chain
from time import perf_counter

def problem(z):
    occ=defaultdict(list)
    for i,c in enumerate(z):occ[c].append(i)
    return sorted((pos for pos in occ.values() if len(pos)>1),key=lambda q:(-len(q),q))

def slots(rows):
    # For every tape slot, give the available position masks in its entire line.
    allslots=[]
    for row in rows:
        options={}
        for i,v in enumerate(row):
            options[v]=options.get(v,0)|(1<<(i+len(allslots)))
        allslots.extend([options]*len(row))
    return allslots

def test(problem,table,a):
    choices=[]
    for pos in problem:
        masks=[]
        for v in table[a+pos[0]]:
            partial=[0]
            for t in pos:
                pool=table[a+t].get(v,0)
                if not pool:
                    partial=[]
                    break
                extended=[]
                for used in partial:
                    free=pool&~used
                    while free:
                        bit=free&-free
                        extended.append(used|bit)
                        free-=bit
                partial=extended
                if not partial:break
            masks.extend(partial)
        if not masks:return 0,0
        choices.append(set(masks))
    # Build connected components of the intersection graph of option pools.
    # This avoids multiplying unrelated choices before discovering a conflict.
    components=[]
    for group in choices:
        region=0
        for mask in group:region|=mask
        members=[group]
        for j in reversed(range(len(components))):
            used,previous=components[j]
            if region&used:
                region|=used
                members.extend(previous)
                components.pop(j)
        components.append((region,members))
    def cover(todo):
        if not todo:return True
        pick=min(todo,key=len)
        if not pick:return False
        rest=todo.copy()
        rest.remove(pick)
        for mask in pick:
            remaining=[{m for m in choices if m&mask==0} for choices in rest]
            if all(remaining) and cover(remaining):return True
        return False
    return 1,int(all(cover(members) for region,members in components))

def tiny():
    g=rng('disjoint',0)
    for i in range(500):
        rows=[[g.randrange(3) for _ in range(g.randrange(1,4))] for j in range(3)]
        n=sum(map(len,rows))
        a=g.randrange(n)
        z=[g.randrange(4) for _ in range(g.randrange(1,n-a+1))]
        expected=any(len(set(zip(z,list(chain(*perm))[a:a+len(z)])))==len(set(z))
                     for perm in product(*map(permutations,rows)))
        assert test(problem(z),slots(rows),a)[1]==expected

def main():
    start=perf_counter()
    tiny()
    cases=[(N[p],j,shape,problem(z)) for p,j,shape,z in windows()]
    orig=json.loads((O/'order.json').read_text())['stats']
    check=defaultdict(Counter)
    stats=defaultdict(Counter)
    witnesses=[]
    with (D/'capacity.in').open('w') as f:
        print(len(cases),file=f)
        for p,j,shape,groups in cases:
            print(*shape,len(groups),file=f)
            for pos in groups:print(len(pos),*pos,file=f)
        for join,books2 in enumerate([parse(),joined()]):
            for l,runs in books2.items():
                for r,lines in enumerate(runs,1):
                    both,more,first,last=[[[fn(w) for w in line] for line in lines] for fn in
                       [lambda w:w[0]+w[-1],lambda w:w[0]+w[-2:],lambda w:w[0],lambda w:w[-1]]]
                    sizes=list(map(len,lines))
                    n=sum(sizes)
                    print(len(lines),*sizes,file=f)
                    for tape in [both,more]:
                        ix={}
                        print(*(ix.setdefault(v,len(ix)) for v in chain(*tape)),file=f)
                    tb,tm,tf,tl=map(slots,[both,more,first,last])
                    cuts=set(accumulate(sizes,initial=0))
                    for p,j,shape,groups in cases:
                        total=sum(shape)
                        key=f'{join} {l} {p} {j}'
                        d=stats[key]
                        d['n']+=max(0,n-total+1)
                        for a in range(n-total+1):
                            c,h=test(groups,tb,a)
                            d['classes']+=c
                            d['feasible']+=h
                            if h:
                                h2=test(groups,tm,a)[1]
                                d['suffix2']+=h2
                                witnesses.append([key,r,a,h2])
                            if join==0 and a in cuts and a+total in cuts and a+shape[0] in cuts and a+shape[0]+shape[1] in cuts:
                                for name,(u,v) in [('both',(c,h)),('first',test(groups,tf,a)),('last',test(groups,tl,a))]:
                                    for scope,ok in zip(SC,[shape[-1]==26,min(shape)==26,True]):
                                        if ok:check[f'{scope} {l} {name}'].update(n=1,classes=u,feasible=v)
    assert set(check)==set(orig)
    assert all(orig[k][t]==v for k,d in check.items() for t,v in d.items())
    print(len(witnesses),witnesses[:4])
    save('capacity.json',dict(stats=stats,known=check,witnesses=witnesses[:50],
                              bulk=receipt(D/'capacity.in'),seconds=perf_counter()-start))
if __name__=='__main__':main()
