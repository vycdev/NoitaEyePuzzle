"""Necessary two-letter inventory and local context checks, no chart completion."""
import json,time,subprocess
from trial import src,rng,OUT
from audit import wire
from itertools import combinations

def maxima(rows,n):
    ct=set()
    worst=0
    for s in rows:
        g=[0]; o=[0]; bad=[0]
        for j,c in enumerate(s):
            g.append(g[-1]+(c=='G'))
            o.append(o[-1]+(c=='Ö'))
            bad.append(bad[-1]+int(c=='G' and (not j or s[j-1]!='N')))
        for i in range(len(s)-n+1):
            ct.add((g[i+n]-g[i],o[i+n]-o[i]))
            worst=max(worst,bad[i+n]-bad[i]+int(i>0 and s[i]=='G' and s[i-1]=='N'))
    check={(s[i:i+n].count('G'),s[i:i+n].count('Ö')) for s in rows for i in range(len(s)-n+1)}
    assert ct==check
    # Shorter windows could start at any G near the right edge.
    other=max(s[i:i+n].count('G')-s[i:i+n].count('NG') for s in rows for i,c in enumerate(s) if c=='G')
    worst=max(worst,max(s[-k:].count('G')-s[-k:].count('NG') for s in rows for k in range(1,n)))
    assert other==worst
    return ct,worst

def front(ct):
    return [max(b for a,b in ct if a>=i) for i in range(max(a for a,b in ct)+1)]

def joint(Y,F):
    freq=[[y.count(r) for y in Y] for r in range(83)]
    g=[len(f)-1 for f in F]
    o=[f[0] for f in F]
    def groups(cap):
        eligible=[r for r,z in enumerate(freq) if all(a<=b for a,b in zip(z,cap))]
        found=[]
        for q in combinations(eligible,4):
            w=[sum(t) for t in zip(*(freq[r] for r in q))]
            if all(a<=b for a,b in zip(w,cap)):
                found.append((set(q),w))
        return found
    G=groups(g)
    O=groups(o)
    pairs=sum(q.isdisjoint(u) and all(b<=f[a] for a,b,f in zip(x,y,F))
              for q,x in G for u,y in O)
    return [len(G),len(O),pairs]

def controls(rows,F,limits):
    for i in range(1,25):
        g=rng('rare',i)
        labels=g.sample(range(83),83)
        alphabet='GÖN' + ''.join(sorted(set(''.join(rows))-set('GÖN')))
        legal=set(labels[8:12]+labels[80:])
        for j,n in enumerate(src.lens):
            s=g.choice(rows)
            m=g.randint(1,n)
            p=g.randrange(len(s)-m+1)
            y=[labels[4*alphabet.index(c)+g.randrange(4)] for c in s[p:p+m]]
            for _ in range(n-m): y.insert(g.randrange(len(y)+1),g.choice(labels[80:]))
            bad=sum(a not in legal and b in labels[:4] for a,b in zip(y,y[1:]))
            assert bad<=limits[j]
            g.shuffle(y)
            a=sum(y.count(r) for r in labels[:4])
            b=sum(y.count(r) for r in labels[4:8])
            assert a<len(F[j]) and b<=F[j][a]
            # Add enough Ö occurrences to break the necessary condition by one.
            broken=b+1+(F[j][a]-b)
            assert not any(x>=a and y>=broken for x,y in sets[j])
            assert broken>F[j][a]

if __name__=='__main__':
    tic=time.perf_counter()
    rows=dict(src.books())['FI']
    sets,limits=zip(*(maxima(rows,n) for n in src.lens))
    F=list(map(front,sets))
    controls(rows,F,limits)
    h={(0,0)}
    for ct in sets:
        h={(a+x,b+y) for a,b in h for x,y in ct}
    H=front(h)
    dynamic=[0]
    for f in F:
        dynamic=[max(f[k]+dynamic[i-k] for k in range(len(f)) if 0<=i-k<len(dynamic))
                 for i in range(len(dynamic)+len(f)-1)]
    assert H==dynamic
    Y=wire()[1]
    count=sorted(sum(y.count(r) for y in Y) for r in range(83))
    m4,m8=sum(count[:4]),sum(count[:8])
    # After edits, deficient G and Ö both cost one per missing letter.
    d=min(max(0,m4-a,m4-b,m8-a-b) for a,b in h)
    c=joint(Y,F)
    print(F,limits,flush=True)
    data=' '.join(map(str,[len(t) for t in F]+[b for t in F for b in t]+list(limits)+
                   [x for y in Y for x in [len(y)]+y]))
    res=list(map(int,subprocess.check_output(['generated/work_W607/rare'],input=data,text=True).split()))
    print(c,res,m4,m8,H,d,time.perf_counter()-tic)
    check=[sum(limits)]
    for y,f in zip(Y,F): check.extend([len(f)-1,len(y),*y])
    vals=subprocess.check_output(['generated/work_W607/rare_check'],input=' '.join(map(str,check)),text=True)
    assert list(map(int,vals.split()))==res[3:]
    assert c==res[:3]
    assert d==min(max(0,m4-i,m4-b,m8-i-b) for i,b in enumerate(H))
    (OUT/'rare.json').write_text(json.dumps(dict(fronts=F,exceptions=limits,pooled=H,
              masses=[m4,m8],deficit=d,groups=c,extra=res[3:])))
