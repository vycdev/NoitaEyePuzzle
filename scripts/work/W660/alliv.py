"""Remove every constraint on the textual origin of the counterpart."""
from source import *
from replay import read,csv_rows,flag,check
from scan import local,windows
from anchor import trials

def run():
    t0=time.perf_counter()
    _,_,d,nxt=roster()
    seq={i:flags(w) for i,(r,w) in d.items() if r==4}
    rows=read(True)[3]
    assert seq=={i:flag(w) for i,w in rows}
    assert [nxt[i] for i,w in rows[:-1]]==[i for i,w in rows[1:]]
    X=physical()[0];Y=csv_rows()
    win=windows(X)
    out={}
    for n in (1,2):
        h=Counter();exceptions=[];best=0
        for i,a in seq.items():
            if len(a)<12 or (n==2 and i not in nxt):continue
            t=a if n==1 else a+seq[nxt[i]]
            if n==2 and len(t)<20:continue
            h['sources']+=1
            r,m=local(t,win)
            best=max(best,r['best'])
            loose=trials(t,X)
            hh=Counter()
            for p,row in enumerate(Y):
                for s in range(len(row)-len(t)+1):
                    w=row[s:s+len(t)]
                    k=check(t,w)
                    hh[k]+=1
                    ok=len(set(zip(t,w)))==len(set(t))
                    assert ok==((p,s) in loose)
                    assert (k==len(t))==((p,s) in m)
                    if ok:
                        copies=[(q,l) for q,v in enumerate(Y) if q!=p for l in range(len(v)-len(a)+1) if v[l:l+len(a)]==w[:len(a)]]
                        assert len(copies)==sum(1 for q,v in enumerate(X) if q!=p for l in range(len(v)) if v.startswith(bytes(w[:len(a)]),l))
                        exceptions.append([i,p,s,k==len(t),copies])
                        h['copiesLoose']+=len(copies)
                        h['copiesC']+=len(copies)*(k==len(t))
            assert hh==r['hist']
            h['starts']+=sum(hh.values())
            h['loose']+=len(loose)
            h['C']+=len(m)
        out[n]=dict(counts=h,exceptions=exceptions,best=best)
        print(n,h,best,exceptions[:2])
    out['seconds']=time.perf_counter()-t0
    save('alliv',out)
if __name__=='__main__':run()
