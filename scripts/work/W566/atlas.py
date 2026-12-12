"""Catalogue-conditioned robustness check. No compiled code required."""
from collections import defaultdict
from main import (A, P, L, Panel, FREE, save, rng, eyes, replay, time, Counter, json, OUT)

EXPECTED=sorted((P.index(row['bodies'][0]),P.index(row['bodies'][1]),
                 row['coordinates'][0][0],row['coordinates'][1][0],
                 row['coordinates'][0][1]-row['coordinates'][0][0]) for row in A)
FLANK=[{24} for _ in P]
for j,k,u,v,n in EXPECTED:
    FLANK[j].update((u-1,u+n))
    FLANK[k].update((v-1,v+n))

def cuts(ws):
    return [max((next((x for x,(a,b) in enumerate(zip(w,v)) if a!=b),min(len(w),len(v)))
                 for v in ws[:j]),default=0) for j,w in enumerate(ws)]

def gaps(w):
    last={}
    prev=[255]*len(w)
    after=[255]*len(w)
    for i,x in enumerate(w):
        if x in last:
            h=last[x]
            prev[i]=after[h]=i-h
        last[x]=i
    return prev,after

def detect(ws):
    # A 24-byte signature holds previous distances, zero outside this prefix.
    seen=defaultdict(list)
    cs=cuts(ws)
    links=[gaps(w) for w in ws]
    out=[]
    for j,w in enumerate(ws):
        prev,after=links[j]
        c=cs[j]
        if len(w)-c<24: continue
        buf=bytearray(x if x<=k else 0 for k,x in enumerate(prev[c:c+24]))
        for s in range(c,len(w)-23):
            if s!=c:
                del buf[0]
                z=after[s-1]
                if z<24: buf[z-1]=0
                x=prev[s+23]
                buf.append(x if x<24 else 0)
            sig=bytes(buf)
            bucket=seen[sig]
            for i,t in bucket:
                if i==j: break
                a,b=links[i]
                n=24
                ties=24-sig.count(0)
                end=min(len(w)-s,len(ws[i])-t)
                while n<end:
                    x,y=a[t+n],prev[s+n]
                    if x!=y and min(x,y)<=n: break
                    ties+=x<=n
                    n+=1
                if ties<3: continue
                if t>cs[i] and s>c:
                    x,y=b[t-1],after[s-1]
                    if x==y or min(x,y)>n: continue
                if 4*sum(l==r for l,r in zip(ws[i][t:t+n],w[s:s+n]))<=n:
                    out.append((i,j,t,s,n))
            bucket.append((j,s))
    return sorted(out)

def slow(ws):
    import os
    cs=[max([len(os.path.commonprefix([v,w])) for v in ws[:i]]+[0]) for i,w in enumerate(ws)]
    hits=[]
    for j,v in enumerate(ws):
        for i,w in enumerate(ws[:j]):
            for d in range(1-len(w),len(v)):
                left=max(cs[i],cs[j]-d)
                end=min(len(w),len(v)-d)
                for s in range(left,end-23):
                    a,b={},{}
                    lit=0
                    t=s
                    while t<end:
                        x,y=w[t],v[t+d]
                        if (x in a and a[x]!=y) or (y in b and b[y]!=x): break
                        a[x]=y
                        b[y]=x
                        lit+=x==y
                        t+=1
                    if t-s-len(a)<3 or t-s<24 or 4*lit>t-s: continue
                    if s>left:
                        x,y=w[s-1],v[s+d-1]
                        if a.get(x,y)==y and b.get(y,x)==x: continue
                    hits.append((i,j,s,s+d,t-s))
    return sorted(hits)

class Fixed(Panel):
    def __init__(self,w,j,low):
        super().__init__(w,FREE[j],low)
        self.move=tuple(i for i in self.move if i not in FLANK[j])

