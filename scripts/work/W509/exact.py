"""Finite K control support and independent replay of observed contradictions."""
from linked import *
from collections import defaultdict
import re,unicodedata

def independent_pools():
    src=unicodedata.normalize('NFC',(ROOT/FI).read_text().upper())
    src=src.split('*** START OF THE PROJECT GUTENBERG EBOOK ')[1].split('*** END OF THE PROJECT GUTENBERG EBOOK ')[0]
    runos=re.split(r'(?m)^ +[A-ZÅÄÖ]+ RUNO *$',src)[1:]
    assert len(runos)==50
    result={k:[] for k in (A,B,T)}
    joined={k:[] for k in (A,B)}
    for runo in runos:
        words=re.findall('[A-ZÅÄÖ]+',runo)
        z=''.join(words)
        at=0
        cuts=[0]
        for word in words:
            at+=len(word)
            cuts.append(at)
        ends=set(cuts)
        for i in cuts:
            for k in result:
                j=i+len(k)
                if j not in ends or len(set(z[i:j]))!=len(set(k)): continue
                result[k].append(z[i:j])
                if k!=T and j+15 in ends and len(set(z[j:j+15]))==len(set(T)):
                    joined[k].append((z[i:j],z[j:j+15]))
    assert (result,joined)==pools()
    return result

def literal(z):
    return frozenset((i,j) for j in range(len(z)) for i in range(j) if z[i]==z[j])

def replay_rows():
    b=corpus.load()
    hist={12:Counter(),14:Counter()}
    detail=[]
    for row in json.loads((OUT/'rows.json').read_text()):
        a,x,y=row['a'],row['x'],row['y']
        n=len(a)
        v=b[row['panel']]['values']
        u=v[x+1:x+n+1]
        w=v[y+1:y+16]
        pos=list(range(x,x+n))+list(range(y,y+15))
        g=u+w
        cross=sum(c in u for c in w)
        if not row['reset']: hist[n][cross]+=1
        z=a+T
        pred=set()
        for i,j in combinations(range(len(z)),2):
            if z[i]!=z[j]: continue
            if row['reset'] and i<n<=j:
                parity=a[:i].count(z[i])+T[:j-n].count(z[j])
            else: parity=z[i:j].count(z[i])
            if parity%2==0: pred.add((i,j))
        obs=literal(g)
        assert sorted(pred-obs)==list(map(tuple,row['missing']))
        assert sorted(obs-pred)==list(map(tuple,row['extra']))
        i,j=min(pred^obs,key=lambda p:p[::-1])
        detail.append([cross,pos[i],pos[j],g[i],g[j],(i,j) in pred,w[3],w[14]])
    return hist,detail

def index(words):
    groups=defaultdict(list)
    for s in set(words):
        groups[literal(tags(s,'',False))].append(s)
    return groups

def query(u,v,L,R):
    left=L[literal(u)]
    right=R[literal(v)]
    links=[(u.index(g),j) for j,g in enumerate(v) if g in u]
    # Route 1. Index right strings by required letters alone, then verify every edge.
    ix=defaultdict(list)
    for t in right: ix[tuple(t[j] for i,j in links)].append(t)
    out=set()
    obs=literal(u+v)
    for a in left:
        for t in ix[tuple(a[i] for i,j in links)]:
            for r in (False,True):
                if literal(tags(a,t,r))==obs: out.add((a,t,r))
    # Route 2. Intersect position sets for the required task letters, then predict
    # every task sign that belongs to the title. Reject any additional transfer.
    valid=set()
    match=defaultdict(set)
    for a in left:
        for i,c in enumerate(a): match[i,c].add(a)
    for t in right:
        for a in set.intersection(*(match[i,t[j]] for i,j in links)):
            for r in (False,True):
                ok=True
                for j,c in enumerate(t):
                    occurrence=t[:j].count(c)+(0 if r else a.count(c))
                    expected={u[i] for i,b in enumerate(a) if b==c and a[:i].count(c)%2==occurrence%2}
                    if expected!=({v[j]} if v[j] in u else set()):
                        ok=False
                        break
                if ok: valid.add((a,t,r))
    assert valid==out
    return len(left),len(right),sorted(out)

def main():
    tic=time.monotonic()
    pools2=independent_pools()
    hist,detail=replay_rows()
    print(hist)
    b,c,h=load()
    result=dict(hist=hist,witnesses=detail)
    R=index(pools2[T])
    for a in (A,B):
        n=len(a)
        L=index(pools2[a])
        sample=Counter(pools2[a])
        tasks=Counter(pools2[T])
        for r in (False,True):
            g=list(partition(tags(a,T,r)))
            assert (a,T,r) in query(g[:n],g[n:],index([a]),index([T]))[2]
        tested=[]
        for p,v in enumerate(b):
            for x,y in settings(c[p],n):
                u,w=v[x:x+n],v[y:y+15]
                if sum(t in u for t in w)<4: continue
                left,right,hits=query(u,w,L,R)
                weight=sum(sample[l]*tasks[t] for l,t,r in hits)
                tested.append([p,x,y,left,right,len(hits),weight,hits])
        result[a]=dict(pairs=len(pools2[a])*len(pools2[T]),tested=tested)
        print(a,result[a]['pairs'],[z[:7] for z in tested])
    result['seconds']=time.monotonic()-tic
    print(result['seconds'])
    (OUT/'exact.json').write_text(json.dumps(result,ensure_ascii=False)+'\n')

if __name__=='__main__': main()
