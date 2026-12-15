"""Follow-up 14, equal-length feasibility under nested assumptions."""
from collections import Counter
import ctypes as ct
import json
from common import OUT, S, W, IDS, source, save
from solve import Budget, Test, singles, match_or_prove
from pairindex import Fast, joined
from practice import plants
from shared_block import lib, FULL

I,U=ct.c_int,ct.c_uint32


def supported(dom):
    hit,hall=match_or_prove(dom)
    if hit is None:
        assert len(set.union(*(set(W.bits(dom[j]))for j in hall)))<len(hall)
        return False
    assert len(set(hit.values()))==len(dom) and all(1<<j & dom[a] for a,j in hit.items())
    return True


def overlap(a,b,limit):
    # Direct product, checked against sets indexed by the right letter
    # and physical column. An absent letter permits every column.
    def array(d):
        return (U*(30*len(d)))(*(m.get(j,FULL) for m in d for j in range(30)))
    cap=min(limit,len(a)*len(b))
    result=(I*(2*cap))()
    count=lib.common_sets(array(a),array(b),len(a),len(b),cap,result)
    if count<0:
        raise TimeoutError('UNKNOWN join cap')
    refs=set(zip(result[:count*2:2],result[1:count*2:2]))
    pos=[[0]*30 for _ in range(30)]
    for i,d in enumerate(b):
        for j,m in d.items():
            for v in W.bits(FULL^m):
                pos[j][v]|=1<<i
    back=set()
    for i,d in enumerate(a):
        good=(1<<len(b))-1
        for j,m in d.items():
            forbidden=good
            for v in W.bits(m):
                forbidden&=pos[j][v]
            good^=forbidden
            if not good:
                break
        back.update((i,j)for j in W.bits(good))
    assert back==refs
    return sorted(refs)


def relaxed(T,obs,view,limit):
    xs=[list(v) for v in view]
    domains=[[T.domain(x,y)for x in panel]for panel,y in zip(xs,obs)]
    options=overlap(*domains,limit)
    found=False
    for i,j in options:
        d=domains[0][i].copy()
        for h,m in domains[1][j].items():
            d[h]=d.get(h,FULL)&m
        if not supported(d):
            continue
        found=True
        x=[xs[0][i],xs[1][j]]
        first=list(T.first(x,obs))
        # Replay possible initial bindings by scanning the physical
        # columns of each row, never using the inverse table.
        check=[]
        for q in T.c.Q:
            vals=[next((v for v,h in enumerate(T.c.C) if q[h]==y[0]),-1)for y in obs]
            if min(vals)>=0 and (vals[0]==vals[1])==(x[0][0]==x[1][0]):
                check.append(dict(zip((x[0][0],x[1][0]),vals)))
        assert first==check
        for choice in first:
            trial=d.copy()
            for a,v in choice.items():
                trial[a]&=1<<v
            if supported(trial):
                assert W.match(trial)
                return True,True,len(options)
    return found,False,len(options)


def trial(c,text,starts,ys,wires,ref,budget):
    budget.joins=0
    fast=Fast(c,budget)
    T=Test(c,budget)
    levels=[None]*4
    top=min(max(t for t,v in enumerate(s['stop'])if v)for s in ref['singles'])
    over=[singles(c,text,starts,y,24)[1][1] for y in ys]
    attempts=[]
    for n in range(top,19,-1):
        budget.check()
        if levels[2] is not None and n>24:
            continue
        obs=[y[:n] for y in ys]
        if n>=40:
            view=[Counter(text[i:i+n] for i in st if supported(T.domain(text[i:i+n],y)))
                  for st,y in zip(over,obs)]
        else:
            view=[Counter(text[i:i+n] for i in singles(c,text,starts,y,n)[1][0])for y in ys]
        record=[n,*map(len,view),0,0]
        attempts.append(record)
        if not all(view):
            continue
        if levels[0] is None:
            for v,y in zip(view,obs):
                assert W.match(T.domain(next(iter(v)),y))
            levels[0]=n
        if levels[2] is None:
            shared,common,count=relaxed(T,obs,view,2000000-budget.joins)
            budget.joins+=count
            record[3]=count
            if shared and levels[1] is None:
                levels[1]=n
            if common:
                levels[2]=n
        if n<=24 and levels[2] is not None:
            pool,why,_=joined(c,obs,view,2000000-budget.joins)
            record[4]=len(pool)+sum(why.values())
            budget.joins+=sum(why.values())
            for pair in pool:
                if fast.decide(pair,obs,wires)=='ok':
                    levels[3]=n
                    break
            if levels[3]:
                break
    assert all((a or 0)>=(b or 0)for a,b in zip(levels,levels[1:]))
    return dict(levels=levels,attempts=attempts,joins=budget.joins)


if __name__=='__main__':
    text,starts=source()
    budget=Budget(240)
    for c,rep,_,xs,ys,_,_ in plants(text,starts,2,'levels'):
        assert relaxed(Test(c,budget),ys,[Counter([x])for x in xs],1)==(True,True,1)
    w=S.L.eye_wires()
    rows=[]
    for ref in json.loads((OUT/'eyes.json').read_text())['rows']:
        c=S.cell(ref['cid'])
        ys,_=S.traces(c,w)
        row=trial(c,text,starts,[ys[0][:64],ys[6][:64]],[w[0],w[6]],ref,budget)
        print(c.cid,row['levels'],row['joins'],budget.elapsed(),flush=True)
        rows.append(dict(row,cid=c.cid))
    budget.check()
    save('ladder',dict(rows=rows,plants=24,cpu=budget.elapsed()))
