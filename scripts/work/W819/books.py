"""Look solely for long within-panel repeat signatures in the two practice texts."""
from period import *
from collections import Counter
import re

def patterns(v,w):
    if diag(v)[:2]!=diag(w)[:2]:return ()
    lag=abs(diag(v)[2]-diag(w)[2])
    if not lag:return ()
    out=[]
    for col in (1,3):
        start=max(v[col],w[col])
        n=44-abs(v[col]-w[col])
        if n<37:continue
        omit={r[col]+r[4]-1 for r in (v,w) if r[4]}
        mask=sum(1<<j for j in range(n) if start+j not in omit)
        if bin(mask).count('1')>=37:out.append((lag,n,mask))
    return tuple(out)

def direct(text,d):
    # At most two mismatches in the shared interval, including its first 37.
    eq=bytes(a==b for a,b in zip(text,text[d:]))
    total=sum(eq[:36])
    candidates=[]
    for k in range(36,len(eq)):
        total+=eq[k]
        if total>=35:candidates.append(k-36)
        total-=eq[k-36]
    return candidates

def indicators(text):
    return [int.from_bytes(text.translate(bytes(i==v for i in range(256))),'little')
            for v in set(text)]

def scan(text,d,bits):
    starts=direct(text,d)
    # Pack one indicator bit per byte, intersect translated occurrences,
    # then count the starts with at most two misses by bit-set operations.
    same=0
    for v in bits:same|=v&(v>>(8*d))
    valid=int.from_bytes(b'\1'*(len(text)-d-36),'little')
    a=b=c=valid
    for i in range(37):
        yes=same>>(8*i)
        a,b,c=a&yes,a|(b&yes),b|(c&yes)
    starts2=[m.start() for m in re.finditer(b'\1',c.to_bytes(len(text),'little'))]
    assert starts==starts2
    hits=Counter()
    for i in starts:
        last=min(44,len(text)-i-d)
        mask=sum((text[i+j]==text[i+j+d])<<j for j in range(last))
        raw=(same>>(8*i)).to_bytes(len(text)-i,'little')[:last]
        assert mask==sum(x<<j for j,x in enumerate(raw))
        hits[last,mask]+=1
    return hits

def fits(db,key):
    lag,n,mask=key
    return sum(count for (size,occupied),count in db[lag].items()
               if n<=size and occupied&mask==mask)

def check_books():
    count=0
    for lang,law in C.CELLS:
        for i in range(16):
            r,tx,key,size=from_key(lang,law,i,'W819-period')
            k=1+i%8
            p,q=r.sample([u for u,n in enumerate(L) if n>=110],2)
            period=[r.randrange(size) for _ in range(k)]
            target=[period[j%k] for j in range(44+2*k)]
            tx[p][49:93]=target[:44]
            edit=27
            target[edit]=(target[edit]+r.randrange(1,size))%size
            tx[q][50:50+len(target)]=target
            opts=[[p,50,q,51+h,edit-h+1] if p<q else [q,51+h,p,50,edit-h+1] for h in (0,k,2*k)]
            for a,b in combinations(opts,2):
                for lag,n,mask in patterns(a,b):
                    observed=[]
                    for u in (p,q):
                        text=bytes(tx[u])
                        total=fits({lag:scan(text,lag,indicators(text))},(lag,n,mask))
                        brute=sum(all(text[t+j]==text[t+j+lag] for j in range(n) if (mask>>j)&1)
                                  for t in range(len(text)-lag-n+1))
                        assert total==brute
                        observed.append(total)
                    assert any(observed)
                    count+=1
    return count

def triples(body,first,opts,keyset):
    adj=[set() for _ in opts]
    for i,j in combinations(range(len(opts)),2):
        a,b=opts[i],opts[j]
        if diag(a)==diag(b) or any(t not in keyset for t in patterns(a,b)):continue
        if consistent(body,first,[a,b]):adj[i].add(j)
    for i,links in enumerate(adj):
        for j in sorted(links):
            for k in sorted(links&adj[j]):
                chosen=[opts[i],opts[j],opts[k]]
                if consistent(body,first,chosen):
                    assert valid(prepare(cut(body),first),chosen)
                    return chosen
    return None

if __name__=='__main__':
    t=time.perf_counter()
    meta={'controls':check_books()}
    groups1=json.loads((OUT/'compiled.json').read_text())['settings']
    sources=json.loads((OUT/'candidates.json').read_text())['data']
    scopes=[case for record,case in zip(groups1,sources) if record[2]['triple_example']]
    keys={u for mode,delay,opts in scopes for a,b in combinations(opts,2) for u in patterns(a,b)}
    lags=sorted({d for d,n,m in keys})
    meta.update(total=len(keys),lags=lags)
    lookup={}
    print(meta,flush=True)
    for lang in ('EN','FI'):
        text=bytes(W.TEXT[lang][0])
        bits=indicators(text)
        db={d:scan(text,d,bits) for d in lags}
        lookup[lang]={k for k in keys if fits(db,k)}
        meta[lang]=dict(hits=len(lookup[lang]),windows={d:sum(db[d].values()) for d in lags})
        print(lang,meta[lang],time.perf_counter()-t,flush=True)
    lookup['pooled']=lookup['EN']|lookup['FI']
    results=[]
    for mode,delay,opts in scopes:
        if time.perf_counter()-t>480:raise TimeoutError()
        wire=b''.join(map(bytes,I.E))
        body=b''.join(bodies(decode(wire,mode,delay)))
        result={lang:triples(body,mode[1],opts,table) for lang,table in lookup.items()}
        results.append([mode,delay,result])
    meta.update(results=results,seconds=time.perf_counter()-t)
    save('books.json',meta)
    print(results,meta['seconds'])
