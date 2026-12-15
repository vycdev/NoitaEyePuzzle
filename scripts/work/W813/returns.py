"""Word-independent, conditional same-letter test at published returns."""
import itertools, json, time, sys
from collections import Counter
from inputs import (C,W,OUT,STOPS,CELLS,CTRL,ranks,packets,decks,source,
                    random,word,save)

def regions(n,d,y,z):
    # b1=0, b2=d. Subtract their compulsory membership first.
    cap=[0]*4
    a=b=0
    for i in range(n):
        x=int(0<(-i)%n<=y)
        u=int(0<(d-i)%n<=z)
        if i in (0,d):
            a+=x;b+=u
        else:cap[2*x+u]+=1
    return cap,a,b,1+(d!=0)

def by_counts(c,m,q,p):
    (neither,second,first,both),a,b,k=c
    x=q-a
    y=p-b
    h=m-k
    return max(0,x-first,y-second,x+y-h)<=min(x,y,both,x+y+neither-h)

def by_prefix(n,d,y,z,m,q,p):
    # Points (position,coefficient,constant) of a prefix sum, with
    # h=P(d). Intersect the interval for h from each consecutive gap.
    k=int(d>0)
    a=(-y)%n
    b=(d-z)%n
    pts=sorted([(0,0,0),(1,0,1),(n,0,m),(d,k,0),(d+1,k,1),
                (a,0,int(a>0)*m-q),(b,k,int(b>d)*m-p)])
    lo,hi=0,m
    for (i,u,x),(j,v,r) in zip(pts,pts[1:]):
        if u==v:
            if not 0<=r-x<=j-i:return False
        elif v>u:
            lo=max(lo,x-r);hi=min(hi,j-i+x-r)
        else:
            lo=max(lo,r-x-(j-i));hi=min(hi,r-x)
    return lo<=hi

def tiny():
    checked=0;ok=0
    for n in range(3,8):
        for d,y,z in itertools.product(range(n),repeat=3):
            c=regions(n,d,y,z)
            possible=set()
            for v in range(1<<n):
                group={i for i in range(n) if (v>>i)&1}
                if 0 not in group or d not in group:continue
                possible.add((len(group),CTRL.arc_count(group,-y,0,n),CTRL.arc_count(group,d-z,d,n)))
            for m in range(1,n+1):
                for q,p in itertools.product(range(m),repeat=2):
                    good=(m,q,p) in possible
                    assert by_counts(c,m,q,p)==good==by_prefix(n,d,y,z,m,q,p)
                    checked+=1;ok+=good
    return dict(decisions=checked,yes=ok)

def simulation():
    results=[]
    bs=decks()
    original=json.loads((OUT/'forks.json').read_text())['value']
    for lang in range(2):
        text=source(lang)
        alphabet=W.ALPHA[lang]
        for k in range(1,5):
            rng=random.Random('813/forks/%s/%s'%(lang,k))
            dist=Counter()
            counts=Counter()
            for i in range(2000):
                d,f,samp=CELLS[i%12]
                B,stop=bs[d],STOPS[d]
                w=word(rng,82,1+i//12%6)
                book=CTRL.random_book(rng,lang,'freq' if i//72%2==0 else 'unequal')
                start=rng.randrange(len(text)-63)
                x=text[start:start+64]
                y=x[:20]+''.join(rng.choice(alphabet.replace(a,'')) for a in x[20:20+k])+x[20+k:]
                pool={c:[e for e,a in enumerate(book) if a==c] for c in alphabet}
                pos={g:j for j,g in enumerate(B)}
                def spell(txt):
                    s=stop
                    prev=0 if f==1 else pos[5]
                    b=0
                    g=[];loc=[];r=[]
                    for t,ch in enumerate(txt):
                        s=s*W.G%W.P
                        a=(b+w[t%len(w)])%82
                        opts=pool[ch];m=len(opts)
                        q=((m-1)*s+W.P//2)//W.P if samp=='R' else (m*s)//W.P
                        b=sorted(opts,key=lambda e:(e-a)%82)[q]
                        j=(b-a)%82
                        prev=j+int(j>=prev)
                        g.append(B[prev]);loc.append(b);r.append(j)
                    return g,loc,r
                g,a,r=spell(x)
                h,b,s=spell(y)
                delta=0
                for t in range(64):
                    delta=(delta+s[t]-r[t])%82
                    assert delta==(b[t]-a[t])%82
                q=next((j for j in range(1,41) if g[20+j:24+j]==h[20+j:24+j]),41)
                dist[str(q)]+=1
                if q==41:continue
                t=20+q
                assert len({(b[j]-a[j])%82 for j in range(t,t+4)})==1
                if b[t]==a[t]:
                    counts['same']+=1
                    counts['quick_same']+=q<=4
                    if q>=k:assert g[t:]==h[t:]
                else:counts['different']+=1
            assert dist==original[lang*4+k-1]['counts']
            results.append([lang,k,counts])
    return results

RUNS=[(0,1,29,33),(0,1,37,50),(6,8,25,28),(6,8,29,32),
      (6,8,35,36),(6,8,38,41),(6,8,42,43)]

def diagnose(scope):
    start=time.process_time()
    rows=[]
    for name,ws,ds in packets():
        if (scope=='eye')!=(name=='eye'):continue
        for d,f,samp in CELLS:
            if samp=='F':continue
            u=ranks(ws,ds[d],f,0)
            s=STOPS[d];clock=[]
            for _ in range(max(map(len,u))):
                s=C.nxt(s);clock.append(s)
            results=[]
            for i,j,lo,hi in RUNS:
                assert ws[i][lo:hi]==ws[j][lo:hi]
                assert ws[i][lo-1]!=ws[j][lo-1]
                run=[];delta=None
                for c in range(lo,hi):
                    t=c-f
                    diff=(sum(u[j][:t+1])-sum(u[i][:t+1]))%82
                    if delta is not None:assert delta==diff
                    delta=diff
                    y,z=u[i][t],u[j][t]
                    sv=clock[t]
                    table=regions(82,delta,y,z)
                    masks=[0,0,0]
                    for m in range(1,57):
                        opts=(C.rnd(sv,m),m*sv//W.P)
                        for q,p in itertools.product(set(opts),repeat=2):
                            good=by_counts(table,m,q,p)
                            assert good==by_prefix(82,delta,y,z,m,q,p)
                            if not good:continue
                            masks[2]|=1<<(m-1)
                            for a in range(2):
                                if q==p==opts[a]:masks[a]|=1<<(m-1)
                    run.append([c,y,z]+[hex(v) for v in masks])
                results.append([delta,run])
            rows.append([[name,d,f],results])
    return dict(fields='per run [delta, events], event [c,y,z,R,F,either] bit m-1',cells=rows,
                cpu=time.process_time()-start)
if __name__=='__main__':
    scope=sys.argv[1]
    if scope=='controls':
        t=time.monotonic()
        ans=dict(tiny=tiny(),simulation=simulation(),elapsed=time.monotonic()-t)
        save('return_controls',ans)
        print(ans)
    else:
        ans=diagnose(scope)
        save('return_'+scope,ans)
        print(scope,ans['cpu'],len(ans['cells']))
