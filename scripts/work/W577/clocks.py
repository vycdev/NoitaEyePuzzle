from time import perf_counter
from itertools import product,combinations
from subprocess import check_output
import json
from scan import WORDS,OUT,ROOT
from replay import raw,spelling,pairset
from skip import eligible,blocks


def delta(s):
    return [b-a for a,b in zip(s,s[1:])]


def main():
    start = perf_counter()
    y = raw()
    t = spelling(WORDS,1,0)
    slots = eligible(t)
    info = {}
    projections = []
    for j in (5,6):
        x = y[j][1:]
        proj = [z for z in blocks(t,x) if pairset([x[i] for i in z])==pairset([t[i] for i in slots])]
        projections.append(proj)
        data = [j,len(x),len(proj),*x]
        for z in proj:
            pin = dict(zip(slots,z))
            data.extend(pin.get(i,-1) for i in range(len(t)))
        out = check_output([str(ROOT/'generated/work_W577/period')],
                           text=True,input=' '.join(map(str,data)))
        for lab,row in zip(('free','flush'),out.splitlines()):
            n,cycles,best,both,*tail = map(int,row.split())
            assert n=={5:[550512,77940],6:[1229284,703248]}[j][lab=='flush']
            first = tail[:22]
            mask = [i in first for i in range(first[0],first[-1]+1)]
            assert pairset(t)==pairset([y[j][i] for i in first])
            assert best==next(k for k in range(1,len(mask)) if mask[k:]==mask[:-k])
            info[f'{j}-{lab}'] = dict(count=n,cycles=cycles,best=best,twice=both,
                positions=first,hist=dict(zip(tail[22::2],tail[23::2])))
    # At least one edge per unequal distance between adjacent repeat anchors.
    def lower(a,b):
        return sum(i!=j for i,j in zip(delta(a),delta(b)))
    bound = min(lower(a,b) for a,b in product(*projections))
    def fill(a,b,extra=0):
        # Extend only with pairs of local gap lists attaining the lower bound,
        # or allow 'extra' additional mismatches.
        xs,ys = y[5][1:],y[6][1:]
        fa,fb = {xs[i] for i in a},{ys[i] for i in b}
        def go(k,u,v,budget):
            if k==len(slots):
                for i in range(1,min(len(xs)-a[-1],len(ys)-b[-1])):
                    if xs[a[-1]+i] in fa or ys[b[-1]+i] in fb:
                        continue
                    for j in range(i+1,min(len(xs)-a[-1],len(ys)-b[-1])):
                        if xs[a[-1]+j] in fa|{xs[a[-1]+i]} or ys[b[-1]+j] in fb|{ys[b[-1]+i]}:
                            continue
                        return u+[a[-1]+i,a[-1]+j],v+[b[-1]+i,b[-1]+j]
                return
            missing = slots[k]-slots[k-1]-1
            for r in combinations(range(a[k-1]+1,a[k]),missing):
                addA = {xs[i] for i in r}
                if fa&addA or len(addA)<missing:
                    continue
                for s in combinations(range(b[k-1]+1,b[k]),missing):
                    addB = {ys[i] for i in s}
                    if fb&addB or len(addB)<missing:
                        continue
                    loss = lower([a[k-1],*r,a[k]],[b[k-1],*s,b[k]])-int(
                        a[k]-a[k-1]!=b[k]-b[k-1])
                    if loss>budget:
                        continue
                    fa.update(addA);fb.update(addB)
                    found = go(k+1,u+[*r,a[k]],v+[*s,b[k]],budget-loss)
                    fa.difference_update(addA);fb.difference_update(addB)
                    if found:
                        return found
        return go(1,[a[0]],[b[0]],extra)
    for a,b in product(*projections):
        if lower(a,b)==bound:
            found = fill(a,b)
            if found:
                break
    assert found and lower(*found)==bound
    assert all(pairset(t)==pairset([y[j][i+1] for i in z]) for j,z in zip((5,6),found))
    info['bound'] = bound
    info['attained'] = [[i+1 for i in z] for z in found]
    info['seconds'] = perf_counter()-start
    print(info)
    (OUT/'period.json').write_text(json.dumps(info,indent=1)+'\n')

if __name__=='__main__':
    main()
