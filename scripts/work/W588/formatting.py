"""Variable spaces and suppressions, by direct enumeration and by bit masks."""
from crib import *
from orders import cuts
from itertools import combinations
from functools import lru_cache


def forms(words,eye):
    # Generate with an online state machine. Tail is length beyond EYES.
    state = {('',None)}
    for i,w in enumerate(words):
        if i:
            state |= {(s+' ',p) for s,p in state}
        if w=='EYES':
            state = {(s+eye,len(s)) for s,p in state}
        else:
            for c in w:
                state = {(s+c,p) for s,p in state}|{(s,p) for s,p in state if s.endswith(c)}
    return state


def alt(words,eye):
    # First insert spaces, then take subsets of deletable indices.
    for gaps in product(['',' '],repeat=len(words)-1):
        t = ''.join(a+b for a,b in zip(words,(*gaps,'')))
        i = len(''.join(a+b for a,b in zip(words[:words.index('EYES')],gaps)))
        assert t[i:i+4]=='EYES'
        t = t[:i]+eye+t[i+4:]
        deletable = [j for j in range(1,len(t)) if not i<=j<i+len(eye) and t[j]==t[j-1]]
        for k in range(len(deletable)+1):
            for d in combinations(deletable,k):
                yield ''.join(c for j,c in enumerate(t) if j not in d),i-sum(j<i for j in d)


def windows(rows,n):
    for p,x in enumerate(rows):
        for s in range(len(x)-n+1):
            yield p,s,x[s:s+n]


def direct(rows,templates,n):
    # A spanning chain per rank suffices.
    out = set()
    for p,s,x in windows(rows,n):
        prev = {}
        chain = []
        for j,g in enumerate(x):
            if g in prev:
                chain.append((prev[g],j))
            prev[g] = j
        for t,h in templates:
            for i,j in chain:
                if t[i]!=t[j]:
                    break
            else:
                out.add((p,s,t,h))
    return out


def bit_scan(rows,templates,n):
    # Reverse index the text-side equalities, intersect once per rank pair.
    @lru_cache(None)
    def accept(i,j):
        return int(''.join('1' if t[i]==t[j] else '0' for t,h in reversed(templates)),2)
    result = set()
    for p,s,x in windows(rows,n):
        live = (1<<len(templates))-1
        for i,j in combinations(range(n),2):
            if x[i]==x[j]:
                live &= accept(i,j)
                if not live:
                    break
        while live:
            k = live.bit_length()-1
            result.add((p,s,*templates[k]))
            live ^= 1<<k
    accept.cache_clear()
    return result


def compare(rows,options,n):
    hits = bit_scan(rows,options,n)
    assert hits==direct(rows,options,n)
    return hits


def controls(options):
    for t,h in [min(options,key=len_key),max(options,key=len_key)]:
        n = len(t)
        x = code(tokens([t],False))
        for s in (0,5):
            z = bytes([80,81,80,81,80])
            pos = z[:s]+x+z[s:]
            assert legal(pos) and (0,s,t,h) in compare([pos],[(t,h)],n)
            j = next(i for i in range(2,n-1) if t[i]!=t[0] and x[0] not in (x[i-1],x[i+1]))
            neg = pos[:s+j]+x[:1]+pos[s+j+1:]
            assert legal(neg) and (0,s,t,h) not in compare([neg],[(t,h)],n)


def len_key(opt):
    return len(opt[0]),opt


def combine(rows,left,right,eye):
    totals = []
    for pairs in (PAIRS,JOINS):
        tested = k = linked = 0
        for (i,s,a,h),(j,t,b,g) in product(left,right):
            if (i,j) not in pairs or (pairs is JOINS and (s+len(a)!=len(rows[i]) or t)):
                continue
            tested += 1
            x,y = rows[i][s:s+len(a)],rows[j][t:t+len(b)]
            ok = all(r!=v or a[u]==b[w] for u,r in enumerate(x) for w,v in enumerate(y))
            assert ok==(len(set(zip(x+y,a+b)))==len(set(x+y)))
            if ok:
                k+=1
                linked += x[h:h+len(eye)]==y[g:g+len(eye)]
        totals.append(dict(local=tested,joint=k,linked=linked))
    return totals


def main():
    start = perf_counter()
    rows,_ = data()
    results = []
    for m in range(8):
        seg,eye = cuts(m)
        out = dict(cuts=seg,arms=[])
        found = []
        for words0 in WORDS:
            all_t = forms(words0,eye)
            assert all_t==set(alt(words0,eye))
            assert len({t for t,h in all_t})==len(all_t)
            controls(all_t)
            hist = Counter(len(t) for t,h in all_t)
            hits = set()
            for n in hist:
                options = sorted(o for o in all_t if len(o[0])==n)
                hits |= compare(rows,options,n)
            found.append(hits)
            out['arms'].append(dict(sizes=hist,windows=sum((sum(SIZES)-9*(n-1))*v for n,v in hist.items()),
                                    count=len(hits),coordinates=len(set((i,s) for i,s,t,h in hits)),
                                    digest=sha256(json.dumps(sorted(hits)).encode()).hexdigest()))
        out['joint'] = combine(rows,*found,eye)
        print(m,[z['count'] for z in out['arms']],out['joint'],flush=True)
        results.append(out)
    (OUT/'formatting.json').write_text(json.dumps(dict(rows=results,seconds=perf_counter()-start),indent=2)+'\n')


if __name__=='__main__':
    main()
