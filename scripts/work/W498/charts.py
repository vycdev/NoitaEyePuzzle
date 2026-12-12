"""Finite chart audit on literal sorted ranks only."""
import itertools
from collections import Counter
import json
import time
from screen import OUT, ORDERS, ENDS, DIR, IDS, read, evaluate, holm, rng, shuffle
from replay import getpacket

P = list(itertools.permutations(range(5)))
V = list(itertools.permutations(range(3)))
T = list(itertools.product(range(5),repeat=3))
A = T[:83]


def margins(s):
    return [tuple(sum(x[i]==v for x in s) for v in range(5)) for i in range(3)]


def charts():
    ans=Counter()
    shared=Counter()
    def add(order,pp,bank,lo=None):
        vals=[25*pp[0][x[order[0]]]+5*pp[1][x[order[1]]]+pp[2][x[order[2]]] for x in A]
        if lo is not None and set(vals)!=set(range(lo,lo+83)):
            return
        rank=sorted(range(83),key=vals.__getitem__)
        group=tuple(rank[i] for i in IDS)
        # Reconstruct the physical labels via inverse place and inverse digit maps.
        for r,v in zip(IDS,group):
            y=T[sorted(vals)[r]]
            u=[pp[order.index(j)].index(y[order.index(j)]) for j in range(3)]
            assert int(''.join(map(str,u)),5)==v
        bank[group]+=1
    for order in V:
        for p in P:
            add(order,[p]*3,shared)
    m=margins(A)
    counts={}
    for lo in range(43):
        goal=margins(T[lo:lo+83])
        n=sum(ans.values())
        for order in V:
            if any(sorted(m[j])!=sorted(goal[i]) for i,j in enumerate(order)):
                continue
            opts=[[p for p in P if tuple(goal[i][v] for v in p)==m[j]] for i,j in enumerate(order)]
            for pp in itertools.product(*opts):
                add(order,pp,ans,lo)
        if sum(ans.values())>n:
            counts[lo]=sum(ans.values())-n
    assert counts=={0:432,17:432,25:432,42:432}
    assert sum(shared.values())==720
    return shared,ans


def allowed(w,rot):
    if len(w)<3 or len(set(w[:min(len(w),4)]))<min(len(w),4) or w[4:]!=w[:-4]:
        return None
    o=w+''.join(d for d in DIR if d not in w)
    o=o[:4]
    return min(o[i:]+o[:i] for i in range(4)) if rot else o


def assess(packet,groups):
    result={}
    for cut in (0,24):
        for labels in groups:
            book=dict(zip(labels,DIR))
            words=[evaluate([(i,book[x]) for i,x in enumerate(v[cut:]) if x in book]) for v in packet]
            for j,ss in enumerate(zip(*words)):
                n=sum(len(set(s))==4 for s in ss)
                for rot in (False,True):
                    key=f'{cut}/{ENDS[j]}/{int(rot)}'
                    rec=result.setdefault(key,dict(universal=-1,hits=0,max_ok=0,max_full=0))
                    valid=Counter(allowed(s,rot) for s in ss)
                    valid.pop(None,None)
                    ok=max(valid.values(),default=0)
                    full=Counter(allowed(s,rot) for s in ss if len(s)>=4)
                    full.pop(None,None)
                    rec['max_ok']=max(rec['max_ok'],ok)
                    rec['max_full']=max(rec['max_full'],max(full.values(),default=0))
                    if ok==9 and n>=3:
                        rec['hits']+=1
                        rec['universal']=max(rec['universal'],n)
    return result


def check(packet,groups):
    z={}
    for cut in (0,24):
        for labels in groups:
            records=[]
            for x in packet:
                v=x[cut:]
                pos=[[i for i,t in enumerate(v) if t==l] for l in labels]
                rows=[''.join(d for _,d in sorted((p[j],d) for p,d in zip(pos,DIR) if len(p)>j)) for j in range(2)]
                rows.append(''.join(DIR[labels.index(t)] for t in v if t in labels))
                records.append(rows)
            for j,col in enumerate(zip(*records)):
                for rot in (False,True):
                    key=f'{cut}/{ENDS[j]}/{int(rot)}'
                    a=z.setdefault(key,dict(universal=-1,hits=0,max_ok=0,max_full=0))
                    for o in ORDERS:
                        if rot and o[0]!='U':
                            continue
                        ref=o*(max(map(len,col))+1)
                        valid=[s for s in col if len(s)>=3 and (s in ref if rot else ref.startswith(s))]
                        full=sum(len(s)>=4 for s in valid)
                        a['max_ok']=max(a['max_ok'],len(valid))
                        a['max_full']=max(a['max_full'],full)
                        if len(valid)==9 and full>=3:
                            a['hits']+=1
                            a['universal']=max(a['universal'],full)
    return z


def main():
    start=time.monotonic()
    shared,compact=charts()
    # Enumerating all orders makes any internal rearrangement redundant.
    groups=sorted(set(tuple(sorted(g)) for g in shared+compact))
    print(len(shared),len(compact),len(groups),flush=True)
    identity=tuple(IDS)
    test=[list(identity)*2]*9
    for p in [test,test[:8]+[[10,15,20,5]*2],test[:8]+[[5,15,10,20]*2]]:
        assert assess(p,[identity])==check(p,[identity])
    assert assess(test,[identity])['0/return/0']['universal']==9
    p=read()
    obs=assess(list(p.values()),groups)
    assert obs==check(getpacket(),groups)
    print(obs,flush=True)
    result=dict(shared=len(shared),compact=len(compact),sets=len(groups),observed=obs)
    if any(v['hits'] for v in obs.values()):
        tails=Counter({k:1 for k in obs})
        for i in range(999):
            null=assess(list(shuffle(p,rng('N',i)).values()),groups)
            for k in obs:
                tails[k]+=null[k]['universal']>=obs[k]['universal']
        result['p']={k:n/1000 for k,n in tails.items()}
        result['holm']=holm(result['p'])
    (OUT/'charts.json').write_text(json.dumps(result,indent=2)+'\n')
    print(time.monotonic()-start)


if __name__=='__main__':
    main()
