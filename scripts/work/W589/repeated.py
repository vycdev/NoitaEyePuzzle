"""Fresh natural controls for repeat evidence on the same pair."""
from collections import Counter
import sys,time,json
from statistics import mean
from test_flanks import inputs,rng,draw,matrices,perm,joins,OUT,K
from replay import groupings
from verse import book,sample,encode,twin_of

def scores(L,R,h=K):
    u={}
    both=repeat=0
    for d,(A,B) in enumerate([(L[0],R[1]),(R[0],L[1])]):
        for (a,b),c in A.items():
            i,j=h[a],h[b]
            n=c*B.get((i,j) if i<j else (j,i),0)
            if n:
                repeat+=n*(n-1)//2
                if d: both+=n*u.get((a,b),0)
                else: u[a,b]=n
    return repeat+both,both

def check(y,e,result,h=K):
    inv=[0]*83
    for a,b in enumerate(h): inv[b]=a
    left,right=[Counter((a,b) for _,a,b,_ in motifs)
                for motifs in joins(twin_of(y,inv),e)]
    z=left+right
    assert result==(sum(w*(w-1)//2 for w in z.values()),sum(left[k]*right[k] for k in z))

def holm(counts,k):
    # Interleave the two tails by statistic. Denominator 200.
    xs=[counts[j][m] for j in [0,1] for m in (0,k)]
    passed=[False]*4
    for j,i in enumerate(sorted(range(4),key=xs.__getitem__)):
        if (4-j)*xs[i]>10: break
        passed[i]=True
    return [all(passed[:2]),all(passed[2:])]

def experiment(y,f,e,h,arm,i):
    packets=[y,twin_of(y,h)]
    groups=[groupings(z,f)[0] for z in packets]
    gram=[matrices(z,e) for z in packets]
    obs=[scores(*g) for g in gram]
    refs=[[[],[],[]] for _ in packets]
    for j in range(199):
        z=draw(y,f,rng(arm+'-N',199*i+j))
        for t,u in enumerate([z,twin_of(z,h)]):
            a=scores(*matrices(u,e))
            refs[t][0].append(a)
            if j==0: check(u,e,a)
            for k,tag in enumerate(['P','Q']):
                pi=perm(groups[t][k],rng(arm+'-'+str(t)+tag,199*i+j))
                v=scores(*gram[t],pi)
                if j==0: check(packets[t],e,v,pi)
                refs[t][1+k].append(v)
    out=[]
    for t,values in enumerate(obs):
        check(packets[t],e,values)
        counts=[[1+sum(a[j]>=v for a in ref) for ref in refs[t]] for j,v in enumerate(values)]
        out.append(dict(obs=values,counts=counts,NP=holm(counts,1),NQ=holm(counts,2),
                        means=[[mean(a[j] for a in ref) for ref in refs[t]] for j in [0,1]]))
    return out

def summary(rows):
    for mode in ['cycle','iid']:
        for t in (0,1):
            a=[d[mode][t] for d in rows]
            for j in [0,1]:
                print(mode,t,j,[sum(u[k][j] for u in a) for k in ['NP','NQ']],
                      [sum(u['counts'][j][k]<=10 for u in a) for k in range(3)],
                      mean(u['obs'][j] for u in a),list(map(mean,zip(*(u['means'][j] for u in a)))),flush=True)

def main(lang):
    start=time.monotonic()
    x,f,e,_=inputs()
    lengths=[len(m)-1 for m in x]
    poems,seats=book(lang)
    rows=[]
    for i in range(128):
        sources,pools,key,h=sample('fresh-'+lang,i,poems,seats,lengths)
        d={}
        for mode in ['cycle','iid']:
            arm='fresh-'+lang+'-'+mode
            y=encode(sources,pools,key,rng(arm,i),mode=='cycle')
            d[mode]=experiment(y,f,e,h,arm,i)
        rows.append(d)
        if (i+1)%16==0: print(lang,i+1,time.monotonic()-start,flush=True)
    summary(rows)
    out=dict(seconds=time.monotonic()-start,rows=rows)
    (OUT/('repeated_'+lang+'.json')).write_text(json.dumps(out,separators=(',',':'))+'\n')

if __name__=='__main__':
    for lang in sys.argv[1:]: main(lang)
