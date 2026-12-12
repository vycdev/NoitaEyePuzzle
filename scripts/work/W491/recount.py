"""Count left-to-right with states of exchangeable remaining multiplicities."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import permutations
import json
from screen import OUT, inputs
from slide import START


def sequence(x, begin, end, hits):
    """Shuffle [prefix=25, begin) and [end, len(x)); report both inner flanks."""
    free = x[25:begin]+x[end:]
    c = Counter(free)
    first, last = x[begin], x[end-1]
    # Distinguish only the two seam labels. A group is (hit, remaining count).
    width = max(c.values())
    size = 2*width
    marks = list(dict.fromkeys([first,last]))
    def group(v):
        if v in marks:
            return size+marks.index(v)
        return width*(v in hits)+c[v]-1
    h = [0]*(size+len(marks))
    for label,count in c.items():
        g = group(label)
        h[g] += count if g>=size else 1
    skip = group(x[24]) if c[x[24]] else -1
    a,b = group(first),group(last)

    def options(state,prev):
        for i,n in enumerate(state):
            if n==0:
                continue
            if i>=size:
                if i==prev:
                    continue
                dest = i
                ways = 1
                hit = marks[i-size] in hits
            else:
                ways = n-(i==prev)
                if ways==0:
                    continue
                dest = i-1 if i%width else -1
                hit = i>=width
            h = list(state)
            h[i] -= 1
            if 0<=dest<size:
                h[dest] += 1
            yield tuple(h),dest,ways,hit,i

    # Iterative transfer up to the left flank. Throw away each old layer.
    states = {(tuple(h),skip):1}
    peak = 1
    for _ in range(begin-26):
        following = defaultdict(int)
        for (state,prev),n in states.items():
            for new,dest,ways,_,_ in options(state,prev):
                following[new,dest] += n*ways
        states = following
        peak = max(peak,len(states))
    # Once past right flank only multiplicity and last-label exclusion matter.
    @lru_cache(None)
    def finish(hist,avoid):
        if not any(hist):
            return 1
        total = 0
        for i,m in enumerate(hist):
            if m and m>(avoid==i):
                new = list(hist)
                new[i] -= 1
                if i:
                    new[i-1] += 1
                total += (m-(avoid==i))*finish(tuple(new),i-1)
        return total

    @lru_cache(None)
    def right(state):
        sums = [0,0]
        for new,dest,ways,hit,_ in options(state,b):
            hist = [new[i]+new[i+width] for i in range(width)]
            for count in new[size:]:
                if count:
                    hist[count-1] += 1
            avoid = new[dest]-1 if dest>=size else dest%width if dest>=0 else -1
            sums[hit] += ways*finish(tuple(hist),avoid)
        return sums

    result = [0]*4
    for (state,prev),n in states.items():
        for new,_,ways,hit,i in options(state,prev):
            if i!=a:
                for r,amount in enumerate(right(new)):
                    result[2*hit+r] += n*ways*amount
    return result,peak


def check():
    for left,right in [(1,2),(1,1),(3,2),(4,6)]:
        for hits in ({1,3},{2,4}):
            x = [9]*24+[1,1,2,2,left,8,right,3,3,4,1]
            counts = [0]*4
            for y in set(permutations(x[25:28]+x[31:])):
                z = [1]+list(y[:3])+[left,8,right]+list(y[3:])
                if all(i!=j for i,j in zip(z,z[1:])):
                    counts[2*(y[2] in hits)+(y[3] in hits)] += 1
            assert counts==sequence(x,28,31,hits)[0]


def main():
    check()
    data,_,_,atlas = inputs()
    tables = json.loads((OUT/"exact.json").read_text())["tables"]
    results = {}
    no_extra = 1
    for (p,s),table in zip(START.items(),tables):
        x = data[p]
        core = x[s:s+28]
        hits = {v for v in core if core.count(v)>1}
        counts,peak = sequence(x,s,s+28,hits)
        reference = [0]*4
        for key,n in table.items():
            l,r = (int(i)>=0 and core[int(i)] in hits for i in key.split(','))
            reference[2*l+r] += n
        assert counts==reference
        print(p,peak,[n/sum(counts) for n in counts])
        results[p] = dict(counts=counts,peak=peak)
        if p in ("E3","E5"):
            fixed = {62} if p=="E3" else set()
            for row in atlas:
                for q,(i,j) in zip(row["bodies"],row["coordinates"]):
                    if p==q:
                        fixed.update(range(i+1,j+1))
            end = max(fixed)+1
            assert end==s+28 and fixed==set(range(min(fixed),end))
            masked,_ = sequence(x,min(fixed),end,hits)
            prob = (masked[1]+masked[3])/sum(masked)
            print(p,prob)
            results[p].update(masked=masked,extra=prob)
            no_extra *= 1-prob
    results["any_extra"] = 1-no_extra
    print(results["any_extra"])
    (OUT/"recount.json").write_text(json.dumps(results)+'\n')


if __name__=="__main__":
    main()