def packet(pans,r,best=False):
    for trial in range(100000):
        if best:
            ws=[max((p.draw(r) for _ in range(64)),key=p.score) for p in pans]
        else:
            ws=[p.draw(r) for p in pans]
        if detect(ws)==EXPECTED:
            return ws,trial+1
    raise RuntimeError('catalogue cap')

def check(ws,tag,i,n):
    obs=[replay(w,j) for j,w in enumerate(ws)]
    out=dict(obs=obs,score=sum(obs))
    for arm in ('N','low'):
        pans=[Fixed(w,j,arm=='low') for j,w in enumerate(ws)]
        sums=[0]*9
        hist=Counter()
        r=rng('atlas-'+tag+'-'+arm,i)
        attempts=0
        for _ in range(n):
            sample,k=packet(pans,r)
            attempts+=k
            counts=[p.score(b) for b,p in zip(sample,pans)]
            assert counts==[replay(w,j) for j,w in enumerate(sample)]
            sums=[a+b for a,b in zip(sums,counts)]
            hist[sum(counts)]+=1
        out[arm]=dict(mean=sum(sums)/n,p=(1+sum(v for k,v in hist.items() if k>=sum(obs)))/(n+1),
                      proposals=attempts,sums=sums,moves=[len(p.move) for p in pans])
        if tag=='eye': out[arm]['hist']=dict(sorted(hist.items()))
        if arm=='N': out['breadth']=sum(v*n>x for v,x in zip(obs,sums))
    a,b=sorted(out[m]['p'] for m in ['N','low'])
    out['call']=a<=.025 and b<=.05 and out['breadth']>=5
    return out

def diagnostic(ws):
    assert detect(ws)==slow(ws)==EXPECTED
    perm=[]
    r=rng('atlas-perm')
    for w in ws:
        a=list(range(83))
        r.shuffle(a)
        j=a.index(66)
        a[j],a[66]=a[66],a[j]
        perm.append(bytes(a[x] for x in w))
    assert detect(perm)==slow(perm)
    summary=dict(renamed=detect(perm))
    for arm in ('N','low'):
        pans=[Panel(w,f,arm=='low') for w,f in zip(ws,FREE)]
        r=rng('atlas-ordinary-'+arm)
        matched=missing=extra=0
        census=Counter()
        checks=0
        for _ in range(999):
            bs=[p.draw(r) for p in pans]
            hits=detect(bs)
            if hits!=EXPECTED and checks<3:
                assert slow(bs)==hits
                checks+=1
            matched+=hits==EXPECTED
            missing+=bool(set(EXPECTED)-set(hits))
            extra+=bool(set(hits)-set(EXPECTED))
            census[len(set(EXPECTED)&set(hits))]+=1
        summary[arm]=dict(matched=matched,missing=missing,extra=extra,retained=dict(census),checks=checks)
    return summary

def run():
    t=time.perf_counter()
    ws=eyes()
    diag=diagnostic(ws)
    print(diag,time.perf_counter()-t,flush=True)
    records=[]
    for i in range(24):
        r=rng('atlas-plant',i)
        pans=[Fixed(w,j,True) for j,w in enumerate(ws)]
        row={}
        for tag in ['pos','neg']:
            b,k=packet(pans,r,tag=='pos')
            assert slow(b)==EXPECTED
            for w,p in zip(b,pans): p.check(w)
            row[tag]=check(b,tag,i,199)
            row[tag]['attempts']=k
        records.append(row)
        print(i,row['pos']['call'],row['neg']['call'],time.perf_counter()-t,flush=True)
    calls=[sum(x[k]['call'] for x in records) for k in ('pos','neg')]
    res=dict(diag=diag,calls=calls,trials=records)
    if calls[0]>=18 and calls[1]<=2:
        res['eye']=check(ws,'eye',0,999)
    res['seconds']=time.perf_counter()-t
    save('atlas',res)
    print(calls,res.get('eye'))
if __name__=='__main__': run()
