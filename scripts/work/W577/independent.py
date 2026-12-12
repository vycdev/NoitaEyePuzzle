"""Different letter groups for each copy. Exact integer counts, no names."""
import json
from itertools import product
from collections import defaultdict, Counter
from time import perf_counter
from scan import WORDS,OUT,code,rng
from replay import raw,pairset
from segments_replay import patterns


def grouping(words,mask,m):
    bit = 0
    units = []
    for word in words:
        pending = ''
        line = []
        for i,c in enumerate(word):
            pending += c
            if i==len(word)-1 or (mask>>bit)&1:
                line.append((pending,m and not line))
                pending = ''
            bit += int(i!=len(word)-1)
        if units:
            units.append(None)
        units.extend(line)
    def tagged(y):
        flag = False
        for i,z in enumerate(y):
            flag = bool(i and z==y[i-1] and not flag)
            yield z,flag
    return tuple(tagged([z for z in units if z])),tuple(tagged(units))


def catalog(words,table):
    source = defaultdict(Counter)
    diagonal = Counter()
    for mask in range(1<<sum(len(w)-1 for w in words)):
        for mode in (0,1):
            t,u = grouping(words,mask,mode)
            a,b = code(t),code(u)
            n = len(t)
            for s,k in enumerate([a,b]):
                r = n+s-len(set(k))
                source[k][mode,n,r,s] += 1
            for key in [(a,a),(a,b),(b,a),(b,b)]:
                if key in table:
                    diagonal[key] += 1
    return source,diagonal


def direct(table,src):
    counts = Counter()
    places = Counter()
    for (a,b),mult in table.items():
        seen = set()
        for (m,n,r,s),c in src.get(a,{}).items():
            for (p,k,h,t),d in src.get(b,{}).items():
                if p==m:
                    counts[m,n,k,min(r,h)] += mult*c*d
                    seen.add(min(r,h))
        for v in seen:
            places[v] += mult
    return counts,places


def indexed(y,src):
    left,right = defaultdict(Counter),defaultdict(Counter)
    for j,x in enumerate(y):
        for i in range(1,len(x)-3):
            for k in range(i+4,min(i+25,len(x))+1):
                key = code(x[i:k])
                for (m,n,r,_),count in src.get(key,{}).items():
                    left[m,j,k][n,r] += count
                    right[m,j,i][n,r] += count
    out = Counter()
    for (m,j,k),l in left.items():
        neighbor = [(j+1,1)] if k==len(y[j]) else [(j,k),(j,k+1)]
        for p,q in neighbor:
            for (n,r),a in l.items():
                for (h,s),b in right[m,p,q].items():
                    out[m,n,h,min(r,s)] += a*b
    return out


def tiny():
    gen = rng('cuts',0)
    for trial in range(24):
        words = ('AB','BC','AC','DE')
        y = [bytes([9]+[gen.randrange(10) for _ in range(17)]) for _ in range(2)]
        if trial%2==0:
            t = grouping(words,trial%16,0)[0]
            u = grouping(words,(trial+5)%16,0)[1]
            y[0] = bytes([9])+code(t)+code(u)
        table = patterns(y,shared=False)
        source,diagonal = catalog(words,table)
        total,diag = 0,0
        for mode in range(2):
            for a,b in product(range(16),repeat=2):
                for t,u in product(grouping(words,a,mode),grouping(words,b,mode)):
                    for j,x in enumerate(y):
                        for i in range(1,len(x)-len(t)+1):
                            if pairset(x[i:i+len(t)])!=pairset(t):
                                continue
                            end = i+len(t)
                            choices = [x[end+g:end+g+len(u)] for g in range(2)]
                            if end==len(x) and j+1<len(y):
                                choices.append(y[j+1][1:len(u)+1])
                            for v in choices:
                                if len(v)==len(u) and pairset(v)==pairset(u):
                                    total += 1
                                    diag += int(a==b)
        d,_ = direct(table,source)
        assert total==sum(d.values()) and d==indexed(y,source)
        assert diag==sum(n*table[k] for k,n in diagonal.items())


def main():
    start = perf_counter()
    tiny()
    y = raw()
    table = patterns(y,shared=False)
    source,diagonal = catalog(WORDS,table)
    shared = sum(n*table[k] for k,n in diagonal.items())
    assert shared==json.loads((OUT/'segments_replay.json').read_text())['eye'][0]
    d,places = direct(table,source)
    assert d==indexed(y,source)
    least = min(44-n-k for m,n,k,r in d)
    worst = min(22-min(n,k) for m,n,k,r in d)
    best = max(places)
    example = None
    for (a,b),mult in table.items():
        for m,n,r,s in source.get(a,{}):
            for p,k,h,t in source.get(b,{}):
                if p==m and min(r,h)==best:
                    example = [m,n,k,s,t,pairset(a),pairset(b),mult]
                    break
            if example:
                break
        if example:
            break
    out = dict(diagonal=shared,total=sum(d.values()),least=least,worst=worst,
               placements=places,best=best,example=example,seconds=perf_counter()-start)
    print(out)
    out['by_lengths'] = [[*key,v] for key,v in sorted(d.items())]
    (OUT/'independent.json').write_text(json.dumps(out,indent=1)+'\n')

if __name__=='__main__':
    main()
