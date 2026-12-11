"""Whole-window deletion profile by incremental binary linear elimination."""
from replay import *
from math import comb
from time import perf_counter

count = lambda x: bin(x).count('1')
full = (1<<18)-1
blocks = [[k for k,e in enumerate(coords) if w in events[e]] for w in range(1,19)]
masks = [sum(1<<k for k in block) for block in blocks]
ab = [(glyph[p],glyph[q]) for p,q in coords]


def sizes_possible(components):
    bits = 1
    for a,b in components:
        bits = bits<<a | bits<<b
    return bool(bits>>41&1)


def balanced(basis,free):
    # Express each label as (component root XOR sign expression).
    # Pivot indices 18..100 are labels, 0..17 are signs or RHS.
    expr = []
    sizes = Counter()
    for i in range(18,101):
        if i not in basis:
            root,tail = i,0
        else:
            r = basis[i]^(1<<i)
            j = r.bit_length()-1
            root,tail = expr[j-18]
            tail ^= r^(1<<j)
        expr.append((root,tail))
        sizes[root]+=1
    if max(sizes.values())<=42 and sizes_possible([(s,0) for s in sizes.values()]) and free is not None:
        return True
    def check(value):
        sides = Counter(root for root,tail in expr if count(tail&value)%2)
        return sizes_possible([(s-sides[z],sides[z]) for z,s in sizes.items()])
    if free is None:
        return check(1)
    for bits in range(1,1<<len(free)):
        val = sum(1<<j for h,j in enumerate(free) if bits>>h&1)
        for i in range(18):
            if i in basis and count(basis[i]&val)%2:
                val |= 1<<i
        if check(val):
            return True
    return False


def extend(basis,i,arm,omit=0):
    dest = basis.copy()
    for k in blocks[i]:
        if omit>>k&1:
            continue
        a,b = ab[k]
        if a==b and arm=='R1':
            continue
        d = {'free':1<<i,'swap':1,'R1':1,'preserve':0,'parity':ws[i]['clock_offset']&1}[arm]
        r = (1<<(a+18))^(1<<(b+18))^d
        while r:
            j = r.bit_length()-1
            if j not in dest:
                if j<18 and arm!='free':
                    return None
                dest[j] = r
                break
            r ^= dest[j]
    return dest


def survey(arm):
    profile = [[0,0] for _ in range(19)]
    best = {key:[-1,0,0] for key in ('sat_windows','sat_pairs','balanced_windows','balanced_pairs')}
    def visit(start,chosen,union,basis):
        n = count(chosen)
        free = [j for j in range(18) if chosen>>j&1 and j not in basis] if arm=='free' else None
        is_bal = balanced(basis,free)
        profile[n][0]+=1
        profile[n][1]+=is_bal
        for key in best:
            if key.startswith('balanced') and not is_bal:
                continue
            score = n if key.endswith('windows') else count(union)
            if score>best[key][0]:
                best[key] = [score,0,chosen]
            if score==best[key][0]:
                best[key][1]+=1
        for i in range(start,18):
            updated = extend(basis,i,arm)
            if updated is not None:
                visit(i+1,chosen|(1<<i),union|masks[i],updated)
    visit(0,0,0,{})
    return dict(profile=profile,best={k:dict(retained=v,ways=t,drop=[j+1 for j in range(18) if not m>>j&1])
                                    for k,(v,t,m) in best.items()})


def assess(omit):
    basis = {}
    for i in range(18):
        basis = extend(basis,i,'free',omit)
    free = [j for j in range(18) if j not in basis]
    return len(free),83-sum(j>=18 for j in basis),balanced(basis,free)


def losses():
    return {unit:Counter(str(assess(m)) for m in choices) for unit,choices in [
        ('edge',[1<<k for k in range(246)]),
        ('site',[sum(1<<k for k,e in enumerate(coords) if p in e) for p in sites])]}


if __name__=='__main__':
    report = {}
    for arm in (*arms,'free'):
        start = perf_counter()
        report[arm] = survey(arm)
        print(arm,report[arm]['best'],perf_counter()-start,flush=True)
    report['losses'] = losses()
    print(report['losses'])
    (out/'subsets.json').write_text(json.dumps(report,indent=1)+'\n')
