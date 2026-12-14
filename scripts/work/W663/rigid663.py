"""First-to-last segment factorization as a sufficient test for a fixed gap."""
from trial663 import Counter, detail, inputs, gaps, math, time, save, OUT, json, old
from priority663 import search, count, oracle, bin_tail
from itertools import product


def middle(t,e):
    indices=[i for i,z in enumerate(zip(t,t[1:])) if z==e]
    i,j=indices[0],indices[-1]
    return sorted(zip(t[i+1:j],t[i+2:j+1]))


def solve(s,audit=False):
    n=count(s)
    locked=set()
    offset=0
    proofs=[]
    for a,b,pos in detail(s):
        i,j=pos[0],pos[-1]
        inside=count(s[i+1:j+1])
        exterior=count(s[:i+1]+s[j+1:])
        assert inside*exterior<=n
        proofs.append(dict(edge=[a,b],offsets=[i,j],inside=inside,outside=exterior))
        if audit:
            target=middle(s,(a,b))
            assert sum(middle(t,(a,b))==target for t in old.exact(s))==inside*exterior
        if inside*exterior==n:
            locked.add((a,b))
            offset+=j-i
    if len(locked)==len(proofs):
        t,c,k=0,n,0
    else:
        t,c,k=search(s,ignore=locked)
    return dict(total=n,segments=proofs,offset=offset,fixed=len(locked),states=k,
                top=None if t is None else t+offset,mass=c)


def audit(obs,draw):
    tiny=controls=0
    for s in product(range(3),repeat=9):
        if not all(a!=b for a,b in zip(s,s[1:])) or not detail(s):continue
        row=solve(s,True)
        h=Counter(map(gaps,old.exact(s)))
        assert (row['top'],row['mass'])==(max(h),h[max(h)])
        tiny+=1
    ref=json.loads((OUT/'tops.json').read_text())
    for arm,source in [('pos','base'),('neg','neg'),('eye','eye')]:
        for i,row in enumerate(ref[arm] if arm!='eye' else [ref['eye']]):
            seq=draw(source,i) if arm!='eye' else obs
            for t in row['rows']:
                check=solve(seq[t['index']])
                assert (check['top'],check['mass'])==(t['top'],t['mass'])
                controls+=1
    return dict(tiny=tiny,controls=controls)


def main():
    start=time.monotonic()
    obs,draw,_=inputs()
    checks=audit(obs,draw)
    ids=sorted(i for j in range(2) for i in
               json.loads((OUT/f'priority{j}.json').read_text())['unresolved'])
    o=json.loads((OUT/'priority.json').read_text())
    rows=[]
    unfinished=[]
    exact=o['exact']*19999-len(ids)
    solved=[]
    fixed=0
    for i in ids:
        seq=draw('incidence',i)
        spans={j:solve(s) for j,s in enumerate(seq) if detail(s)}
        rows.append(dict(i=i,spans=spans))
        if any(s['mass'] is None for s in spans.values()):
            unfinished.append(i)
            continue
        num=math.prod(s['mass'] for s in spans.values())
        den=math.prod(s['total'] for s in spans.values())
        exact+=num*20<=den
        fixed+=num==den
        solved.append(oracle(num/den))
    low=o['low']+math.fsum(solved)/19999
    high=low+len(unfinished)/19999
    upper=high+math.sqrt(math.log(100)/(2*19999))
    assert o['low']<=low<=high<=o['high']+1e-10
    info=dict(audit=checks,n=len(ids),unresolved=unfinished,low=low,high=high,
              exact_low=exact/19999,exact_high=(exact+len(unfinished))/19999,fixed=fixed,
              upper=upper,tail=bin_tail(upper),seconds=time.monotonic()-start)
    save('rigid',dict(**info,rows=rows))
    print(info)


if __name__=='__main__':main()
