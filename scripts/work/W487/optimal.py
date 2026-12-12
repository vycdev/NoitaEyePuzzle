"""Realizable maximum planted agreement with each original run graph fixed."""
from itertools import permutations
from support import connected,each
from screen import *

ROOT=(-1,0,0)

def objective(w,d,target):
    return sum((x//[25,5,1][d]%5==0)==(y//5%5==target[m]) for x,m,y in zip(w,w[1:],w[2:]))

def witness(E):
    out=defaultdict(list)
    for x,y in E:
        out[x].append(y)
    stack=[ROOT]
    rev=[]
    while stack:
        x=stack[-1]
        if out[x]:
            stack.append(out[x].pop())
        else:
            rev.append(stack.pop())
    circuit=rev[::-1]
    assert len(circuit)==len(E)+1 and edges(circuit)==Counter(E)
    return tuple(m for m,port,b in circuit if port==1)

def maximum_agreement(w,d,target):
    # Split each visit into an incoming port and an outgoing port. Original
    # arcs fix port multiplicities. Binary pairings choose only internal arcs.
    aug=(-1,)+w+(-1,)
    fixed=[]
    ins=defaultdict(list)
    outs=defaultdict(list)
    for x,y in zip(aug,aug[1:]):
        left=ROOT if x==-1 else (x,2,-1 if y==-1 else int(DIG[y][1]==target[x]))
        right=ROOT if y==-1 else (y,1,-1 if x==-1 else ZERO[x][d])
        fixed.append((left,right))
        if x!=-1:
            outs[x].append(left)
        if y!=-1:
            ins[y].append(right)
    menus=[]
    for m in ins:
        tables={tuple(sorted(zip(ins[m],perm))) for perm in permutations(outs[m])}
        choices=sorted([(sum(x[-1]==y[-1] and x[-1]>=0 for x,y in L),L) for L in tables],reverse=True)
        menus.append(choices)
    upper=sum(opts[0][0] for opts in menus)
    best=-1
    best_path=None
    checked=0
    def search(i,value,E):
        nonlocal best,best_path,checked
        if i==len(menus):
            checked+=1
            if connected(E,ROOT):
                best=value
                best_path=witness(E)
            return
        for score,add in menus[i]:
            u=value-menus[i][0][0]+score
            if u<=best:
                break
            search(i+1,u,E+list(add))
    search(0,upper,fixed)
    assert best_path and edges(w)==edges(best_path) and best_path[0]==w[0] and best_path[-1]==w[-1]
    assert objective(best_path,d,target)==best
    return best,upper,checked,best_path

if __name__=='__main__':
    start=time.monotonic()
    chart,runs=inputs()
    primary=json.load(open(OUT/'primary.json'))
    sizes=json.load(open(OUT/'support.json'))['records']
    tiny={k:list(each(w)) for k,(_,_,w) in enumerate(runs) if sizes[k]['enumerated']}
    rows=[]
    for i,rec in enumerate(primary['plants']):
        R=rng('plant',i)
        target={m:R.randrange(5) for m in chart}
        case=[]
        rr=[]
        for k,(j,a,w) in enumerate(runs):
            v,u,n,path=maximum_agreement(w,i%3,target)
            if k in tiny:
                assert v==max(objective(t,i%3,target) for t in tiny[k])
            case.append([v,u,n])
            rr.append((j,a,path))
        assoc=association(rr,i%3,target)
        optimum=[sum(v for (v,u,n),(j,a,w) in zip(case,runs) if (j>=6)==side) for side in range(2)]
        gaps=[x-y[0] for x,y in zip(optimum,rec['association'])]
        assert all(g>=0 for g in gaps) and [x[0] for x in assoc]==optimum
        rows.append(dict(case=i,by_run=case,optimum=optimum,gaps=gaps,witness_association=assoc))
    print('gaps',Counter(tuple(r['gaps']) for r in rows))
    print('relaxation gaps',sum(v<u for r in rows for v,u,n in r['by_run']))
    print('max leaves',max(n for r in rows for v,u,n in r['by_run']))
    (OUT/'optimal.json').write_text(json.dumps(dict(rows=rows,seconds=time.monotonic()-start))+'\n')
