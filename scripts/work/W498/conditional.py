"""Branch-preserving controls and exact recursion over novelty masks."""
from collections import Counter
import itertools
import json
import math
import time
from screen import OUT, LATE, IDS, FACT, ORDERS, read, rng, source, evaluate, events, signature


def conditional(packet):
    words = {}
    for arm in ('branch','fork','gap'):
        counts = Counter()
        for i in range(999):
            r = rng(arm,i)
            w = []
            for k,a in LATE.items():
                x = packet[k]
                lo,hi = ((24,a) if arm=='gap' else
                         (a+(34 if arm=='fork' and k!='E5' else 30),len(x)))
                t = x[lo:hi]
                while True:
                    r.shuffle(t)
                    y = x[:lo]+t+x[hi:]
                    if all(p!=q for p,q in zip(y,y[1:])):
                        break
                labels = signature(y[a:])[1]
                b = 24 if arm=='gap' else a
                w.append(evaluate(events(b,y[b:],labels))[1])
            counts[','.join(w)]+=1
        words[arm] = counts
    # Invariant for *all* legal permutations, even ignoring adjacency.
    for k,a in LATE.items():
        x = packet[k]
        labels = signature(x[a:])[1]
        gap = Counter(d for i,d in events(24,x[24:a],labels))
        assert sum(n>=2 for n in gap.values())<=1
        for b in (30,34):
            pre = evaluate(events(a,x[a:a+b],labels))[1]
            assert pre=='ULD'
    return words


def advance(states,sig,start,end,ids):
    """Previous class compressed to direction or '*', and order of second hits."""
    for i in range(start,end):
        size = len(set(sig[:i]))
        if sig[i]==size:
            fresh = Counter()
            for (_,w),n in states.items():
                fresh[ids.get(size,'*'),w]+=n
            states = fresh
        else:
            assert 0<=sig[i]<size and size>=2
            live = [d for v,d in ids.items() if v<size]
            nxt = Counter()
            for (prev,w),n in states.items():
                other = size-len(live)-(prev=='*')
                if other:
                    nxt['*',w]+=n*other
                for d in live:
                    if d!=prev:
                        nxt[d,w if d in w else w+d]+=n
            assert sum(nxt.values())==sum(states.values())*(size-1)
            states = nxt
    return states


def tree(sigs,fork1=30,fork2=34,ids=IDS,fixed=False):
    a,b,c = sigs
    assert a[:fork2]==b[:fork2] and b[:fork1]==c[:fork1]
    if fixed:
        w = evaluate([(j,ids[v]) for j,v in enumerate(a[:fork1]) if v in ids])[1]
        root = Counter({(ids.get(a[fork1-1],'*'),w):1})
    else:
        root = advance({('*',''):1},a,0,fork1,ids)

    def endings(state,sig,start):
        result = Counter()
        for (_,w),n in advance({state:1},sig,start,len(sig),ids).items():
            result[w]+=n
        return result

    # Collapse E4/W4 before joining E5. Avoid expanding the full cube.
    joint = Counter()
    for st,n in root.items():
        endc = endings(st,c,fork1)
        for t,m in advance({st:1},a,fork1,fork2,ids).items():
            enda,endb = endings(t,a,fork2),endings(t,b,fork2)
            for u,nu in enda.items():
                for v,nv in endb.items():
                    if u[:3]!=v[:3] or min(len(u),len(v))<3:
                        continue
                    for z,nz in endc.items():
                        if z[:3]==u[:3]:
                            joint[u,v,z]+=n*m*nu*nv*nz
    denom = math.prod(len(set(s[:i]))-1 for s,start in zip(sigs,(fork1 if fixed else 0,fork2,fork1))
                      for i in range(start,len(s)) if s[i] in s[:i])
    return joint,denom


def brute():
    def extend(prefix,s):
        i = len(prefix)
        if i==len(s):
            yield prefix
            return
        vals = [s[i]] if s[i] not in s[:i] else set(prefix)-{prefix[-1]}
        for v in vals:
            yield from extend(prefix+[v],s)

    ids = dict(enumerate('URDL'))
    s = [[0,1,2,3,0,1,2,3,1],[0,1,2,3,0,1,2,4,0],[0,1,2,3,0,4,2,1,3]]
    for fixed in (False,True):
        cnt = Counter()
        total = 0
        for head in ([s[0][:5]] if fixed else extend([],s[0][:5])):
            for ab in extend(head,s[0][:7]):
                for triple in itertools.product(extend(ab,s[0]),extend(ab,s[1]),extend(head,s[2])):
                    words = tuple(''.join(ids[x] for i,x in enumerate(seq) if x in ids and seq[:i].count(x)==1) for seq in triple)
                    total+=1
                    if min(map(len,words))>=3 and len(set(w[:3] for w in words))==1:
                        cnt[words]+=1
        assert (cnt,total)==tree(s,5,7,ids,fixed)
        print('tiny fork',total,sum(cnt.values()))


def summary(joint,denom):
    selected = {}
    for o in ORDERS:
        selected[o] = sum(n for t,n in joint.items() if o in t and set(t)<={o,o[:3]})
    exact = joint[FACT,FACT[:3],FACT[:3]]
    counts = dict(observed=exact,fact=selected[FACT],any_order=sum(selected.values()))
    return dict(denominator=denom,counts=counts,prob={k:v/denom for k,v in counts.items()},orders=selected)


def slots(s):
    idx = [i for i,v in enumerate(s) if v in s[:i]]
    out = Counter()
    for perm in set(itertools.permutations(s[i] for i in idx)):
        t = s.copy()
        for i,v in zip(idx,perm):
            t[i]=v
        if any(t[i] not in t[:i] for i in idx) or any(x==y for x,y in zip(t,t[1:])):
            continue
        ev = [(i,IDS[t[i]]) for i in idx if t[i] in IDS]
        w = ''.join(dict.fromkeys(d for _,d in ev))
        out[w,int(t[-1]==10 and 10 not in t[s.index(10)+1:-1])]+=1
    return {f'{w}/{z}':n for (w,z),n in sorted(out.items())}


if __name__=='__main__':
    start = time.monotonic()
    brute()
    p = read()
    s = list(source(p).values())
    stats = dict(controls=conditional(p),slots=slots(s[0][:35]))
    for fixed in (False,True):
        stats[str(fixed)] = summary(*tree(s,fixed=fixed))
    print(stats['controls'],stats['slots'])
    for fixed in (False,True):
        print(fixed,stats[str(fixed)]['prob'])
    (OUT/'conditional.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(time.monotonic()-start)
