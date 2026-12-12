"""Reconcile controls and tabulate inclusive upper tails as counts per 1000."""
from collections import Counter
import json
from prepare557 import D,O

def rows(path):
    return [list(map(int,s.split())) for s in path.read_text().splitlines() if s]

def holm(counts):
    out=[0]*len(counts)
    peak=0
    for j,i in enumerate(sorted(range(len(counts)),key=counts.__getitem__)):
        peak=max(peak,counts[i]*(len(counts)-j))
        out[i]=min(peak,1000)
    return out

def main():
    tn,nn=rows(D/'Tcounts'),rows(D/'Ncounts')
    a,b=rows(D/'Tfound'),rows(D/'Nfound')
    assert len(tn)==len(nn)==48000
    assert sorted(x for x in a if x[1]==0)==sorted(x for x in b if x[1]==0)
    for values,obs,kind in [(tn,a,'T'),(nn,b,'N')]:
        check=Counter(tuple(x[:3]) for x in obs)
        for i,(h,blind) in enumerate(values):
            k,j=divmod(i,1000)
            assert h==check[k,j,0] and blind==check[k,0 if kind=='T' else j,1]
    hits={tuple(x) for x in a}
    sample=(O/'sample.tsv').read_text().splitlines()[1:]
    for s in sample:
        k,p,r,start,*_=map(int,s.split())
        assert (2*(k-1),0,0,p,r-1,start) in hits
    cases=[];allcounts=[]
    for k in range(48):
        n,t=[vals[k*1000:k*1000+1000] for vals in (nn,tn)]
        assert n[0]==t[0]
        h,v=n[0]
        counts=[sum(x[m]>=h0 for x in s) for m,h0 in enumerate([h,v]) for s in (n,t)]
        allcounts.extend(counts)
        cases.append([k//2+1,k%2,h,v,*counts,*holm(counts)])
    adjusted=holm(allcounts)
    with (O/'power.tsv').open('w') as f:
        print('packet truth H blind NH TH NB TB adjNH adjTH adjNB adjTB call pooled',file=f)
        for k,row in enumerate(cases):
            ok=row[2]>row[3]
            hit=int(ok and max(row[8:10])<=50)
            pooled=int(ok and max(adjusted[k*4:k*4+2])<=50)
            row.extend([hit,pooled])
            print(*row,file=f)
    for mask in [0,1]:
        subset=cases[mask::2]
        print('truth',mask, 'totals', list(map(sum,zip(*subset))))
    print('surrogate hits',sum(x[1]!=0 for x in a),sum(x[1]!=0 for x in b))
    assert sum(x[-2] for x in cases[::2])>=18 and sum(x[-2] for x in cases[1::2])<=2

if __name__=='__main__':main()
