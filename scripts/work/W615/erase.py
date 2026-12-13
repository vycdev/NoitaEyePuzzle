"""Spacing-free necessary conditions. Project each text before testing it."""
import json,time
from collections import Counter
import crib as c
from cross import routes
from replay import controls,raw
from insertions import domains,feasible,powers


def chronological(t,y,d):
    # For any bind order, the chronological leftmost embedding with unbound
    # positions consumed as wildcards is a necessary condition.
    slots={v:[i for i,w in enumerate(t) if w==v] for v in d}
    counts=Counter(y)
    def visit(known,options):
        def extend(v,z):
            known[v]=z
            cursor=0
            for w in t:
                if w in known:
                    try: cursor=y.index(known[w],cursor)
                    except ValueError: break
                cursor+=1
                if cursor>len(y):break
            else:
                del known[v]
                return True
            del known[v]
            return False
        if not options:return True
        live={}
        for v,labels in options.items():
            live[v]=[z for z in labels if extend(v,z)]
            if not live[v]:return False
        v=min(live,key=lambda k:len(live[k]))
        vals=live.pop(v)
        return any(visit({**known,v:z},live) for z in vals)
    return visit({}, {v:[z for z,n in counts.items() if n>=len(places)]
                      for v,places in slots.items()})


def possible(t,y):
    if not t:return True
    d=domains(t,y)
    a=feasible(d,list(d))
    b=chronological(t,y,d)
    assert a==b
    return a


def family(bs,indices):
    return [''.join(v for i,v in zip(p,b) if i in indices and v.isupper())
            for b,p in zip(bs,routes())]


def first(bs,indices,rows):
    for m,t in zip(c.MODES,family(bs,indices)):
        for k,y in sorted(rows.items(),key=lambda kv:-len(kv[1])):
            if possible(t,y):return [m,k]
    return None


if __name__=='__main__':
    start=time.monotonic()
    rows,a,bs=controls(0,'E',raw())
    letters=sorted(v for v,n in Counter(bs[0]).items() if n>=2)
    assert len(letters)==9
    bad={}
    freq=Counter()
    for sub in powers(letters):
        ids=[i for i,v in enumerate(bs[0]) if v in sub]
        if first(bs,ids,rows) is None:
            bad[''.join(sub)]=ids
            freq[len(sub)]+=1
    out=dict(impossible=freq)
    if bad:
        shortest=min(map(len,bad))
        out['shortest']=[k for k in bad if len(k)==shortest]
        lo=min(map(len,bad.values()))
        out['fewest_slots']=[k for k,v in bad.items() if len(v)==lo]
        ids=bad[out['fewest_slots'][0]]
        for j in ids[:]:
            if not first(bs,[i for i in ids if i!=j],rows):ids.remove(j)
        out['ids']=ids
        out['patterns']=family(bs,ids)
        out['deletion']={i:first(bs,[j for j in ids if j!=i],rows) for i in ids}
        assert all(out['deletion'].values()) and first(bs,ids,rows) is None
    out['seconds']=time.monotonic()-start
    print(out)
    (c.OUT/'erase.json').write_text(json.dumps(out,indent=1)+'\n')
