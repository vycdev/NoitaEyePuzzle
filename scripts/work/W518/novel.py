"""One common effect, with disjoint label supports across the split."""
from replay import *

def novel(chart,runs,i):
    R=rng('novel-source',i)
    d=i%3
    L=[]
    for a,b in product((1,0),repeat=2):
        n=(8 if a==b else 0) if d==1 else (2 if a==b else 6)
        L+=R.sample([x for x in chart if ZERO[x][d]==a and ZERO[x][1]==b],n)
    train=[x for x in chart if x not in L]
    assert len(set(L))==16 and len(train)==67
    base=bodies()
    rr=[]
    for j,a,w in runs:
        group=train if j<6 else L
        u=[]
        for k in range(len(w)):
            banned={u[-1] if u else base[j][a-1]}
            if k+1==len(w) and a+len(w)<len(base[j]):
                banned.add(base[j][a+len(w)])
            allowed=[x for x in group if x not in banned]
            if k>=2:
                target=ZERO[u[-2]][d]^(R.random()>=.90)
                allowed=[x for x in allowed if ZERO[x][1]==target]
            u.append(R.choice(allowed))
        base[j][a:a+len(w)]=u
        rr.append((j,a,tuple(u)))
    assert all(all(x!=y for x,y in zip(b,b[1:])) for b in base)
    mids=[{x for j,a,w in rr if (j>=6)==side for x in w[1:-1]} for side in range(2)]
    assert not mids[0]&mids[1]
    return rr,base,list(map(len,mids))

if __name__=='__main__':
    start=time.monotonic()
    chart,runs=inputs()
    rows=[]
    for i in range(24):
        rr,base,mids=novel(chart,runs,i)
        blank=euler(rr,rng('novel-blank',i))
        record={'mids':mids}
        d=i%3
        for arm,seq in [('positive',rr),('blank',blank)]:
            s=test(seq,base,'novel-'+arm,i)
            check(seq,s)
            s['agree']=[sum((x//(25,5,1)[d]%5==0)==(y//5%5==0) for j,a,w in seq if (j>=6)==side for x,y in zip(w,w[2:])) for side in range(2)]
            if arm=='positive':
                s['real']=all(s[k][d]['r']>EPS for k in ('train','test'))
                s['detected']=s['passed'] and s['real'] and s['d']==d
            record[arm]=s
        rows.append(record)
    (OUT/'novel.json').write_text(json.dumps(dict(rows=rows,seconds=time.monotonic()-start))+'\n')
