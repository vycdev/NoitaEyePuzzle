"""Ordered subsequences, optionally changing flags at equal-letter word boundaries."""
import itertools,time,json
from collections import Counter
from signs import OUT,menu,rng,base
from replay import read,flag
from textsupport import words
from selection import choose


def variants():
    for key,t,spans in menu():
        if '#' in t:
            continue
        w = words(key)
        sites = [sum(map(len,w[:i])) for i in range(1,len(w)) if w[i-1][-1]==w[i][0]]
        for choices in itertools.product((0,1),repeat=len(sites)):
            cuts = [i for i,c in zip(sites,choices) if c]
            original = t.upper()
            phrase = ''.join(flag(original[i:j]) for i,j in zip([0]+cuts,cuts+[len(t)]))
            pos = [j+sum(c<=j for c in cuts) for j in range(len(t))]
            assert not cuts or phrase.count('e')+phrase.count('r')<t.count('e')+t.count('r')
            yield key,phrase,pos,spans[-1][0]


def choices(t,pos,x,c):
    # The slack at each selected letter never decreases.
    extra = len(x)-1-(pos[-1]+1)
    target = [pos[i] for i,u in enumerate(t) if u==c]
    rows = []
    for v,n in Counter(x[1:]).items():
        if n<len(target):
            continue
        for js in itertools.combinations([j for j in range(1,len(x)) if x[j]==v],len(target)):
            data = [(i,j-i-1) for i,j in zip(target,js)]
            if 0<=data[0][1] and data[-1][1]<=extra and ordered(data):
                rows.append((v,data))
    return rows


def ordered(data):
    return all(a[1]<=b[1] for a,b in zip(data,data[1:]))


def select(bank,types,distinct=True):
    types = sorted(types,key=lambda c:len(bank[c]))
    def visit(i,used,path):
        if i==len(types):
            return path
        for v,pairs in bank[types[i]]:
            if distinct and v in used:
                continue
            path2 = sorted(path+pairs)
            if ordered(path2):
                out = visit(i+1,used|{v},path2)
                if out is not None:
                    return out
    return visit(0,set(),[])


def greedy(t,pos,x,types,distinct):
    # Independent negative check. Enumerate choices of ranks by multiplicity
    # only, consume the chosen labels as early as possible.
    domains = [[v for v in set(x[1:]) if x[1:].count(v)>=t.count(c)] for c in types]
    for combo in itertools.product(*domains):
        if distinct and len(set(combo))!=len(types):
            continue
        need = dict(zip(types,combo))
        j = 1
        for i in range(pos[-1]+1):
            c = t[pos.index(i)] if i in pos[:len(t)] else None
            if c in need:
                while j<len(x) and x[j]!=need[c]:
                    j+=1
            j+=1
            if j>len(x):
                break
        else:
            return True
    return False


def solve(t,pos,x):
    bank = {c:choices(t,pos,x,c) for c in dict.fromkeys(t)}
    repeat = sorted([c for c in bank if t.count(c)>1],key=lambda c:(len(bank[c]),-t.count(c)))
    for n in range(1,len(repeat)+1):
        for group in itertools.combinations(repeat,n):
            if select(bank,group) is None:
                distinct = select(bank,group,False) is not None
                assert not greedy(t,pos,x,group,distinct)
                return ['different' if distinct else 'equal',''.join(group)]
    path = choose(bank,list(bank))
    if path is None:
        return ['singleton',None]
    js = [a+s+1 for a,s in path]
    assert len(js)==len(t) and base.pairs_ok(t,[x[j] for j in js])
    assert js[0]>=1 and js[-1]+pos[-1]-pos[len(t)-1]<len(x)
    assert all(js[j]-js[j-1]>=pos[j]-pos[j-1] for j in range(1,len(t)))
    return ['yes',js]


def tests(cases):
    n = 0
    for t in ('ABA','ABCA','ABACB','ABC','AA'):
        for gap in [0,1]:
            pos = [i+gap*(i>=1) for i in range(len(t))]
            for y in itertools.product(range(3),repeat=6):
                if any(a==b for a,b in zip(y,y[1:])):
                    continue
                x = (66,)+y
                result = solve(t,pos,x)
                assert (result[0]=='yes')==any(base.pairs_ok(t,[y[v[i]] for i in pos])
                   for v in itertools.combinations(range(6),pos[-1]+1))
                n+=1
    for i,(_,t,pos,m) in enumerate(cases,1):
        r = rng('padding',i)
        seq = r.sample([v for v in range(83) if v!=66],len(set(t))+4)
        assign = dict(zip(dict.fromkeys(t),seq))
        x = [66]
        for j,c in enumerate(t):
            if j and (pos[j]-pos[j-1]>1 or r.random()<.25):
                x.append(r.choice(seq[-4:]))
            x.append(assign[c])
        assert base.legal(x)
        assert solve(t,pos,x)[0]=='yes'
    print('tests',n,len(cases),flush=True)


if __name__=='__main__':
    start = time.monotonic()
    cases = list(variants())
    tests(cases)
    xs = read()
    rows = []
    for key,t,pos,m in cases:
        row = [[solve(u,pos,x) for x in xs] for u in (t[:m],t)]
        rows.append([key,t,pos,m,row])
    for j in range(2):
        print(j,Counter((k,len(v or [])) for *_,r in rows for k,v in r[j]))
        print(Counter(v for *_,r in rows for k,v in r[j] if k=='equal'))
    (OUT/'padding.json').write_text(json.dumps(rows))
    print(time.monotonic()-start)
