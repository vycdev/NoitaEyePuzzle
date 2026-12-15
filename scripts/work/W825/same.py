"""Try to carry the local construction through an unaltered farther word."""
from itertools import product
from collections import defaultdict
import resource
import json
from local825 import OUT
from data815 import L
from masks import word_rows
from screen import save
from run import Timer
from attain import ID, backward, repair, construct, moved, support
from extend825 import verify
from packets import book


def finish(rows,marks,pack):
    carry = {}
    construct([v[5:] for v in rows],marks,pack,carry)
    used = [{x:m[x] for x in row[5:]} for row,m in zip(rows,carry['begin'])]
    free = sorted(set(ID).difference(*(set(v.values()) for v in used)))
    for j in range(5):
        pinned = {v[row[j]] for v,row in zip(used,rows) if row[j] in v}
        if len(pinned)>1:
            return False
        x = next(iter(pinned)) if pinned else free.pop()
        for v,row in zip(used,rows):
            v[row[j]] = x
            if len(set(v.values()))<len(v):
                return False
    maps = []
    for v in used:
        v.update(zip(sorted(set(ID)-v.keys()),sorted(set(ID)-set(v.values()))))
        maps.append([v[j] for j in ID])
    verify(rows,maps,[[()]*4 for _ in range(5)]+carry['steps'],(0,)*4,marks)
    return True


def options(row,extra,first,watch):
    names = {x:i for i,x in enumerate(dict.fromkeys(row[11:]))}
    for ref,origin in backward(row[5:],names,extra,first):
        chart,op = origin
        occupied = frozenset(moved(v,op) for v in chart.values())
        exposed = frozenset(moved(chart[v],op) for v in row[:5] if v in chart)
        yield ref,origin,occupied,exposed


def apply(xs,ops):
    return frozenset(moved(moved(x,ops[0]),ops[1]) for x in xs)


def search_same(rows):
    n = len(set(rows[0][11:]))
    opts = [list(options(row,list(range(n,n+5)),r==0,r==2)) for r,row in enumerate(rows)]
    trials = 0
    for ref,origin,taken,_ in opts[0]:
        groups = {}
        for r in (2,1,3):
            good = {}
            for x,item,occ,seen in opts[r]:
                if x[5]==ref[5]:
                    continue
                for p in (4,3,2,1):
                    if x[p+1:5]!=ref[p+1:5]:
                        break
                    ops = repair(x,ref,p)
                    if ops is None:
                        continue
                    forced = apply(seen,ops)
                    if forced&taken:
                        continue
                    good.setdefault((p,x[5],forced if r==2 else apply(occ,ops)),item)
            groups[r] = good
            if not good:
                break
        if not groups.get(3):
            continue
        for a,w in groups[2].items():
            for b,u in groups[1].items():
                if a[0]==b[0] or a[1]==b[1] or a[2]&b[2]:
                    continue
                for c,v in groups[3].items():
                    if c[0] in (a[0],b[0]) or c[1] in (a[1],b[1]) or c[2]&a[2]:
                        continue
                    marks = (0,b[0],a[0],c[0])
                    trials += 1
                    if finish(rows,marks,(origin,u,w,v)):
                        return marks,trials
    return None,trials


def run():
    t = Timer()
    assert json.loads((OUT/'star.json').read_text())['joint']
    marks,trials = search_same(word_rows(L.EYES,10))
    words = {l:support(book(l),marks) for l in ('EN','FI')} if marks else {}
    result = dict(found=bool(marks),words=words,tries=trials,timing=t.end())
    print(result)
    save('same',result)


if __name__=='__main__':
    resource.setrlimit(resource.RLIMIT_CPU,(290,300))
    run()
