"""Fresh matched-inventory controls, with legal changed directed edges."""
from replay import *

def draw(w,d,R):
    if len(w)<=2: return w,0
    for attempt in range(1,1001):
        pool=list(w[1:-1])
        seq=[w[0]]
        while pool:
            L=[x for x in pool if x!=seq[-1]]
            if not L: break
            if len(seq)>=2:
                L=[x for x in L if ZERO[x][1]==ZERO[seq[-2]][d]] or L
            x=R.choice(L)
            seq.append(x)
            pool.remove(x)
        if not pool and seq[-1]!=w[-1]:
            return tuple(seq+[w[-1]]),attempt
    raise RuntimeError('run attempt cap')

def packet(runs,i):
    R=rng('hist-source',i)
    rr=[]
    attempts=[]
    for j,a,w in runs:
        u,k=draw(w,i%3,R)
        assert Counter(w)==Counter(u) and w[0]==u[0] and w[-1]==u[-1]
        assert all(x!=y for x,y in zip(u,u[1:]))
        rr.append((j,a,u))
        attempts.append(k)
    return rr,attempts

if __name__=='__main__':
    start=time.monotonic()
    runs=source()
    base=bodies()
    rows=[]
    for i in range(24):
        rr,L=packet(runs,i)
        blank=euler(rr,rng('hist-blank',i))
        record={'attempts':L}
        d=i%3
        for arm,seq in [('positive',rr),('blank',blank)]:
            s=test(seq,base,'hist-'+arm,i)
            check(seq,s)
            s['agree']=[sum((x//(25,5,1)[d]%5==0)==(y//5%5==0) for j,a,w in seq if (j>=6)==side for x,y in zip(w,w[2:])) for side in range(2)]
            if arm=='positive':
                s['real']=all(s[k][d]['r']>EPS for k in ('train','test'))
                s['detected']=s['passed'] and s['real'] and s['d']==d
            record[arm]=s
        rows.append(record)
    (OUT/'hist.json').write_text(json.dumps(dict(rows=rows,seconds=time.monotonic()-start))+'\n')
