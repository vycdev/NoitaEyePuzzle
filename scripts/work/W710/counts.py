"""Necessary capacity test for unrevealed order. Only counts are used."""
from collections import Counter,deque
from functools import lru_cache
import random
from common import OUT,book,panels,BOOKS,decks,indep,digest,write,time

def capacities(deck,w,p):
    # Dynamic reachable numbers of consumed cards, retaining most visits.
    out=[]
    for b in range(83):
        for d in range(1,83):
            live={0:0}
            prev=p
            for x in w:
                for h,r in list(live.items()):
                    pos=(b+h*d)%83
                    skip=deck[pos]==prev
                    if deck[(pos+d*skip)%83]==x:
                        k=h+1+skip
                        live[k]=max(live.get(k,0),r+1)
                prev=x
            out.append(max(live.values()))
    return bytes(out)

def physical(deck,w,p):
    prior=[p]+list(w)
    def visit(t):
        result=0
        for i in range(t,len(w)):
            v,n=indep.emit(queue,prior[i])
            if v==w[i]:
                result=max(result,1+visit(i+1))
            queue.rotate(n)
        return result
    out=[]
    for b in range(83):
        for step in range(1,83):
            queue=deque(deck[(b+j*step)%83] for j in range(83))
            out.append(visit(0))
    return bytes(out)

def histograms(text,size):
    acc=bytearray(size)
    for c in text[:63]: acc[c]+=1
    counts=Counter()
    for i,c in enumerate(text[63:]):
        acc[c]+=1
        counts[bytes(acc)]+=1
        acc[text[i]]-=1
    assert sum(counts.values())==len(text)-63
    return counts

def domains(a,b):
    # Integer sets of starting slots by minimum capacity pair.
    m,n=max(a),max(b)
    rows=[[0]*(n+1) for _ in range(m+1)]
    for j,(r,s) in enumerate(zip(a,b)):
        rows[r][s]|=1<<(j//82)
    for r in range(m,-1,-1):
        for s in range(n,-1,-1):
            if r<m: rows[r][s]|=rows[r+1][s]
            if s<n: rows[r][s]|=rows[r][s+1]
    return rows

@lru_cache(None)
def has_matching(options):
    # Exact augmenting paths through the current matching.
    occupied={}
    def path(i,visited):
        mask=options[i]
        while mask:
            z=mask&-mask
            mask^=z
            if z in visited: continue
            visited.add(z)
            if z not in occupied or path(occupied[z],visited):
                occupied[z]=i
                return True
        return False
    return all(path(i,set()) for i in range(len(options)))

def fits(h,slot):
    if max(h)>=len(slot): return False
    return has_matching(tuple(sorted(slot[n] for n in h if n)))

def local(counts,slot):
    eligible=total=0
    kept={}
    for h,m in counts.items():
        if max(h)>=len(slot): continue
        eligible+=m
        if fits(h,slot):
            total+=m
            kept[h]=m
    return kept,dict(under_max=eligible,kept=total,distinct=len(kept))

def checks():
    rng=random.Random(710)
    count=0
    for lang in BOOKS:
        text,_=book(lang)
        size=len(BOOKS[lang][1])+1
        for d in decks().values():
            starts=rng.sample(range(83),size)
            steps=rng.choices(range(1,83),k=size)
            bank=[[d[(b+j*s)%83] for j in range(83)] for b,s in zip(starts,steps)]
            h=[]
            caps=[]
            for _ in range(2):
                start=rng.randrange(len(text)-63)
                raw=text[start:start+64]
                h.append(next(iter(histograms(raw,size))))
                word=rng.sample(list(raw),64)
                p=bank[word[0]][0]
                wire=bytes(indep.encode(bank,word,p))
                caps.append(capacities(d,wire,p))
                assert all(caps[-1][82*starts[c]+steps[c]-1]>=k for c,k in enumerate(h[-1]))
            rows=domains(*caps)
            assert has_matching(tuple(sorted(rows[x][y] for x,y in zip(*h) if x or y)))
            count+=1
    return count

def primary():
    tic=time.monotonic()
    t=checks()
    print('plants',t,flush=True)
    data={lang:histograms(book(lang)[0],len(BOOKS[lang][1])+1) for lang in BOOKS}
    ws,_=panels()
    report={}
    for name,d in decks().items():
        for f,both in ws.items():
            p=-1 if f==1 else 5
            l,r=[capacities(d,w,p) for w in both]
            assert [l,r]==[physical(d,w,p) for w in both]
            m=domains(l,r)
            tag=f'{name}-c{f}'
            print(tag,'maximum',max(l),max(r),[max(j for j,v in enumerate(row) if v) for row in m],flush=True)
            record=report[tag]=dict(capacity_sha=digest(l+r),caps=[Counter(l),Counter(r)],
                    slots=[[bin(v).count('1') for v in x] for x in m],local={})
            for lang,hist in data.items():
                a,c=local(hist,[x[0] for x in m])
                b,e=local(hist,m[0])
                record['local'][lang]=dict(left=c,right=e)
                print(lang,c,e,flush=True)
    write('counts.json',dict(plants=t,histograms={lang:len(h) for lang,h in data.items()},
           eye=report,seconds=time.monotonic()-tic))

if __name__=='__main__':
    primary()
