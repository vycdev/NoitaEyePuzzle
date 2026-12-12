"""W509. Compare equality partitions only. Run from repository root with python3 -B."""
import csv, hashlib, json, random, sys, time
from pathlib import Path
from collections import Counter
from itertools import product, combinations

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'results/work/W509'
sys.path[:0] = [str(ROOT/'scripts'), str(ROOT/'scripts/work/W072')]
import corpus
from screen import HEADING, W012

A, B, T = 'POHJOLANAKKA', 'POHJOLANEMÄNTÄ', 'TUONELANJOUTSEN'
PAIRS = ((A,T),(B,T))
FI = 'data/reference_texts/kalevala_finnish_pg7000.txt'
LAY = 'results/rowlayout_1824_20261126/LAYOUT.json'
def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W509|{arm}|{i}'.encode()).digest(),'big'))

def load():
    msg = corpus.load()
    layout = json.loads((ROOT/LAY).read_text())['messages']
    bodies, cuts, heads = [], [], []
    with (ROOT/'data/derived/trigrams.csv').open() as f:
        rows = csv.reader(f)
        next(rows)
        for name in corpus.NAMES:
            m = msg[name]
            physical = m['rows']
            assert corpus.triangles(physical) == m['trigrams']
            assert list(map(len,physical)) == layout[name]['row_widths']
            values, starts = [], []
            for j, (u,d) in enumerate(zip(physical[::2],physical[1::2])):
                k = len(values)
                starts.append(k-1)
                for i in range((len(u)+len(d))//3):
                    a = 3*(i//2)
                    digits = [u[a],u[a+1],d[a]] if i%2==0 else [d[a+2],d[a+1],u[a+2]]
                    s = ''.join(map(str,digits))
                    v = int(s,5)
                    assert next(rows) == [name,str(len(values)),str(j),('up','down')[i%2],s,str(v)]
                    values.append(v)
                p = layout[name]['pairs'][j]
                assert p['full_interval']==[k,len(values)] and p['body_interval']==[max(0,k-1),len(values)-1]
            assert values == m['values'] and values[1]==66
            assert all(x!=y for x,y in zip(values[1:],values[2:]))
            bodies.append(values[1:])
            cuts.append(starts[1:])
            heads.append(values[0])
        assert next(rows,None) is None
    assert list(map(len,bodies))==[98,102,117,101,136,123,118,119,113]
    assert len(set().union(*bodies))==83
    return bodies,cuts,heads

def verse():
    body,_=W012.book_body(W012.read_input(FI,{}))
    lines=body.splitlines()
    h=[i for i,l in enumerate(lines) if HEADING['FI'].fullmatch(l.rstrip())]
    assert len(h)==50
    return [W012.WORDS.findall(' '.join(lines[i+1:j])) for i,j in zip(h,h[1:]+[len(lines)])]

def shape(s):
    return len(s),len(s)-len(set(s))

def pools():
    pool={s:[] for s in (A,B,T)}
    joined={s:[] for s in (A,B)}
    shapes={shape(s):s for s in pool}
    for words in verse():
        for i in range(len(words)):
            line=''
            for j in range(i,len(words)):
                line+=words[j]
                if len(line)>len(T): break
                key=shapes.get(shape(line))
                if key:
                    pool[key].append(line)
                    if key!=T:
                        task=''
                        for k in range(j+1,len(words)):
                            task+=words[k]
                            if len(task)>=len(T): break
                        if shape(task)==shape(T): joined[key].append((line,task))
    return pool,joined

def tags(a,t,reset):
    counts=Counter()
    z=[]
    for i,c in enumerate(a+t):
        if i==len(a) and reset: counts.clear()
        z.append((c,counts[c]%2))
        counts[c]+=1
    return z

def partition(x):
    labels={}
    return bytes(labels.setdefault(c,len(labels)) for c in x)

def matrix(x):
    # Sparse upper triangle. Its complement gives every required inequality.
    seen={}
    edges=set()
    for j,c in enumerate(x):
        for i in seen.get(c,[]): edges.add((i,j))
        seen.setdefault(c,[]).append(j)
    return edges

def spec(a,t,reset):
    z=tags(a,t,reset)
    n=len(a)
    links=[i-n for i in range(n,len(z)) if z[i] in z[:n]]
    # Independent parity via prefix counts, then literal pair enumeration
    w=a+t
    q=[(c,w[n if reset and i>=n else 0:i].count(c)%2) for i,c in enumerate(w)]
    edges={(i,j) for i,j in combinations(range(len(w)),2) if q[i]==q[j]}
    assert edges==matrix(z) and links==sorted({j-n for i,j in edges if i<n<=j})
    return partition(z),edges,links

def settings(c,n):
    for x in (1,min(i for i in c if i>23)):
        yield x,x+n
        yield x,min(i for i in c if i>=x+n)

def screen(bodies,cuts,pairs,detail=None):
    best=[0]*9
    eligible=[]
    for a,t in pairs:
        n=len(a)
        for reset in (False,True):
            key,edges,links=spec(a,t,reset)
            eligible.append(len(links))
            for p,(b,c) in enumerate(zip(bodies,cuts)):
                for x,y in settings(c,n):
                    w=b[x:x+n]+b[y:y+len(t)]
                    assert len(w)==len(key)
                    ok=partition(w)==key
                    obs=matrix(w)
                    assert ok==(obs==edges)
                    if ok and len(links)>=4: best[p]=max(best[p],len(links))
                    if detail is not None:
                        missing=sorted(edges-obs)
                        extra=sorted(obs-edges)
                        detail.append(dict(panel=corpus.NAMES[p],a=a,reset=reset,x=x,y=y,
                            links=links,title_ok=not any(j<n for i,j in missing+extra),
                            task_ok=not any(i>=n for i,j in missing+extra),
                            correct=sum(i<n<=j for i,j in edges&obs),
                            missing=missing,extra=extra,ok=ok))
    return (sum(v>0 for v in best),sum(best)),eligible

def plants(cuts):
    count=0
    for a,r,c in product((A,B),(False,True),cuts):
        n=len(a)
        key,edges,links=spec(a,T,r)
        assert len(links)>=4
        for x,y in settings(c,n):
            wire=list(range(100,200))
            wire[x:x+n]=key[:n]
            wire[y:y+len(T)]=key[n:]
            get=lambda: wire[x:x+n]+wire[y:y+len(T)]
            assert partition(get())==key and matrix(get())==edges
            # First task O has two title phases. Flip just this occurrence.
            i=T.index('O')
            wire[y+i]=wire[x+a.rindex('O')] if wire[y+i]==wire[x+a.index('O')] else wire[x+a.index('O')]
            assert partition(get())!=key and matrix(get())!=edges
            count+=1
    return count

def shuffled(bodies,r):
    out=[]
    for b in bodies:
        z=b[1:]
        while True:
            r.shuffle(z)
            v=b[:1]+z
            if all(x!=y for x,y in zip(v,v[1:])): break
        assert Counter(b)==Counter(v) and v[0]==66
        out.append(v)
    return out

def replacement(r,s,pool):
    if len(pool[s])>=100: return r.choice(pool[s])
    return ''.join(r.sample(s,len(s)))

def main():
    start=time.monotonic()
    pool,joined=pools()
    bodies,cuts,heads=load()
    result=dict(cuts=cuts,external=heads,plants=plants(cuts),
        pins={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in (FI,LAY,'data/derived/messages.json','data/derived/trigrams.csv','scripts/corpus.py')},
        K={s:[len(v),len(set(v))] for s,v in pool.items()},
        adjacent={s:[len(v),len(set(v))] for s,v in joined.items()})
    detail=[]
    score,bound=screen(bodies,cuts,PAIRS,detail)
    result.update(score=score,bound=bound)
    (OUT/'rows.json').write_text(json.dumps(detail,ensure_ascii=False)+'\n')
    for arm in ('N','K','adjacent'):
        scores=Counter()
        eligible=Counter()
        for case in range(999):
            r=rng(arm,case)
            b,pairs=bodies,PAIRS
            if arm=='N': b=shuffled(bodies,r)
            elif arm=='K':
                u,v,w=[replacement(r,s,pool) for s in (A,B,T)]
                pairs=((u,w),(v,w))
            else:
                pairs=[r.choice(joined[s]) if len(joined[s])>=100 else
                    tuple(replacement(r,k,{k:[]}) for k in (s,T)) for s in (A,B)]
            h,e=screen(b,cuts,pairs)
            scores[h]+=1
            eligible[sum(i>=4 for i in e)]+=1
        result[arm+'_null']=dict(scores={str(k):v for k,v in scores.items()},
            eligible=eligible,p=(1+sum(v for k,v in scores.items() if k>=score))/1000)
    result['seconds']=time.monotonic()-start
    print(result)
    (OUT/'main.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__': main()
