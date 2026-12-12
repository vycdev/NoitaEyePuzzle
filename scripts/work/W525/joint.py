"""W501 original conditional D law. Exact integer bivariate product."""
import flanks as o
from flanks import *
import sample

def add(a,b):
    v=Counter()
    for i,x in a.items():
        for j,y in b.items():v[i+j]+=x*y
    return v

def freq(stream,n,mask):
    v,p=stream
    tab=Counter()
    for i in p:
        row=v[i:i+n]
        tab[row.count('*'),signature(row,mask)]+=1
    totals=Counter()
    for (t,k),y in tab.items():totals[t]+=y
    return tab,totals

def law(st,book,masks,roots):
    terms=[]
    lookup=[]
    W=D=Counter({0:1})
    for n,m in zip(s.L,masks):
        w,wt=freq(st['W'],n,m)
        d,dt=freq(st['D'],n,m)
        W,D=add(W,wt),add(D,dt)
        poly=Counter()
        bins={}
        for pair,x in w.items():
            y=d[pair]
            if y:
                j=cert.floor_bin(y,x)
                poly[pair[0],j]+=x
                bins[pair]=j
            else:
                bins[pair]=-10**8
        lookup.append(bins)
        terms.append(poly)
    assert D==book.dp[0] and set(W)<=set(D)
    assert sum(W.values())==sum(D.values())==book.starts**9
    # Flatten the bivariate polynomial in (T, bin) using a stride larger
    # than the entire range of the sums of bin indices.
    low=sum(min(j for t,j in p) for p in terms)
    stride=1+sum(max(j for t,j in p) for p in terms)-low
    packed=cert.merge([{t*stride+j:x for (t,j),x in p.items()} for p in terms])
    mass=Counter()
    corr={t:cert.floor_bin(z,D[t]) for t,z in W.items()}
    for k,x in packed.items():
        t,j=divmod(k-low,stride)
        mass[j+low+corr[t]]+=x
    total=book.starts**9
    assert sum(mass.values())<=total
    result=dict(upper=bound(mass,total,roots,0,10),lower=bound(mass,total,roots,1,10),
                singular=1-sum(mass.values())/total,stride=stride)
    return result,lookup,corr

def replay(st,book,mask,res,bins,corr,tag):
    r=rng('FI-joint'+tag,0)
    def bins_for(label,n,m,b):
        text,offsets=st[label]
        v=[]
        for i in offsets:
            row=text[i:i+n]
            t=row.count('S')
            v.append((t,b.get((t,sample.event(row,m)),10**8)))
        return v
    wt=[bins_for('W',n,m,b) for n,m,b in zip(s.L,mask,bins)]
    dt=[bins_for('D',n,m,b) for n,m,b in zip(s.L,mask,bins)]
    rule=res['lower']
    def call(x):
        if rule['threshold']==None:return x<10**8
        return x<rule['threshold'] or x==rule['threshold'] and r.random()<rule['fraction']
    yes=no=0
    N=100000
    for _ in range(N):
        t=w=0
        for row in wt:
            m,y=r.choice(row)
            assert y<10**8
            t+=m
            w+=y
        offsets=s.conditioned(r,book.bins,book.dp,t)
        d=sum(row[j][1] for row,j in zip(dt,offsets))
        assert t==sum(row[j][0] for row,j in zip(dt,offsets))
        yes+=call(w+corr[t])
        no+=call(d+corr[t])
    print(tag,yes,no,flush=True)
    assert abs(yes/N-rule['value'])<.007 and no/N<=3/32+.007
    return [yes,no]

if __name__=='__main__':
    o.GRID=cert.GRID=64
    start=time.perf_counter()
    book=s.Book('FI')
    roots=cert.table()
    raw=sample.corpus()
    ans={}
    for tag in ['counts','AC','AV']:
        m=s.MASK if tag!='counts' else [[] for _ in s.L]
        result,bins,corr=law(streams(book,tag=='AV'),book,m,roots)
        print(tag,result,flush=True)
        st=raw if tag=='AV' else {k:(v.replace('V','C'),p) for k,(v,p) in raw.items()}
        result['check']=replay(st,book,m,result,bins,corr,tag)
        ans[tag]=result
    ans['seconds']=time.perf_counter()-start
    (OUT/'joint.json').write_text(json.dumps(ans)+'\n')
