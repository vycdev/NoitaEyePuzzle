"""Run from repository root with python3 scripts/work/W469/screen.py."""
import csv
import json
import random
from collections import Counter
from pathlib import Path
from time import perf_counter

OUT = Path('results/work/W469')
DATA = Path('data/derived')
NAMES = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
P = 'FROM ONE BY THE'
S = [' MEDIATION OF ONE', ' MEDITATION OF ONE']


def formats():
    return [(P.replace(' ', ''), [s.replace(' ', '') for s in S]), (P, S)]


def load():
    src = json.loads((DATA/'messages.json').read_text())['messages']
    with (DATA/'trigrams.csv').open() as f:
        csvrows = list(csv.DictReader(f))
    panels = {}
    for name in NAMES:
        records = [r for r in csvrows if r['message'] == name]
        c = [int(r['value']) for r in records]
        boundaries = [i for i in range(1,len(c)) if records[i]['row_pair'] != records[i-1]['row_pair']]
        digits, joins = [], []
        rows = src[name]['rows']
        for k in range(0,len(rows),2):
            if k:
                joins.append(len(digits))
            u,l = rows[k:k+2]
            assert (len(u)+len(l)) % 3 == 0
            for t in range((len(u)+len(l))//3):
                x = 3*(t//2)
                ds = (l[x+2],l[x+1],u[x+2]) if t%2 else (u[x],u[x+1],l[x])
                r = records[len(digits)]
                assert int(r['index']) == len(digits) and int(r['row_pair']) == k//2
                d = ''.join(map(str,ds))
                assert d == r['digits_base5']
                digits.append(d)
        physical = [int(d,5) for d in digits]
        assert c == physical == src[name]['values'] and joins == boundaries
        selected = [j for j in boundaries if j>=24][:2]
        assert len(selected)==2
        panels[name] = c,physical,digits,selected
    return panels


def check(p,s,y):
    # First occurrence in either direction supplies a contradiction witness.
    f,b = {},{}
    n = 0
    for i,(a,v) in enumerate(zip(p+s,y)):
        if a in f and f[a][0]!=v:
            return False, (min(f[a][1],b.get(v,(None,i))[1]),i)
        if v in b and b[v][0]!=a:
            return False, (b[v][1],i)
        f.setdefault(a,(v,i))
        b.setdefault(v,(a,i))
        if i>=len(p) and f[a][1]<len(p):
            n += 1
    assert len(y)==len(p+s)
    return n>=5,None


def replay(p,s,y):
    x = p+s
    assert len(x)==len(y)
    for i in range(len(x)):
        for h in range(i):
            if (x[h]==x[i]) != (y[h]==y[i]):
                return False,(h,i)
    return sum(a in p for a in s)>=5,None


def controls():
    rng = random.Random(46901)
    for p,ss in formats():
        for v in range(2):
            for _ in range(2):
                chart = dict(zip(dict.fromkeys(p+ss[1]),rng.sample(range(83),30)))
                y = [chart[a] for a in p+ss[v]]
                i = len(p)+ss[1].index('T')
                z = y[:i]+([] if v else [chart['T']])+y[i+v:]
                assert z == [chart[a] for a in p+ss[1-v]]
                for text,w in [(y,v),(z,1-v)]:
                    a,b,c = sorted(set(range(83))-set(chart.values()))[:3]
                    buf = [a]+text+[b,c]
                    for shift in (-1,0,1):
                        for test in (check,replay):
                            got = [test(p,s,buf[1+shift:1+shift+len(p+s)])[0] for s in ss]
                            assert got == [shift==0 and w==k for k in range(2)]


def run(panels,arms,receipt=None):
    counts = []
    for mode,(p,ss) in enumerate(arms):
        bodies = set()
        for name,(c,physical,digits,joins) in panels.items():
            for j in joins:
                start = j-len(p)
                calls = []
                for v,s in enumerate(ss):
                    end = j+len(s)
                    assert 0<=start and end<=len(c)
                    ok,pair = check(p,s,c[start:end])
                    assert (ok,pair)==replay(p,s,physical[start:end])
                    calls.append(ok)
                    if receipt is None:
                        continue
                    def witness(h,i):
                        return [h,i,digits[h],digits[i],physical[h]==physical[i]]
                    anchors = [witness(start+p.index(a),j+t) for t,a in enumerate(s) if a in p]
                    for h,i,dh,di,equal in anchors:
                        assert (c[h]==c[i])==equal
                    o_pair = witness(start+p.index('O'),start+p.rindex('O'))
                    receipt.append(dict(body=name,join=j,spaces=bool(mode),variant='AB'[v],
                                        repeated_O=o_pair,
                                        start=start,end=end,pass_call=ok,
                                        conflict=witness(*(start+k for k in pair)) if pair else None,
                                        forecasts=anchors))
                if sum(calls)==1:
                    bodies.add(name)
        counts.append(len(bodies))
    return counts


def main():
    start = perf_counter()
    controls()
    panels = load()
    rows = []
    counts = run(panels,formats(),rows)
    rng = random.Random(469)
    null = Counter()
    for _ in range(999):
        arms = [(p,[''.join(rng.sample(s,len(s))) for s in ss]) for p,ss in formats()]
        null[max(run(panels,arms))]+=1
    summary = dict(counts=counts,null=null,tail=(1+sum(n for k,n in null.items() if k>=max(counts)))/1000,
                   glyphs=sum(len(c) for c,*_ in panels.values()))
    print(summary,'seconds',perf_counter()-start)
    for mode in (False,True):
        r = [a for a in rows if a['spaces']==mode]
        print(mode,Counter((a['conflict'][1]-a['start'] if a['conflict'] else None) for a in r[::2]))
        for v in 'AB':
            z = [a for a in r if a['variant']==v]
            print(v,len(z[0]['forecasts']),Counter(sum(w[-1] for w in a['forecasts']) for a in z))
    (OUT/'screen.json').write_text(json.dumps(dict(summary=summary,rows=rows),indent=1)+'\n')


if __name__=='__main__':
    main()
