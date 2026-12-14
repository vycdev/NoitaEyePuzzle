"""Replay all starts at the simplest members of the surviving symmetric regions."""
from fractions import Fraction as F
import json
from collections import Counter
from model import S,P,M,OUT,Budget,base,save,pm,pop_shuffle,holds,sha,shuffle


def choose_free(k,g,a):
    # Recover one physical path by chronological first completions for every start.
    depth={g:0}
    last=[-1]*83
    prev={}
    for d in range(g+1,g+4096*k+1):
        x=S*pow(M,1-d,P)%P
        v=int((82+a)*x/P+(1-a)/2)
        last[v]=d-1
        ranked=sorted(range(83),key=last.__getitem__)
        for i in (2,1): # 81 and 82 raw arrivals
            e=last[ranked[i]]
            if e not in depth or depth.get(d,0)>depth[e]:
                continue
            assert d-e<=4096
            depth[d]=depth[e]+1
            prev[d]=(e,ranked[0] if i==2 else ranked[2])
        if depth.get(d)==k:
            path=[]
            pos=d
            for _ in range(k):
                pos,h=prev[pos]
                path.append(h)
            assert pos==g
            return d,path
    raise AssertionError('no free-hold witness')


def window(k,g,a,hs):
    dates=[]
    for h in hs[::-1]:
        low,high=dates[-1] if dates else (g,g+1)
        ends=[]
        for t in (low,high):
            x=S*pow(M,-t,P)%P
            labels={h}
            for j in range(1,4097):
                labels.add(int((82+a)*x/P+(1-a)/2))
                if len(labels)==82:
                    ends.append(t+j)
                    break
                x=x*pow(M,-1,P)%P
            else:
                raise TimeoutError('window')
        assert ends[1]>ends[0]
        dates.append(ends)
    return range(*dates[-1])


def verify(seed,hs,a,cache):
    # Physical progression and independent W718 fraction routine. Cache only
    # identical physical row edges (same start, sampler, hold).
    x=seed
    orders=[]
    lengths=[]
    for h in hs:
        key=(x,a,h)
        if key not in cache:
            num,den=a.numerator,a.denominator
            used={h}
            arr=bytearray()
            y=x
            for step in range(1,4097):
                y=pm(y)
                j=(2*(82*den+num)*y+P*(den-num))//(2*P*den)
                if j in used:
                    continue
                used.add(j)
                arr.append(j)
                if len(used)==82:
                    missing,=set(range(83))-used
                    arr.append(missing)
                    break
            else:
                raise TimeoutError('forward')
            z,d,row=base.forward(x,83,(a,(1-a)/2),1,h)
            assert (z,d,bytes(row))==(y,step,bytes(arr))
            cache[key]=y,step,bytes(arr)
        x,s,w=cache[key]
        lengths.append(s)
        orders.append(w)
    return x,lengths,tuple(orders)


def group(cell,a,cache,c0,unions):
    alphabet,k,pol,_,f,m,s=cell
    assert f==1
    g=m-1+s
    if pol=='free':
        d,hs=choose_free(k,g,a)
        ds=range(d,d+1)
    else:
        hs=holds(k,pol)
        ds=window(k,g,a,hs)
    target=S*pow(M,-g,P)%P
    end,perm=pop_shuffle(target,m,s)
    assert end==S and (end,perm)==shuffle(target,m,s)
    suffixes={}
    orders={}
    rec=[]
    for d in ds:
        seed=S*pow(M,-d,P)%P
        x,steps,rows=verify(seed,hs,a,cache)
        assert x==target and sum(steps)+g==d
        assert shuffle(x,m,s)==(S,perm)
        assert base.deal(S)[2][74:]==c0 and pop_shuffle(S,83,0)[1][74:]==bytes(c0)
        ranks=tuple(bytes(v-(v>h) for v in row) for row,h in zip(rows,hs))
        suffix=tuple(steps[1:])
        rec.append([steps[0],suffixes.setdefault(suffix,len(suffixes)),orders.setdefault(ranks,len(orders))])
        if pol!='free':
            unions['seed'].add(seed)
            unions['orders'].add(rows)
            unions['ranked'].add(ranks)
            unions['ranked_input'].add((ranks,perm))
            unions['calls'].add(tuple(steps))
    digests=[sha(b''.join(r)) for r in orders]
    assert len(set(digests))==len(orders)
    return dict(a=str(a),b=str((1-a)/2),holds=hs,shuffle=m,singleton=s,perm=list(perm),sha256=sha(perm),
                range=[ds.start,ds.stop-1],first_seed=S*pow(M,-ds.start,P)%P,
                suffixes=list(suffixes),starts=rec,rank_sha256=digests)


def run():
    b=Budget()
    c0=base.check_deal()['c0']
    src=json.loads((OUT/'regions.json').read_text())
    unions={key:set() for key in ('seed','orders','ranked','ranked_input','calls')}
    stats=Counter()
    cache={}
    recipes=[]
    for i,info in src['results'].items():
        for ci,part in enumerate(info['components']):
            assert not part['shared']
            example=group(info['cell'],F(part['simplest']),cache,c0,unions)
            if info['cell'][2]!='free':
                assert any(u<=example['range'][0] and v>=example['range'][1] for u,v in part['distances'])
                stats['settings']+=1
                stats['starts']+=len(example['starts'])
                stats['rows']+=len(example['starts'])*info['cell'][1]
            else:
                stats['free_examples']+=1
            print(i,ci,part['simplest'],example['range'],len(example['rank_sha256']),len(cache),flush=True)
            recipes.append(dict(id=int(i),component=ci,**example))
            b.report()
    counts={k:len(v) for k,v in unions.items()}
    save('witnesses',dict(stats=stats,unique=counts,physical_edges=len(cache),recipes=recipes,time=b.report()))
    print(stats,counts,b.report())


if __name__=='__main__':
    run()
