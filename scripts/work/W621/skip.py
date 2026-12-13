"""Necessary conditions for arbitrarily many insertions, no inequalities."""
import link as c
from collections import Counter
import itertools as it, json, time


def patterns(words,width):
    result=[]
    for w in words:
        t=c.tokens(w,width,-1)[0]
        groups=[i for i,v in enumerate(w) for _ in range(0,len(v),width)]
        result.append((t,groups))
    return result


def demands(t):
    return [v for v,n in Counter(t[0][0]+t[1][0]).items() if n>=2]


def options(t,rows,v,word):
    pieces=[]
    for (s,g),x in zip(t,rows):
        pos=[i for i,w in enumerate(s) if w==v]
        freq=Counter(x)
        d={}
        for y,n in freq.items():
            if n<len(pos): continue
            hits=[j for j,z in enumerate(x) if z==y]
            for js in it.combinations(hits,len(pos)):
                a=tuple((g[i] if word else i,j-i) for i,j in zip(pos,js))
                if all(0<=h<=len(x)-len(s) for i,h in a) and agree(a,a):
                    d.setdefault(y,[]).append(a)
        pieces.append(d if pos else None)
    a,b=pieces
    if a is None:return [((),z) for l in b.values() for z in l]
    if b is None:return [(z,()) for l in a.values() for z in l]
    return [(u,z) for y in a.keys() & b.keys() for u in a[y] for z in b[y]]


def agree(a,b):
    return all((i<j and h<=k) or (i>j and h>=k) or (i==j and h==k)
               for i,h in a for j,k in b)


def test(d):
    if not d:return True
    v=min(d,key=lambda z:len(d[z]))
    for a,b in d[v]:
        nxt={}
        for u,opts in d.items():
            if u==v:continue
            nxt[u]=[(x,y) for x,y in opts if agree(a,x) and agree(b,y)]
            if not nxt[u]:break
        else:
            if test(nxt):return True
    return False


def earliest(t,rows,keys,word):
    # Independent recursive label-domain test. For a partial set of
    # equalities place fixed-length blocks at their earliest possible starts.
    freq=list(map(Counter,rows))
    labels=sorted(set(rows[0]+rows[1]))
    domain={v:[x for x in labels if all(f[x]>=s.count(v) for f,(s,g) in zip(freq,t))] for v in keys}
    groups=[]
    for (s,g),row in zip(t,rows):
        pieces=[list(a) for k,a in it.groupby(range(len(s)),key=lambda i:g[i] if word else i)]
        groups.append([(len(z),[(j,s[i]) for j,i in enumerate(z) if s[i] in domain]) for z in pieces])
    fixed={}
    def possible():
        for x,blocks in zip(rows,groups):
            start=0
            for n,slots in blocks:
                known=[(i,fixed[v]) for i,v in slots if v in fixed]
                if known:
                    i,y=known[0]
                    while True:
                        try: start=x.index(y,start+i)-i
                        except ValueError:return False
                        if start+n>len(x):return False
                        if all(x[start+j]==z for j,z in known):break
                        start+=1
                start+=n
                if start>len(x):return False
        return True
    def search(d):
        if not d:return possible()
        narrowed={}
        for v in sorted(d,key=lambda w:len(d[w])):
            opts=[]
            for y in d[v]:
                fixed[v]=y
                if possible():opts.append(y)
                del fixed[v]
            if not opts:return False
            narrowed[v]=opts
        v=min(narrowed,key=lambda k:len(narrowed[k]))
        for y in narrowed.pop(v):
            fixed[v]=y
            if search(narrowed):return True
            del fixed[v]
        return False
    return search(domain)


def cases():
    for i in range(1,151):
        r=c.rng('small',i)
        t=[(r.choices('ABCD',k=4),[0,0,1,1]) for _ in range(2)]
        rows=[r.choices(range(4),k=7) for _ in range(2)]
        for word in (True,False):
            keys=demands(t)
            windows=[[tuple(x[j] for j in js) for js in it.combinations(range(7),4)
                      if not word or (js[0]+1==js[1] and js[2]+1==js[3])] for x in rows]
            s=t[0][0]+t[1][0]
            ok=any(all(len({z for a,z in zip(s,u+w) if a==v})==1 for v in keys)
                   for u,w in it.product(*windows))
            assert ok==test({v:options(t,rows,v,word) for v in keys})==earliest(t,rows,keys,word)


def plants(t,width):
    for i in range(1,25):
        r=c.rng(f'skip{width}',i)
        labels=r.sample(range(83),83); h={};rows=[]
        for s,g in t:
            y=[]
            for j,v in enumerate(s):
                if j==0 or g[j]!=g[j-1]:y+=r.sample(labels,r.randrange(1,4))
                y.append(h.setdefault(v,labels[len(h)]))
            rows.append(y)
        for word in (True,False):
            assert test({v:options(t,rows,v,word) for v in demands(t)})
            assert earliest(t,rows,demands(t),word)


def run(t,rows,word):
    keys=demands(t)
    tables=[];hits=[]
    for p,q in it.permutations(range(9),2):
        x=[rows[p],rows[q]]
        d={v:options(t,x,v,word) for v in keys}
        ok=test(d)
        if ok:hits.append([p,q])
        tables.append((p,q,d))
    print('survivors',hits,flush=True)
    for p,q,d in tables:
        assert earliest(t,[rows[p],rows[q]],keys,word)==([p,q] in hits)
    if hits:return dict(hits=hits)
    for n in range(1,len(keys)+1):
        for sub in it.combinations(keys,n):
            if not any(test({v:d[v] for v in sub}) for p,q,d in tables):
                for p,q,d in tables:
                    assert not earliest(t,[rows[p],rows[q]],sub,word)
                return dict(hits=[],certificate=sub)


if __name__=='__main__':
    start=time.monotonic()
    cases()
    data={}
    rows=c.base.eyes()
    for width in (1,2):
        t=patterns(c.source(),width)
        plants(t,width)
        for word in (False,True):
            print(width,word,flush=True)
            data[f'{width}-{word}']=run(t,rows,word)
            print(data[f'{width}-{word}'],flush=True)
            if not data[f'{width}-{word}']['hits']: break
    data['seconds']=time.monotonic()-start
    print(data['seconds'])
    (c.OUT/'skip.json').write_text(json.dumps(data,indent=1)+'\n')
