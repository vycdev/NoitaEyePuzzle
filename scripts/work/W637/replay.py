"""Direct pair replay and short cross-only certificates."""
from pathlib import Path
import csv, re, json, itertools as it, time, unicodedata
from collections import Counter,defaultdict
OUT=Path('results/work/W637')
names='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()

def read():
    wires={n:[] for n in names}
    with open('data/derived/trigrams.csv') as f:
        for r in csv.DictReader(f):
            if int(r['index'])>=2:
                wires[r['message'][0].upper()+r['message'][-1]].append(int(r['value']))
    return wires

def source():
    k=Path('data/reference_texts/kalevala_finnish_pg7000.txt').read_text('utf-8-sig')
    sections=re.split(r'(?m)^ {2,4}[A-ZÄÖÅ][a-zäöå]+ runo *$',k.split('*** END OF THE PROJECT GUTENBERG')[0])[1:]
    assert len(sections)==50
    out=[]
    for phrase,expected in [('ENÄMPI ELÄVIN SILMIN',[6,10]),('SILMÄN ISKU IKKUNOILTA',[28])]:
        found=[]
        for n,s in enumerate(sections,1):
            lines=[[''.join(c for c in w if c.isalpha()) for w in line.split()]
                   for line in unicodedata.normalize('NFC',s).upper().splitlines() if line.strip()]
            for i,v in enumerate(lines):
                if phrase in ' '.join(v):found.append((n,v+lines[i+1]))
        assert [n for n,_ in found]==expected
        out.append(found[0][1])
    return out

def tokens(words,mode):
    chars=[(c,mode and j==0) for w in words for j,c in enumerate(w)]
    return [(v,h%2) for v,g in it.groupby(chars) for h in range(len(list(g)))]

def windows(rows,n):
    return [(p,i,row[i:i+n]) for p,row in rows.items() for i in range(len(row)+1-n)]

def prefix(s,x):
    for j in range(len(s)):
        for i in range(j):
            if (s[i]==s[j])!=(x[i]==x[j]):return j
    return len(s)

def replay(a,b,X,Y,m):
    k=Counter(prefix(a,x) for p,i,x in X)
    assert k==Counter({int(i):n for i,n in m['histogram'].items()})
    s=a+b;counts=Counter();hits=[]
    for p,i,x in X:
        for q,j,y in Y:
            if p==q:continue
            v=prefix(s,x+y)
            counts[v]+=1
            if v==len(s):hits.append((p,i,q,j))
    return dict(counts=counts,hits=hits)

def cert(words,X,Y,ts):
    wi=[[i for i,w in enumerate(s) for _ in w] for s in words]
    edges=[(i,j) for i,a in enumerate(ts[0][0]) for j,b in enumerate(ts[0][1])
           if a==b and ts[1][0][i]==ts[1][1][j]
           and not any(words[h][wi[h][v]].startswith('SILM') for h,v in enumerate([i,j]))]
    # Per right position and value index all compatible windows.
    index=defaultdict(int)
    for k,(q,_,y) in enumerate(Y):
        for j,c in enumerate(y):index[j,c]|=1<<k
    valid={p:sum(1<<k for k,(q,_,_) in enumerate(Y) if p!=q) for p in names}
    bits={(i,j):[index[j,x[i]]&valid[p] for p,_,x in X] for i,j in edges}
    def count(es):
        return sum(bin(v).count('1') for v in combine([bits[e] for e in es]))
    def combine(rows):
        if len(rows)==1:return rows[0]
        return [v&w for v,w in zip(rows[0],combine(rows[1:]))]
    assert all(ts[0][0][i]==ts[0][1][j] for i,j in edges)
    exams=[]
    for n in range(1,5):
        hist=Counter();best=None
        for es in it.combinations(edges,n):
            if len({ts[0][0][i][0][0] for i,j in es})<n:continue
            if any(len({wi[h][e[h]] for e in es})<n for h in range(2)):continue
            size=count(es)
            hist[size]+=1
            if not size:
                best=es
                break
        exams.append(dict(candidates=sum(hist.values()),minimum=min(hist,default=None)))
        if best:
            def direct(es):
                return sum(all(x[i]==y[j] for i,j in es) for p,_,x in X for q,_,y in Y if p!=q)
            track=[direct(best[:k]) for k in range(1,n+1)]
            assert track==[count(best[:k]) for k in range(1,n+1)] and track[-1]==0
            return dict(edges=len(edges),tried=exams,witness=best,track=track,
                        proper=[count(best[:k]+best[k+1:]) for k in range(n)] if n>1 else [])
    return dict(edges=len(edges),tried=exams,witness=None,all_count=count(edges))

def run():
    t=time.monotonic()
    d=json.loads((OUT/'screen.json').read_text())
    w=source();assert d['words']==w
    rows=read()
    X,Y=[windows(rows,len(''.join(v))) for v in w]
    ts=[[tokens(v,m) for v in w] for m in range(2)]
    result=[]
    for (a,b),m in zip(ts,d['modes']):
        ab=replay(a,b,X,Y,m['A']);ba=replay(b,a,Y,X,m['B'])
        for r in (ab,ba):
            assert sum(r['counts'].values())==m['placements'] and r['hits']==m['hits']==[]
        for z,key in [(w,'transfer'),([[u for u in v if not u.startswith('SILM')] for v in w],'deleted')]:
            l,r=[tokens(v,m['mode']) for v in z]
            pairs=[[i,j] for i,c in enumerate(l) for j,e in enumerate(r) if c==e]
            assert m[key]['pairs']==pairs
            assert prefix(l+r,l+r)==len(l+r)
        result.append([ab,ba])
    receipt=dict(modes=result,certificate=cert(w,X,Y,ts),seconds=time.monotonic()-t)
    (OUT/'replay.json').write_text(json.dumps(receipt,indent=1)+'\n')
    print(receipt)
if __name__=='__main__':run()
