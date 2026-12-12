"""Loss of determinism and a wording-independent doublet obstruction."""
from collections import Counter,defaultdict
from itertools import product, permutations
from time import perf_counter
import json
from scan import OUT,WORDS,tokens,code,plant,spans,rng,shuffled,text,PANELS
from replay import raw,spelling,pairset


def layouts(y):
    for a,b in product(range(2),repeat=2):
        n,k = 22+3*a,22+3*b
        for j,x in enumerate(y):
            for g in (0,1):
                for i in range(1,len(x)-n-k-g+1):
                    yield a,b,g,j,i,j,i+n+g
            if j<8:
                yield a,b,2,j,len(x)-n,j+1,1


def potential(x,y,sa,sb):
    for v,s in [(x,sa),(y,sb)]:
        if s and not (v[5]==v[11]==v[20] and v.count(v[5])==3):
            return False
    return sa!=sb or code(x)==code(y)


def audit(y):
    cnt = Counter()
    for a,b,g,j,i,h,k in layouts(y):
        x,z = y[j][i:i+22+3*a],y[h][k:k+22+3*b]
        passed = potential(x,z,a,b)
        sep = {(5,11),(5,20),(11,20)}
        def valid(v,s):
            return not s or set((p,q) for p,q in pairset(v)
                       if p in (5,11,20) or q in (5,11,20))==sep
        assert passed==(valid(x,a) and valid(z,b) and (a!=b or pairset(x)==pairset(z)))
        cnt[f'{a}{b}-{g}'] += 1
        assert not passed
    for r in range(24):
        key,p,_,_ = plant(y,r)
        (j,i,t),(h,k,u) = spans(key)
        assert potential(p[j][i:i+len(t)],p[h][k:k+len(u)],key[1],key[2])
    # Verify necessity on every ordering of a tiny four-word bag,
    # including runs crossing a word break only when unspaced.
    cases = 0
    for w in sorted(set(permutations('AAABBC'))):
        line = (w[0],w[1],''.join(w[2:4]),''.join(w[4:]))
        for m,a,b in product(range(2),repeat=3):
            u,v = [code(tokens(line,m,s)) for s in (a,b)]
            for s,z in [(a,u),(b,v)]:
                if s:
                    assert z[1]==z[3]==z[6] and z.count(z[1])==3
            if a==b:
                assert pairset(u)==pairset(v)
            cases += 1
    return dict(counts=cnt,tiny=cases,spaces=sum(x[i+5]==x[i+11]==x[i+20]
                for x in y for i in range(1,len(x)-24)))


def collisions(y):
    table = {}
    for j,x in enumerate(y):
        for a in range(2):
            n = 22+3*a
            for i in range(1,len(x)-n+1):
                z = x[i:i+n]
                seen = {}
                pairs = []
                for p,c in enumerate(z):
                    if c in seen:
                        pairs.append((seen[c],p))
                    seen[c] = p
                table[a,j,i] = pairs
    return table


def one_way(y,table,words,verify=False):
    hits = []
    both_unique = set()
    for m in range(2):
        ts = [tokens(words,m,s) for s in range(2)]
        ok = {(a,j,i) for (a,j,i),pairs in table.items()
              if all(ts[a][l]==ts[a][r] for l,r in pairs)}
        if verify:
            for a,j,i in table:
                t = spelling(words,m,a)
                z = y[j][i:i+len(t)]
                assert ((a,j,i) in ok)==(len(set(zip(z,t)))==len(set(z)))
        for a,j,i in sorted(ok):
            end = i+len(ts[a])
            for b in range(2):
                for g in range(3):
                    if g==2 and end!=len(y[j]):
                        continue
                    h,k = (j+1,1) if g==2 else (j,end+g)
                    if (b,h,k) in ok:
                        r = sum(len(table[key]) for key in [(a,j,i),(b,h,k)])
                        if not r:
                            both_unique.add((a,b,g,j,i,h,k))
                        hits.append((m,a,b,g,j,i,h,k,r))
    return hits,both_unique


def report(y,hits):
    rows = []
    for m,a,b,g,j,i,h,k,r in hits:
        copies = []
        for s,p,q in [(a,j,i),(b,h,k)]:
            t = spelling(WORDS,m,s)
            z = y[p][q:q+len(t)]
            aliases = defaultdict(set)
            for letter,v in zip(t,z):
                aliases[str(letter)].add(v)
            copies.append(dict(panel=PANELS[p],start=q,repeat_pairs=pairset(z),
                               aliases={l:len(v) for l,v in aliases.items()}))
        rows.append(dict(mode=m,spaces=[a,b],gap=g,copies=copies,retained=r))
    return rows


def main():
    start = perf_counter()
    y = raw()
    stats = audit(y)
    table = collisions(y)
    hits,both = one_way(y,table,WORDS,True)
    result = dict(universal=stats,hits=report(y,hits),both_distinct=len(both))
    for label in ('N1','text'):
        counter = Counter()
        for r in range(999):
            gen = rng(label,r)
            if label=='text':
                h,d = one_way(y,table,text(gen),r<10)
            else:
                z = shuffled(y,gen)
                h,d = one_way(z,collisions(z),WORDS,r<10)
            counter[len(h),len(d),sum(v[-1]>0 for v in h)] += 1
        result[label] = sorted([*k,v] for k,v in counter.items())
        print(label,sum(v for (n,d,u),v in counter.items() if n>=len(hits)),
              sum(v for (n,d,u),v in counter.items() if u))
    result['seconds'] = perf_counter()-start
    print(stats,hits,both,result['seconds'])
    (OUT/'relax.json').write_text(json.dumps(result,indent=1)+'\n')

if __name__=='__main__':
    main()
