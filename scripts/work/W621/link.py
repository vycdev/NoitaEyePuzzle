"""From repo root: python3 -B scripts/work/W621/link.py"""
import hashlib, itertools as it, json, random, re, sys, time, unicodedata
from collections import Counter
from pathlib import Path
from functools import lru_cache
sys.path.append('scripts/work/W615')
import crib as base

OUT = Path('results/work/W621')
K = Path('data/reference_texts/kalevala_finnish_pg7000.txt')
NAMES = base.NAMES


def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W621|{arm}|{i}'.encode()).digest(),'big'))


def source():
    verses=[]
    for j,line in enumerate(K.read_text(encoding='utf-8-sig').splitlines(),1):
        if line.startswith('*** END OF THE PROJECT GUTENBERG'): break
        if (len(line)-len(line.lstrip(' ')) in (2,3,4) and line.strip().endswith(' runo')
            and line.split()[0].istitle() and len(line.split())==2):
            verses.append({})
        elif verses and line.strip():
            verses[-1][j]=re.findall(r'[^\W\d_]+',unicodedata.normalize('NFC',line).upper())
    assert len(verses)==50
    a,b=[verses[n-1][j]+verses[n-1][j+1] for n,j in [(8,2989),(45,20520)]]
    assert a=='JOISTA SALPA SAATAISIHIN LUJA LUKKO TUOTAISIHIN'.split()
    assert b=='LUKOT LUOJAN LONKAHUTA TAKASALVAT POIKKI TAITA'.split()
    return a,b


def tokens(words,width,lock):
    t=[]; free=[]
    last=None
    for i,w in enumerate(words):
        for j in range(0,len(w),width):
            z=w[j:j+width]
            flag=1-flag if z==last else 0
            t.append((z,flag))
            last=z
            free.append(i!=lock)
    return t,free


def transfers(a,b):
    t,f=a
    u,g=b
    pairs=[(i,j) for i,x in enumerate(t) for j,y in enumerate(u) if x==y]
    clean=[(i,j) for i,j in pairs if f[i] and g[j]]
    return dict(pairs=pairs,clean=clean,targets=sorted({j for i,j in pairs}),
                outside=sorted({j for i,j in clean}),types=len({u[j] for i,j in clean}))


def local(t,x,detail=False):
    ref=base.code(t)
    edges=repeat(tuple(t))
    best=-1; loc=[]; full=[]; counts=Counter()
    for p,row in enumerate(x):
        for j in range(len(row)-len(t)+1):
            w=row[j:j+len(t)]
            # A first repeated token must always agree.
            if not detail and any(w[i]!=w[k] for i,k in edges): continue
            k=base.prefix(ref,base.code(w))
            if detail:
                assert k==base.conflict(t,w)[0]
                counts[k]+=1
                if k>best: best=k; loc=[]
                if k==best: loc.append([NAMES[p],j])
            if k==len(t): full.append((p,j,w))
    return full,dict(histogram=counts,best=best,first=loc[:1],ties=len(loc),full=len(full))


@lru_cache(None)
def repeat(t):
    c=base.code(t)
    return [(i,k) for i,k in enumerate(c) if i!=k][:1]


def scan(t,u,x,detail=False):
    a,aa=local(t,x,detail)
    b,bb=local(u,x,detail)
    hits=[]
    for p,j,w in a:
        for q,k,z in b:
            if p==q: continue
            ok=base.code(t+u)==base.code(w+z)
            assert ok==(base.conflict(t+u,w+z)[0]==len(w+z))
            if ok: hits.append([NAMES[p],j,NAMES[q],k])
    return hits,aa,bb


def shuffled(x,i):
    r=rng('N',i); y=[]
    for row in x:
        v=row[:]
        while True:
            r.shuffle(v)
            if all(a!=b for a,b in zip([base.HEAD]+v,v)): break
        y.append(v)
    return y


def scrambled(words,i):
    r=rng('text',i)
    d={}
    for w in it.chain(*words):
        if w not in d:
            s=list(w); r.shuffle(s); d[w]=''.join(s)
    return [[d[w] for w in v] for v in words]


def plants(a,b,x,width):
    t,u=a[0],b[0]
    common=set(t)&set(u)
    checks=[]
    for i in range(1,25):
        r=rng(f'plant{width}',i)
        p,q=r.sample(range(9),2)
        y=[row[:] for row in x]
        def offset(row,s,k):
            end=len(row)-len(s)
            return [0,r.randrange(1,end),end][k%3]
        j=offset(y[p],t,i-1); k=offset(y[q],u,(i-1)//3)
        labels=list(dict.fromkeys(t+u))
        sites=[(p,j,t),(q,k,u)]
        def legal(h):
            return all((h[s[0]]!=(y[d][l-1] if l else base.HEAD)) and
                       (l+len(s)==len(y[d]) or h[s[-1]]!=y[d][l+len(s)]) for d,l,s in sites)
        while True:
            h=dict(zip(labels,r.sample(range(83),len(labels))))
            if legal(h): break
        for d,l,s in sites: y[d][l:l+len(s)]=[h[v] for v in s]
        pos=[NAMES[p],j,NAMES[q],k]
        assert set(it.chain.from_iterable(y))|{base.HEAD}==set(range(83))
        assert pos in scan(t,u,y)[0]
        v=r.choice(sorted(common))
        alt=r.choice(sorted(set(range(83))-set(h.values())-set(y[q][max(0,k-1):k+len(u)+1])-{base.HEAD}))
        y[q][k:k+len(u)]=[alt if z==v else h[z] for z in u]
        assert base.code(u)==base.code(y[q][k:k+len(u)])
        assert set(it.chain.from_iterable(y))|{base.HEAD}==set(range(83))
        assert pos not in scan(t,u,y)[0]
        for row in y: assert all(a!=b for a,b in zip([base.HEAD]+row,row))
        checks.append(pos)
    return checks


def menu(words):
    return [(tokens(words[0],width,4),tokens(words[1],width,0)) for width in (1,2)]


def total(m,x):
    return sum(len(scan(a[0],b[0],x)[0]) for a,b in m if len(transfers(a,b)['outside'])>=4)


def main():
    start=time.monotonic()
    words=source()
    x=base.eyes()
    m=menu(words)
    out=dict(book=hashlib.sha256(K.read_bytes()).hexdigest(),lengths=list(map(len,x)),arms=[])
    for width,(a,b) in enumerate(m,1):
        t,u=a[0],b[0]
        tests=plants(a,b,x,width)
        hits,aa,bb=scan(t,u,x,True)
        n=sum((len(r)-len(t)+1)*(len(s)-len(u)+1) for r in x for s in x if r is not s)
        ab=transfers(a,b); ba=transfers(b,a)
        print(width,len(t),len(u),n,aa,bb,len(hits),[(len(z['targets']),len(z['outside']),z['types']) for z in (ab,ba)])
        out['arms'].append(dict(tokens=[t,u],ab=ab,ba=ba,tests=tests,A=aa,B=bb,hits=hits,n=n))
    observed=total(m,x)
    out['observed']=observed
    for name in ['N','text']:
        counts=Counter()
        for i in range(1,1000):
            count=total(m,shuffled(x,i)) if name=='N' else total(menu(scrambled(words,i)),x)
            counts[count]+=1
        out[name]=dict(hist=counts,p=(1+sum(v for k,v in counts.items() if k>=observed))/1000)
        print(name,out[name])
    out['seconds']=time.monotonic()-start
    print(out['seconds'])
    (OUT/'link.json').write_text(json.dumps(out,indent=1)+'\n')


if __name__=='__main__': main()
