"""Sensitivity of the original M critical value."""
from fifo import *
from math import sqrt

def delta(m,l,h,r):
    v = visits(m[l:h])
    rank = {k:i for i,k in enumerate(v)}
    slots = sorted(l+q[-1] for q in v.values())
    coins = [r.random() for _ in slots]
    initial = count(m[l:h])[4]
    for pct in doses:
        y = m.copy()
        attempts = 0
        for t,i in enumerate(slots):
            if coins[t]>=pct/100:
                continue
            for j in sorted(slots[t:],key=lambda j:rank[y[j]]):
                if i==j:
                    break
                a,b = y[i],y[j]
                attempts += 1
                if i<l+v[b][-2]+2:
                    continue
                if j+1==len(m) or y[j+1]!=a:
                    y[i],y[j] = b,a
                    break
        assert clean(y) and Counter(m)==Counter(y)
        w = visits(y[l:h])
        assert all(w[k][:-1]==v[k][:-1] for k in v)
        gain = initial-count(y[l:h])[4]
        assert gain>=0
        yield gain,attempts

doses = [0,5,10,20,25,33,50,75,100]

def main():
    start = time.perf_counter()
    x,f,spans = setup()
    hist = json.loads((OUT/'primary.json').read_text())['eye'][0]['hist']
    threshold = sorted(int(k) for k,n in hist.items() for _ in range(n))[-50]+1
    assert sum(n for k,n in hist.items() if int(k)>=threshold)<=49
    cases = defaultdict(list)
    most = 0
    for i in range(4096):
        y = sample(x,f,'partial',i)
        obs = evaluate(y,spans)[0][0]
        r = rng('coins',i)
        gain = Counter()
        attempts = Counter()
        for p,l,h in spans:
            if len(visits(y[p][l:h]))<2:
                continue
            for pct,(g,a) in zip(doses,delta(y[p],l,h,r)):
                gain[str(pct)] += g
                attempts[pct] += a
            gain[NAMES[p] if NAMES[p] in ('W2','W3') else 'rest'] += g
        most = max(most,max(attempts.values()))
        assert most<=10000
        assert gain['100']==sum(gain[n] for n in ('W2','W3','rest'))
        for k in list(map(str,doses))+['W2','W3','rest']:
            cases[k].append((obs+2*gain[k],gain[k]))
    output = dict(threshold=threshold,max_attempts=most)
    for k,vals in cases.items():
        scores,g = zip(*vals)
        hits = sum(t>=threshold for t in scores)
        p = hits/len(vals)
        output[k] = dict(calls=hits,rate=p,se=sqrt(p*(1-p)/len(vals)),
                         reduction=summary(g),score=summary(scores))
        print(k,hits,p,statistics.mean(g))
    output['seconds'] = time.perf_counter()-start
    (OUT/'partial.json').write_text(json.dumps(output,indent=2)+'\n')

if __name__=='__main__':
    main()
