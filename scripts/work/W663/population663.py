"""One-sided upper bound via exact per-graph top masses where practical."""
from trial663 import Counter, detail, inputs, math, time, save, OUT, json, w, gaps
from power663 import short_law, oracle, bin_tail
from tops663 import ceiling
from collections import defaultdict


def count(s):
    out=defaultdict(list)
    for u,v in zip(s,s[1:]): out[u].append(v)
    root=s[-1]
    core=[u for u in out if u!=root and len(out[u])>1]
    pos={u:i for i,u in enumerate(core)}
    M=[[0]*len(core) for _ in core]
    for i,u in enumerate(core):
        M[i][i]=len(out[u])
        for v in out[u]:
            # Unique outgoing choices until next branching vertex or terminal.
            while v!=root and v not in pos:
                v=out[v][0]
            if v!=root: M[i][pos[v]]-=1
    trees=w.support.det(M)
    labelled=trees*math.prod(math.factorial(len(row)-(u!=root)) for u,row in out.items())
    den=math.prod(math.factorial(m) for m in Counter(zip(s,s[1:])).values())
    assert labelled%den==0
    return labelled//den


def verify(obs,draw):
    checks=small=0
    for seq in [obs]+[draw(arm,i) for arm in ('base','neg') for i in range(24)]:
        for s in seq:
            size=count(s)
            assert size==w.support.count(s)
            checks+=1
            if size<=10000 and detail(s):
                h=Counter(map(gaps,w.support.trails(s)))
                row=ceiling(s,counter=count)
                if 'mass' in row:
                    assert (max(h),h[max(h)])==(row['top'],row['mass'])
                    small+=1
    return dict(checks=checks,small=small)


def main():
    start=time.monotonic()
    obs,draw,_=inputs()
    audit=verify(obs,draw)
    rows=defaultdict(Counter)
    n=19999
    for i in range(n):
        seq=draw('incidence',i)
        active=[s for s in seq if detail(s)]
        k=sum(len(p)-1 for s in active for _,_,p in detail(s))
        row=rows[k]
        row['n']+=1
        num=den=1
        for s in active:
            if len(s)<=46:
                h=short_law(s)
                num*=h[max(h)]
                den*=sum(h.values())
            else:
                result=ceiling(s,2000,count)
                if 'mass' not in result:
                    row['cap' if result.get('cap') else 'disjoint']+=1
                    num=0
                    break
                num*=result['mass']
                den*=count(s)
        assert 0<=num<=den
        row['constant']+=num==den
        row['oracle']+=oracle(num/den)
        row['exact']+=20*num<=den
        if num: row['reached']+=1-(1-num/den)**256
    assert sorted((k,r['n']) for k,r in rows.items())==[tuple(p) for p in json.loads(
        (OUT/'incidence.json').read_text())['incidence']['h']]
    ceiling_avg=math.fsum(r['oracle'] for r in rows.values())/n
    ub=ceiling_avg+math.sqrt(math.log(100)/(2*n))
    result=dict(audit=audit,rows=rows,mean=ceiling_avg,upper=ub,tail=bin_tail(ub),
                seconds=time.monotonic()-start)
    save('population',result)
    print(result)


if __name__=='__main__': main()
