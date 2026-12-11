"""Check repeated-source positions only, leaving other positions as wildcards."""
from collections import Counter
from itertools import combinations
from random import Random
from time import perf_counter
import json
from screen import OUT,load,formats


def occurrences(x,y,m,chars):
    locations = {}
    for i,b in enumerate(y):
        locations.setdefault(b,[]).append(i)
    choices = []
    for a in chars:
        needs = [i for i,b in enumerate(x) if b==a]
        options = []
        for pos in locations.values():
            for indices in combinations(pos,len(needs)):
                offsets = [i-k for k,i in zip(needs,indices)]
                if 0<=offsets[0] and offsets[-1]<=len(y)-len(x) and offsets==sorted(offsets):
                    options.append(list(zip(needs,offsets)))
        if not options:
            return set()
        choices.append(options)

    splits = set()
    def visit(h,assigned):
        if h==len(choices):
            lo = max(t for i,t in assigned if i<m)
            hi = min(t for i,t in assigned if i>=m)
            splits.update(range(m+lo,m+hi+1))
            return
        for opt in choices[h]:
            pairs = sorted(assigned+opt)
            if all(a[1]<=b[1] for a,b in zip(pairs,pairs[1:])):
                visit(h+1,pairs)
    visit(0,[(-1,0),(len(x),len(y)-len(x))])
    return splits


def greedy(x,y,m,chars):
    # For a fixed projection the earliest prefix end and latest suffix
    # start bound *all* legal cuts, because extra cells may be skipped.
    counts = Counter(y)
    def end(text,stream,tests):
        k = 0
        for i,v in enumerate(stream):
            if text[k] not in tests or tests[text[k]]==v:
                k+=1
                if k==len(text):
                    return i+1
        return len(stream)+1
    def visit(tests):
        low = end(x[:m],y,tests)
        high = len(y)-end(x[m:][::-1],y[::-1],tests)
        if low>high:
            return set()
        if len(tests)==len(chars):
            return set(range(low,high+1))
        a = chars[len(tests)]
        cuts = set()
        for v,n in counts.items():
            if n>=x.count(a):
                cuts.update(visit({**tests,a:v}))
        return cuts
    return visit({})


def controls():
    rng = Random(46906)
    for _ in range(500):
        x = ''.join(rng.choices('ABC',k=rng.randrange(3,8)))
        y = rng.choices(range(4),k=rng.randrange(len(x),11))
        m = rng.randrange(1,len(x))
        chars = ''.join(sorted(set(x)))[:2]
        brute = set()
        for sub in combinations(range(len(y)),len(x)):
            if all(len({y[j] for i,j in enumerate(sub) if x[i]==a})==1 for a in chars):
                brute.update(range(sub[m-1]+1,sub[m]+1))
        assert brute==greedy(x,y,m,chars)==occurrences(x,y,m,chars)
    for p,ss in formats():
        for s in ss:
            x = p+s
            chars = ''.join(a for a,n in Counter(x).items() if n>1)
            for gap in (1,2):
                y = [i for k,a in enumerate(x) for i in [ord(a),-k-1][:gap]]
                for step in (1,-1):
                    physical = y[::step]
                    a = occurrences(x,physical[::step],len(p),chars)
                    assert len(p)*gap in a and a==greedy(x,y,len(p),chars)


def main():
    t = perf_counter()
    controls()
    panels = load()
    rows = []
    for mode,(p,ss) in enumerate(formats()):
        for v,s in enumerate(ss):
            x = p+s
            chars = 'OEN'+''.join(a for a,n in Counter(x).items() if n>1 and a not in 'OEN')
            for rev in (False,True):
                for tests in ['OE','OEN',chars]:
                    hits = {}
                    for name,(c,d,digs,joins) in panels.items():
                        y = c[::-1] if rev else c
                        splits = occurrences(x,y,len(p),tests)
                        assert splits==greedy(x,d[::-1] if rev else d,len(p),tests)
                        if splits:
                            cuts = sorted(len(c)-i if rev else i for i in splits)
                            hits[name]=dict(cuts=cuts,registered=sorted(set(cuts)&set(joins)))
                    print(mode,v,rev,repr(tests),len(hits),sum(len(h['cuts']) for h in hits.values()),
                          {k:h['registered'] for k,h in hits.items() if h['registered']})
                    rows.append(dict(mode=mode,v=v,rev=rev,tests=tests,hits=hits))
    (OUT/'order.json').write_text(json.dumps(rows,indent=1)+'\n')
    print('seconds',perf_counter()-t)


if __name__=='__main__':
    main()
