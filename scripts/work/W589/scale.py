"""One versus eight pooled packets under the same known synthetic key."""
import sys,json,time
from collections import Counter,defaultdict
from statistics import mean
from test_flanks import inputs, rng, draw, matrices, perm, OUT, K
from replay import groupings
from verse import sample, book, encode, twin_of
from repeated import holm
from dose import calls

def calc(gram,h=K,key=None):
    L,R=gram
    u={}
    total=both=repeat=alias=0
    for d,(A,B) in enumerate([(L[0],R[1]),(R[0],L[1])]):
        for (a,b),c in A.items():
            i,j=h[a],h[b]
            n=c*B.get((i,j) if i<j else (j,i),0)
            if n:
                total+=n
                if key and key[a]==key[b]: alias+=n
                repeat+=n*(n-1)//2
                if d: both+=n*u.get((a,b),0)
                else: u[a,b]=n
    return (total,repeat+both,both,alias)

def verify(packets,f,res,h=K,key=None):
    # Rebuild from unmerged packets and free sites. Relabel whole even panels.
    inv=[0]*83
    for a,b in enumerate(h): inv[b]=a
    profiles=[[defaultdict(set),defaultdict(set)] for _ in range(2)]
    for y in packets:
        for k,(m,idx) in enumerate(zip(twin_of(y,inv),f)):
            for i,j in zip(idx,idx[1:]):
                if j==i+1:
                    profiles[k%2][0][m[i]].add(m[j])
                    profiles[k%2][1][m[j]].add(m[i])
    u,v=profiles
    joint=[]
    for A,B in [(u[0],v[1]),(v[0],u[1])]:
        z=Counter()
        for p,S in A.items():
            for s,T in B.items():
                mids=S&T
                for a in mids:
                    for b in mids:
                        if a<b: z[a,b]+=1
        joint.append(z)
    a,b=joint
    wt=a+b
    alias=sum(v for (i,j),v in wt.items() if key and key[i]==key[j])
    assert res==(sum(wt.values()),sum(n*(n-1)//2 for n in wt.values()),
                 sum(a[p]*b[p] for p in wt),alias)

def bundle(seq):
    return [sum(col,[]) for col in zip(*seq)]

def extend(x,idx,n):
    return [[len(m)*j+t for j in range(n) for t in sites] for m,sites in zip(x,idx)]

def evaluate(seq,f,e,h,key,arm,i,n):
    packets=seq[:n]
    z=bundle(packets)
    fi=extend(packets[0],f,n)
    ed=extend(packets[0],e,n)
    twins=[packets,[twin_of(y,h) for y in packets]]
    samples=[z,twin_of(z,h)]
    groups=[groupings(t,fi)[0] for t in samples]
    gram=[matrices(t,ed) for t in samples]
    obs=[calc(g,key=key) for g in gram]
    refs=[[[],[],[]] for _ in samples]
    for j in range(199):
        r=rng(arm+'-N',199*i+j)
        shuffled=[draw(p,f,r) for p in packets]
        s=bundle(shuffled)
        for t,u in enumerate([s,twin_of(s,h)]):
            a=calc(matrices(u,ed),key=key)
            refs[t][0].append(a)
            if not j: verify([twin_of(y,h) for y in shuffled] if t else shuffled,f,a,key=key)
            for k,tag in enumerate(['P','Q']):
                pi=perm(groups[t][k],rng(arm+'-'+str(n)+'-'+str(t)+tag,199*i+j))
                v=calc(gram[t],pi)
                if not j: verify(twins[t],f,v,pi)
                refs[t][1+k].append(v)
    out=[]
    for t,values in enumerate(obs):
        verify(twins[t],f,values,key=key)
        counts=[[1+sum(a[j]>=v for a in ref) for ref in refs[t]] for j,v in enumerate(values[:3])]
        out.append(dict(obs=values,counts=counts,NP=[calls(counts[0])[0],*holm(counts[1:],1)],
                        NQ=[calls(counts[0])[1],*holm(counts[1:],2)],
                        N=[mean(a[j] for a in refs[t][0]) for j in range(4)]))
    return out

def summary(rows):
    for mode in ['cycle','iid']:
        for n in [0,1]:
            for t in [0,1]:
                a=[d[mode][n][t] for d in rows]
                print(mode,n,t,[list(map(sum,zip(*(r[k] for r in a)))) for k in ['NP','NQ']],
                      [round(mean(r['obs'][j]-r['N'][j] for r in a),2) for j in [0,3]],flush=True)

def main(lang):
    start=time.monotonic()
    x,f,e,_=inputs()
    lengths=[len(m)-1 for m in x]
    poems,seats=book(lang)
    rows=[]
    for i in range(48):
        cases=[sample('scale-'+lang,8*i+j,poems,seats,lengths) for j in range(8)]
        _,pools,key,h=cases[0]
        d={}
        for mode in ['cycle','iid']:
            arm='scale-'+lang+'-'+mode
            seq=[encode(src,pools,key,rng(arm,8*i+j),mode=='cycle')
                 for j,(src,*_) in enumerate(cases)]
            d[mode]=[evaluate(seq,f,e,h,key,arm,i,n) for n in [1,8]]
        rows.append(d)
        if (i+1)%4==0: print(lang,i+1,time.monotonic()-start,flush=True)
    summary(rows)
    out=dict(seconds=time.monotonic()-start,rows=rows)
    (OUT/('scale_'+lang+'.json')).write_text(json.dumps(out,separators=(',',':'))+'\n')

if __name__=='__main__': main(sys.argv[1])
