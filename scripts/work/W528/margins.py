"""Panel-conditioned null and dual implementation for short byte sequences."""
from math import lcm
from statistics import median, mean
import json
import time
from screen import OUT, save, rng, holm
from replay import rebuild, parse, recode, generate, lengths

scale = lcm(*(n-87 for n in lengths))


def substring(s):
    phrases = set()
    start = 0
    for end in range(1,len(s)+1):
        p = s[start:end]
        if p not in phrases:
            phrases.add(p)
            start = end
    return len(phrases)+(start<len(s))


def metrics(a,b):
    s = a+b
    v = parse(a)+parse(b)-parse(s)
    w = len(set(a)&set(b))
    assert v==substring(a)+substring(b)-substring(s)
    assert w==len(set(a))+len(set(b))-len(set(s))
    return v,w


def edges(rows):
    return [metrics(a[-32:],b[:32]) for a,b in zip(rows,rows[1:])]


def inspect(rows,name,i):
    bank = [[metrics(row[k-32:k],row[k:k+32]) for k in range(32,len(row)-31)] for row in rows]
    orig = edges(rows)
    alt = edges(recode(rows,rng(name+'-rename',i)))
    stats = []
    for k in [0,1]:
        t = sum(v[k] for v in orig)*scale
        expected = [sum(x[k] for x in v)*(scale//len(v)) for v in bank]
        stats.extend([t,t-sum(expected[:-1]),t-sum(expected[1:])])
    cut = [[v[0] for v in row] for row in bank]
    wins = sum(v[0]<median(row) for v,row in zip(orig,cut))
    probs = []
    for side,subset in [('left',cut[:-1]),('right',cut[1:])]:
        g = rng(name+'-'+side,i)
        samples = [sum(g.choice(v) for v in subset) for _ in range(1999)]
        for join in (orig,alt):
            total = sum(v[0] for v in join)
            probs.append((1+sum(x<=total for x in samples))/2000)
    adj = holm(probs)
    return stats,wins>=6 and max(adj[0::2])<=.05,probs


def run():
    t = time.perf_counter()
    controls = json.loads((OUT/'controls.json').read_text())
    for arm in ['recoded','continuous']:
        for i,r in enumerate(controls[arm]):
            _,hit,p = inspect(generate(arm,i),arm,i)
            assert hit==r['hit'] and p[::2]+p[1::2]==r['p']
    rows = rebuild()
    data = json.loads(open('data/derived/messages.json').read())['messages']
    labels = sorted({x for m in data.values() for x in m['values'][1:]})
    heads = [labels.index(data[s+str(j)]['values'][24]) for j in range(1,6) for s in ('east','west') if s+str(j) in data]
    assert len(heads)==9
    obs,hit0,p = inspect(rows,'eye',0)
    assert not hit0 and p[::2]+p[1::2]==json.loads((OUT/'eye.json').read_text())['p']
    trials = []
    attempts = []
    hits = 0
    for i in range(999):
        g = rng('N',i)
        new = []
        for head,s in zip(heads,rows):
            count = 0
            while True:
                count += 1
                a = list(s)
                g.shuffle(a)
                if a[0]!=head and all(x!=y for x,y in zip(a,a[1:])):
                    break
            attempts.append(count)
            assert sorted(s)==sorted(a)
            new.append(bytes(a))
        result,hit,_ = inspect(new,'N',i)
        hits += hit
        trials.append(result)
    raw = [(1+sum(x>=a for x in v))/1000 for a,v in zip(obs,zip(*trials))]
    report = dict(obs=[x/scale for x in obs],means=[mean(v)/scale for v in zip(*trials)],
                  p=raw,holm=holm(raw),hits=hits,max_attempts=max(attempts),scale=scale)
    print(report)
    save('margins',dict(report,scaled=trials),t)


if __name__=='__main__':
    run()
