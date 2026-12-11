"""Upper bounds independent of successful prefix teaching."""
from collections import Counter
import json
from random import Random
from time import perf_counter
from screen import OUT, load, formats


def opportunities(p,pre,post):
    choices = {}
    for a,v in zip(p,pre):
        choices.setdefault(v,set()).add(a)
    return [choices.get(v,set()) for v in post]


def trial(panels,mode,v,p,s,registered):
    counts,types,late = Counter(),Counter(),Counter()
    records = []
    m = len(p)
    for name,(c,_,d,joins) in panels.items():
        starts = [j-m for j in joins] if registered else range(len(c)-len(p+s)+1)
        for k in starts:
            for step in ((1,) if registered else (1,-1)):
                cells = list(range(k,k+len(p+s)))[::step]
                y = [c[i] for i in cells]
                possible = opportunities(p,y[:m],y[m:])
                hits = [i for i,a in enumerate(s) if a in possible[i]]
                replay = [i for i,a in enumerate(s)
                          if any(b==a and d[cells[h]]==d[cells[m+i]] for h,b in enumerate(p))]
                assert hits==replay
                counts[len(hits)] += 1
                types[len(set(s[i] for i in hits))] += 1
                late[sum(i>s.index('I') for i in hits)] += 1
                if registered:
                    records.append([name,k+m,hits])
    return dict(mode=mode,v=v,registered=registered,counts=counts,types=types,late=late,records=records)


def score(panels,arms):
    scores = []
    for p,ss in arms:
        by_body = []
        for c,physical,_,joins in panels.values():
            values = []
            for j in joins:
                pre = c[j-len(p):j]
                possible = opportunities(p,pre,c[j:j+len(ss[1])])
                for s in ss:
                    n = sum(a in possible[t] for t,a in enumerate(s))
                    # Reverse lookup from physical suffix to prefix indices.
                    assert n == sum((a,w) in set(zip(p,physical[j-len(p):j]))
                                    for a,w in zip(s,physical[j:]))
                    values.append(n)
            by_body.append(max(values))
        scores.append(sorted(by_body)[-2])
    return max(scores)


def main():
    t = perf_counter()
    panels = load()
    rows = []
    for mode,(p,ss) in enumerate(formats()):
        for v,s in enumerate(ss):
            for reg in (True,False):
                row = trial(panels,mode,v,p,s,reg)
                rows.append(row)
                print(mode,v,reg,row['counts'],max(row['types']),max(row['late']))
    observed = score(panels,formats())
    rng = Random(46903)
    null = Counter()
    for _ in range(999):
        arms = []
        for p,ss in formats():
            m = ss[0].index('I')+1
            arms.append((p,[s[:m]+''.join(rng.sample(s[m:],len(s)-m)) for s in ss]))
        null[score(panels,arms)]+=1
    tail = (1+sum(n for v,n in null.items() if v>=observed))/1000
    print(observed,null,tail,perf_counter()-t)
    (OUT/'forecasts.json').write_text(json.dumps(dict(rows=rows,score=observed,null=null,tail=tail),indent=1)+'\n')


if __name__=='__main__':
    main()
