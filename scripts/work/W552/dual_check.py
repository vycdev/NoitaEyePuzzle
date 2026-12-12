"""Independent integer verification of a candidate universal inequality."""
import json
import time
from test_screen import L, LANG, OUT, eye, c
from rare import by_runs


def measure(wires):
    nums = []
    for w in wires:
        weight,pairs2,odd = by_runs(w)
        nums.extend([len(set(w)),-len(w),-pairs2-odd,-weight,-(pairs2//2)])
    return nums


def score(a,b):
    return sum(i*j for i,j in zip(a,b))


def ceilings(price):
    assert len(price)==45 and min(price)>=0
    # Complete frequency convolution. For a fixed number of used signs d
    # the charge past f=2d is linear, so propagate from the preceding cell.
    bands = {}
    for p in range(1,1028):
        caps = tuple(1+sum(n*p>3081*r for r in range(1,5)) for n in L)
        bands.setdefault(caps,[]).append(p)
    ans = [0]*1028
    for caps,group in bands.items():
        limit = max(group)
        dp = [0]+[-10**15]*limit
        for j,b in enumerate(caps):
            a,c,s,e,t = price[5*j:5*j+5]
            nxt = [-10**15]*(limit+1)
            for d in range(1+max(2,b)):
                for f in range(d,2*d+1):
                    v = d*a-f*c-(2*d-f)*s
                    if d>b:
                        assert (d,b)==(2,1)
                        v -= (4-f)*e+(f==2)*t
                    for p in range(f,limit+1):
                        nxt[p] = max(nxt[p],dp[p-f]+v)
            # Extra positions can only reduce the reward. Allow them
            # even on empty panels to upper-bound every feasible state.
            for p in range(1,limit+1):
                nxt[p] = max(nxt[p],nxt[p-1]-c)
            dp = nxt
        for p in group:
            ans[p] = dp[p]
    return ans


def main():
    before = time.perf_counter()
    model = json.loads((OUT/'dual.json').read_text())
    price = model['coeff']
    curve = ceilings(price)
    wires = eye()
    obs = measure(wires)
    assert obs==model['target']
    val = score(price,obs)
    bound = max(curve)
    result = dict(ceiling=bound,achieved_at=[i for i,v in enumerate(curve) if v==bound],
                  aggregate=val,minimum=(val+bound-1)//bound,curve=curve)
    print(bound,val,result['minimum'],flush=True)
    for lang in LANG:
        texts,par = c.parameters(lang)
        count = 0
        min_gap = 10**12
        for i in range(10000):
            r = c.rng(f'{lang}-20261203552-W552-dual-packet',i)
            words,banks = c.design(r,texts[14:],'packet',par)
            w = [c.emit(r,x,b) for x,b in zip(words,banks)]
            if len(set(b''.join(w)))!=83:
                continue
            total = sum(curve[n] for n in c.Counter(''.join(words)).values())
            gap = total-score(price,measure(w))
            assert gap>=0
            min_gap = min(gap,min_gap)
            count += 1
            if count==256:
                break
        assert count==256
        result[lang] = dict(proposals=i+1,cases=count,min_gap=min_gap)
    result['seconds'] = time.perf_counter()-before
    (OUT/'dual_check.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main()
