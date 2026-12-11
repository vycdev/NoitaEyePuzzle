"""Full-menu plant discrimination for two nulls."""
import json
import random
from collections import Counter
from screen import MENU, OUT, Q, source, menus, evaluate
from replay import physical, NAMES


def spaced():
    rng = random.Random(46503)
    for _ in range(999):
        qs = []
        for q in Q:
            chars = list(q.replace(" ",""))
            rng.shuffle(chars)
            qs.append("".join(c if c==" " else chars.pop() for c in q))
        yield qs


def signature(x):
    labels = {}
    return tuple(labels.setdefault(t,len(labels)) for t in x)


def signatures(qs):
    return [signature(source(qs[q],sp,d)) for q,sp,a,d in MENU]


def plant(setting):
    q,sp,a,d = setting
    types = source(Q[q],sp,d)
    bodies = {}
    rng = random.Random(465030+MENU.index(setting))
    for k in (0,2):
        unused = [v for v in range(83) if v!=66]
        rng.shuffle(unused)
        f = {} if a else {types[0]:66}
        for t in types:
            if t not in f:
                f[t] = unused.pop()
        head = [66]*a+[f[t] for t in types]
        for name in NAMES[k:k+2]:
            bodies[name] = head + [unused.pop() for _ in range(26-len(head))]
    return bodies


def measure(bodies, banks):
    expected = []
    for q,sp,a,d in MENU:
        n = len(source(Q[q],sp,d))
        x,y,u,v = [bodies[k][a:a+n] for k in NAMES]
        expected.append(signature(x) if x==y and u==v and signature(x)==signature(u) else None)
    passing = [i for i,(r,t) in enumerate(zip(expected,signatures(Q))) if r==t]
    assert passing==[i for i,s in enumerate(MENU) if evaluate(bodies,s)["score"]]
    wins = [max([2*len(expected[i]) for i in passing if MENU[i][2]==a]+[0]) for a in range(2)]
    best = [i for i in passing if 2*len(expected[i])==max(wins)]
    nulls = {}
    for key,bank in banks.items():
        scores = Counter(max((2*len(r) for r,t in zip(expected,sigs) if r==t),default=0) for sigs in bank)
        nulls[key] = dict(hist=dict(scores),p=(1+sum(v for k,v in scores.items() if k>=max(wins)))/1000)
    return dict(passing=passing, wins=wins, best=best, nulls=nulls)


if __name__=="__main__":
    banks = {k:[signatures(qs) for qs in m] for k,m in (("printed",menus()),("slots",spaced()))}
    eyes = measure(physical(),banks)
    print(eyes)
    rows = []
    for i,setting in enumerate(MENU):
        r = measure(plant(setting),banks)
        assert i in r["passing"]
        print(i,setting,r["wins"],r["best"],*[x["p"] for x in r["nulls"].values()])
        rows.append(r)
    (OUT/"power.json").write_text(json.dumps(dict(menu=MENU,eyes=eyes,plants=rows),indent=1)+"\n")
