"""Run from repository root with python3 -B scripts/work/W569/log.py."""
import hashlib
import json
import random
import re
import sys
import time
from collections import Counter
from itertools import groupby
from pathlib import Path

sys.path.append("scripts/work/W556")
from guide import load, pattern, NAMES, L

OUT = Path("results/work/W569")
SOURCE = Path("notes/gather/GATHER_2259.md")
QUOTE, = [l.split('"')[1] for l in SOURCE.read_text().splitlines() if l.startswith('| F2259-18 |')]
FULL, RIGHT = QUOTE.split('If you could')
RIGHT = 'If you could' + RIGHT
SHORT = FULL.split('?')[0] + '?'
assert FULL.endswith("right? ") and RIGHT.endswith('language at all?')
assert SHORT.endswith('our language?')


def rng(arm, i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W569|{arm}|{i}'.encode()).digest(), 'big'))


def words(s):
    return [w.replace("'", "") for w in re.findall("[A-Z]+(?:'[A-Z]+)*", s.upper())]


def tags(ws):
    return [(x, k, j % 2) for (x,k),run in groupby((c,i%2) for i,w in enumerate(ws) for c in w)
            for j,_ in enumerate(run)]


def replay(s):
    # Parse punctuation literally. A word starts after blanks, commas or question marks.
    out = []
    idx, inside, run = -1, False, 0
    for ch in s:
        if ch in ' ?,':
            inside = False
        elif ch == "'":
            assert inside
        else:
            assert ch.isalpha()
            idx += int(not inside)
            inside = True
            key = ch.upper(), idx & 1
            run = run+1 if out and key == out[-1][:2] else 1
            out.append((*key, int(run % 2 == 0)))
    return out


def cases(i=None):
    a,b,c = map(words, [SHORT,FULL,RIGHT])
    if i is not None:
        r = rng('words',i)
        for part in a,b,c:
            k = part.index("LANGUAGE")
            part.pop(k)
            r.shuffle(part)
            part.insert(k, "LANGUAGE")
    return dict(short=(a,c),full=(b,c))


def places(m,n):
    for p,l in enumerate(L):
        for j in range(1,l-m-n+1):
            yield ('one',p,j)
    for p in range(8):
        if L[p]>m and L[p+1]>n:
            yield ('join',p,L[p]-m)


def coords(site,m,n):
    mode,p,j = site
    return ([(p,j+i) for i in range(m)] +
            [(p,j+m+i) if mode=='one' else (p+1,i+1) for i in range(n)])


def read(d,site,m,n):
    mode,p,j=site
    if mode=='one':
        return d[p][j:j+m+n]
    return d[p][j:] + d[p+1][1:n+1]


def matrix(t,v):
    assert len(t)==len(v)
    bad = [(i,j) for j in range(len(t)) for i in range(j) if (t[i]==t[j])!=(v[i]==v[j])]
    return bad[:1],sum(t[i]==t[j] for i,j in bad),sum(v[i]==v[j] for i,j in bad)


def first(t,v):
    a,b = pattern(t),pattern(v)
    for j,(x,y) in enumerate(zip(a,b)):
        if x!=y:
            return [(min(x,y),j)]
    return []


def scan(d,parts,detail=None):
    hits = 0
    for name,(a,b) in parts.items():
        m,n = len(''.join(a)),len(''.join(b))
        t=tags(a+b)
        pat=pattern(t)
        if detail is not None:
            u=replay((SHORT+' ' if name=='short' else FULL)+RIGHT)
            assert u==t
            ws = a+b
            rep = {w:[i for i,x in enumerate(ws) if x==w] for w in ws if ws.count(w)>1}
            x,y=[len(''.join(ws[:i])) for i in rep['LANGUAGE']]
            rows=[]
            info=detail[name]=dict(lengths=[m,n],repeats=rep,language=[x,y],types=len(set(t)),
                pairs=sum(z*(z-1)//2 for z in Counter(t).values()),
                flags=[j for j,z in enumerate(t) if z[-1]],rows=rows)
            assert set(places(m,n))==set(
                [('one',p,end-m-n) for p,l in enumerate(map(len,d)) for end in range(m+n+1,l+1)]
                + [('join',p,len(v)-m) for p,(v,w) in enumerate(zip(d,d[1:])) if len(v[1:])>=m and len(w[1:])>=n])
        for site in places(m,n):
            v=read(d,site,m,n)
            hit=pat==pattern(v)
            hits+=hit
            if detail is not None:
                vc=[d[p][i] for p,i in coords(site,m,n)]
                conflict,miss,extra=matrix(u,vc)
                assert vc==v and conflict==first(t,v) and hit==(not conflict)
                rows.append(dict(site=site,first=conflict,missing=miss,extra=extra,
                    language_equal=[i for i in range(8) if v[x+i]==v[y+i]],
                    language_only=pattern(t[x:x+8]+t[y:y+8])==pattern(v[x:x+8]+v[y:y+8])))
    return hits


def legal(d,head):
    return (list(map(len,d))==L and all(v[0]==head and all(x!=y for x,y in zip(v,v[1:])) for v in d)
            and set(sum(d,[]))==set(range(83)))


def plants(head):
    out=[]
    assert replay("Aaaa A'A") == tags(["AAAA","AA"]) and [z[-1] for z in tags(['AAAA'])]==[0,1,0,1]
    for i in range(24):
        name=['short','short','full'][i%3]
        a,b=cases()[name]
        t=replay((SHORT+' ' if name=='short' else FULL)+RIGHT)
        m,n=map(lambda z:len(''.join(z)),(a,b))
        mode='one' if i%3==0 else 'join'
        sites=[s for s in places(m,n) if s[0]==mode]
        site=sites[(i//3)%(len(sites)-1)] if i<21 else sites[-1]
        r=rng('plant',i)
        xy=coords(site,m,n)
        while True:
            labels=r.sample([x for x in range(83) if x!=head],len(set(t))+1)
            d=[[head]+[None]*(l-1) for l in L]
            for (p,j),k in zip(xy,[sorted(set(t)).index(x) for x in t]):
                d[p][j]=labels[k]
            for v in d:
                for j in range(1,len(v)):
                    if v[j] is None:
                        while v[j] is None or v[j]==v[j-1] or v[j] in v[j+1:j+2]:
                            v[j]=r.randrange(83)
            if legal(d,head):
                break
        detail={}
        assert scan(d,cases(),detail)==1 and matrix(t,read(d,site,m,n))==([],0,0)
        # One forced equality split or merge at the second noun.
        x,y=detail[name]['language']
        pos=y+(5 if i%2 else 0)
        p,j=xy[pos]
        d[p][j]=labels[-1] if i%2 else read(d,site,m,n)[x]
        assert legal(d,head) and scan(d,cases(),{})==0
        assert matrix(t,read(d,site,m,n))[0][0][1]==pos
        out.append([name,site,pos])
    return out


def null(d,i):
    r=rng('N1',i)
    out=[]
    for v in d:
        while True:
            w=v[1:]
            r.shuffle(w)
            if all(x!=y for x,y in zip([v[0]]+w,w)):
                out.append([v[0]]+w)
                break
    return out


def data():
    ds=load()
    d=[ds[n] for n in NAMES]
    assert legal(d,d[0][0])
    return d


if __name__=='__main__':
    start=time.monotonic()
    d=data()
    checks=plants(d[0][0])
    detail={}
    score=scan(d,cases(),detail)
    result=dict(plants=checks,details=detail,hits=score,head_rank=d[0][0])
    for arm in 'N1','words':
        values=[]
        for i in range(999):
            if arm=='N1':
                z=null(d,i)
                assert legal(z,d[0][0]) and all(sorted(x)==sorted(y) for x,y in zip(z,d))
                values.append(scan(z,cases()))
            else:
                values.append(scan(d,cases(i)))
        result[arm]=dict(hist=Counter(values),tail=(1+sum(v>=score for v in values))/1000)
    result['seconds']=time.monotonic()-start
    (OUT/'test.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)
