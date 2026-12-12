"""W570 literal additive triangular routes. Run from repository root with -B."""
import hashlib, json, math, random, re, sys, time
from functools import lru_cache
from pathlib import Path
sys.path.insert(1, 'scripts/work/W558')
import trial as old

A = old.A
keys = ('GRAMMARNAZI','SMWORD','WORDSOLITAIRE','WORDPYRAMID')
routes = ('C','C~','D','D~')
out = Path('results/work/W570')
names = old.corpus.NAMES
pat = re.compile('[A-ZÅÄÖa-z ]+')
def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W570|{arm}|{i}'.encode()).digest(),'big'))

@lru_cache(None)
def route(n,kind):
    groups = {}
    i = r = 0
    while i<n:
        for c in range(min(r+1,n-i)):
            groups.setdefault(c if kind[0]=='C' else r-c,[]).append(i)
            i+=1
        r+=1
    return tuple(i for g,b in sorted(groups.items()) for i in
                 (b[::-1] if g%2 and '~' in kind else b))

@lru_cache(None)
def inverse(n,kind):
    h = (math.isqrt(8*n+1)-1)//2
    s = n-h*(h+1)//2
    diag = kind.startswith('D')
    result=[]
    for i in range(n):
        r=(math.isqrt(8*i+1)-1)//2
        c=i-r*(r+1)//2
        g=r-c if diag else c
        # Full rows contribute h,h-1,... to column heights.
        base=g*h-g*(g-1)//2+(max(0,g-(h+1-s)) if diag else min(g,s))
        size=h-g+int(h-g<s if diag else g<s)
        j=r-g
        result.append(base+(size-1-j if kind.endswith('~') and g%2 else j))
    return result

def enc(p,key,kind):
    y=[(u+A.index(key[t%len(key)]))%83 for t,u in enumerate(p)]
    return [y[j] for j in route(len(p),kind)]

def dec(x,key,kind):
    y=[0]*len(x)
    for t,u in zip(route(len(x),kind),x):
        y[t]=(u-A.index(key[t%len(key)]))%83
    return y

def independent(p,key,kind):
    x=[None]*len(p)
    for j,u,ch in zip(inverse(len(p),kind),p,key*len(p)):
        x[j]=(u+ord(ch)-65)%83
    return x

def verify():
    for n in range(1,137):
        for kind in routes:
            f=route(n,kind)
            assert sorted(f)==list(range(n))
            assert [f[j] for j in inverse(n,kind)]==list(range(n))
    count=0
    for i,key in enumerate(keys):
        for j,kind in enumerate(routes):
            rand=rng('Rank',4*i+j)
            p=list(range(83))
            while True:
                rand.shuffle(p)
                if old.legal(enc(p,key,kind)): break
            for y in [p]+[next(v[t:t+135] for t in range(len(v)-134)
                        if old.legal(enc(v[t:t+135],key,kind))) for v in old.verse()]:
                wire=enc(y,key,kind)
                assert old.legal(wire) and independent(y,key,kind)==wire and dec(wire,key,kind)==y
                for a,t in enumerate(route(len(y),kind)):
                    bad=old.damage(wire,a)
                    z=dec(bad,key,kind)
                    assert [b for b,u in enumerate(z) if u!=y[b]]==[t]
                    assert independent(z,key,kind)==bad!=wire
                    count+=1
    return count

def evaluate(packet,menu,raw=None,chart=None):
    rows=[]
    for key in menu:
        for kind in routes:
            texts=[]
            best=(0,0,0)
            for i,x in enumerate(packet):
                p=dec(x,key,kind)
                w=independent(p,key,kind)
                assert w==x
                if raw:
                    assert [raw[i][0],66]+[chart[j] for j in w]==raw[i]
                txt=old.render(p)
                texts.append(txt)
                for m in pat.finditer(txt):
                    best=max(best,(len(m[0]),-i,-m.start()))
            rows.append(dict(key=key,kind=kind,score=best[0],panel=-best[1],start=-best[2],texts=texts))
    return rows

def null(arm,i,xs):
    rand=rng(arm,i)
    if arm=='N1':
        return [old.shuffled(x,rand) for x in xs],keys
    titles=[]
    for word in keys:
        ch=list(word)
        rand.shuffle(ch)
        titles.append(''.join(ch))
    return xs,titles

def tie(row):
    return row['score'],-row['index'],-row['panel'],-row['start']

def main():
    start=time.monotonic()
    report={'damage':verify()}
    raw,chart,xs=old.packet()
    rows=evaluate(xs,keys,raw,chart)
    report['actual']=rows
    peak=max(r['score'] for r in rows)
    print(A,report['damage'],peak,[r['score'] for r in rows])
    for arm in ['N1','Title']:
        summary=[]
        for i in range(199):
            tests=evaluate(*null(arm,i,xs))
            j=max(range(16),key=lambda j:tests[j]['score'])
            win=dict(tests[j],index=j,case=i)
            if i==0 or tie(win)>tie(top): top=win.copy()
            del win['texts']
            summary.append(win)
        hits=sum(w['score']>=peak for w in summary)
        report[arm]=dict(top=top,summary=summary,hits=hits,p=(hits+1)/200)
        print(arm,hits,tie(top))
    report['seconds']=time.monotonic()-start
    print(report['seconds'])
    (out/'screen.json').write_text(json.dumps(report,ensure_ascii=False)+'\n')

if __name__=='__main__': main()
