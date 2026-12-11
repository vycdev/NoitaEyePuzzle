"""Necessary multiplicity and spacing bounds. No charts returned."""
from collections import Counter
from itertools import combinations
from time import perf_counter
import json
from screen import DATA, OUT, formats,load


def hall(sets):
    # It suffices to check small unions, but include every subset.
    if not all(sets):
        return False
    unions = [0]
    for choices in sets:
        mask = sum(1<<(ord(v) if isinstance(v,str) else v) for v in choices)
        for k in range(len(unions)):
            u = unions[k]|mask
            if bin(u).count('1') < 1+bin(k).count('1'):
                return False
            unions.append(u)
    return True


def reach(sets):
    # Process glyphs one at a time. Bit k in reachable means subset k
    # of the source symbols can already be covered by distinct glyphs.
    reachable = 1
    n = len(sets)
    masks = []
    for i in range(n):
        block = 1<<i
        masks.append(((1<<(1<<n))-1)//((1<<block)+1))
    for v in set.union(*sets):
        old = reachable
        for i,c in enumerate(sets):
            if v in c:
                reachable |= (old&masks[i])<<(1<<i)
    return bool(reachable >> ((1<<n)-1))


def gap(a,x,v,y):
    # Match the entire string with all non-a positions as wildcards.
    i = 0
    for glyph in y:
        if x[i]!=a or glyph==v:
            i += 1
            if i==len(x):
                return True
    return False


def exhaustive(a,x,v,y):
    needs = [i for i,t in enumerate(x) if t==a]
    available = [i for i,t in enumerate(y) if t==v]
    for seq in combinations(available,len(needs)):
        offsets = [0]+[j-i for i,j in zip(needs,seq)]+[len(y)-len(x)]
        if offsets==sorted(offsets):
            return True
    return False


def probe(p,s,l,r):
    left,right = Counter(l),Counter(r)
    chars = sorted(set(p+s))
    universe = set(l+r)
    demands = [{v for v in universe if left[v]>=p.count(a) and right[v]>=s.count(a)}
               for a in chars]
    exact = hall(demands)
    assert exact==reach(demands)
    failed = []
    for a,choices in zip(chars,demands):
        ok = {v for v in choices if gap(a,p,v,l) and gap(a,s,v,r)}
        ref = {v for v in universe if exhaustive(a,p,v,l) and exhaustive(a,s,v,r)}
        assert ok==ref
        if not ok:
            failed.append(a)
    return dict(missing=''.join(a for a,d in zip(chars,demands) if not d),hall=exact,
                spacing=''.join(failed))


def controls():
    assert not hall([{0,1},{0,1},{0,1}]) and not reach([{0,1},{0,1},{0,1}])
    for p,ss in formats():
        for s in ss:
            for pad in ('','!'):
                l,r = pad.join(p),pad.join(s)
                for flip in (False,True):
                    buf = (l+r)[::-1] if flip else l+r
                    j = len(r) if flip else len(l)
                    y,z = (buf[j:][::-1],buf[:j][::-1]) if flip else (buf[:j],buf[j:])
                    assert probe(p,s,y,z)==dict(missing='',hall=True,spacing='')
                bad = probe(p,s,list(range(len(p))),list(range(len(s))))
                assert 'O' in bad['missing'] and 'O' in bad['spacing'] and not bad['hall']
    assert probe('ABA','BA','AAB','BA')==dict(missing='',hall=True,spacing='AB')


def main():
    t = perf_counter()
    controls()
    panels = load()
    for msg in json.loads((DATA/'messages.json').read_text())['messages'].values():
        assert [sum(map(len,msg['rows'][k:k+2])) for k in (0,2,4)] == [78]*3
    rows = []
    for mode,(p,ss) in enumerate(formats()):
        for v,s in enumerate(ss):
            for wide in (False,True):
                for rev in (False,True):
                    group = []
                    for name,(c,d,digs,joins) in panels.items():
                        # First three native pairs verified above.
                        for j in joins:
                            left,right = (c[:j],c[j:]) if wide else (c[j-26:j],c[j:j+26])
                            if not wide:
                                assert len(left)==len(right)==26
                            if rev:
                                left,right = right[::-1],left[::-1]
                            item = probe(p,s,left,right)
                            group.append(dict(body=name,join=j,**item))
                    rows.append(dict(mode=mode,v=v,wide=wide,rev=rev,cases=group))
                    print(mode,v,int(wide),int(rev),sum(not a['missing'] for a in group),
                          sum(a['hall'] for a in group),sum(not a['spacing'] for a in group),
                          Counter(''.join(a['spacing'] for a in group)))
    (OUT/'padding.json').write_text(json.dumps(rows,indent=1)+'\n')
    print('seconds',perf_counter()-t)


if __name__=='__main__':
    main()
