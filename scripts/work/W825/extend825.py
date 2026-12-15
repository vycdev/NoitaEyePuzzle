"""Can the constructed local suffix be preceded by a related four-letter word?"""
import resource
from collections import Counter
from itertools import permutations
from local825 import OUT
from data815 import L, EDGES, CELLS
from packets import book
from screen import save
from run import Timer
from masks import word_rows, direct
from charts import distance, forest
from attain import ID, moved, repair, search, support, positive


def verify(rows,begin,steps,left,right):
    assert len(steps)==39
    changes = {edge:{10} for edge in EDGES}
    for i,j in EDGES:
        changes[i,j].update(p for p in (left[i],left[j]) if p)
        changes[i,j].update(p+5 for p in (right[i],right[j]) if p)
        assert direct(rows[i],rows[j],tuple(sorted(changes[i,j])))
    # At every step compare actual raw-to-raw maps as well as equality.
    maps = [list(v) for v in begin]
    assert all(sorted(v)==list(ID) for v in maps)
    cards = [[m.index(x) for x in ID] for m in maps]
    for j,col in enumerate(zip(*rows)):
        coords = [m[x] for m,x in zip(maps,col)]
        assert all(c[k]==x for c,k,x in zip(cards,coords,col))
        for a,b in EDGES:
            diff = j in changes[a,b]
            assert (coords[a]!=coords[b])==diff
            if not diff:
                assert steps[j][a]==steps[j][b]
        prev = [[cards[b][k] for k in maps[a]] for a,b in EDGES]
        for r,(c,t) in enumerate(zip(cards,steps[j])):
            if t:
                u,v = t
                c[u],c[v] = c[v],c[u]
                maps[r] = [moved(x,t) for x in maps[r]]
            assert all(c[k]==x for x,k in enumerate(maps[r]))
        for old,(a,b) in zip(prev,EDGES):
            transition = dict(zip(old,[cards[b][k] for k in maps[a]]))
            assert distance(transition)==forest(transition)<=2*int(j in changes[a,b])
    for t in reversed(steps):
        for r,op in enumerate(t):
            maps[r] = [moved(x,op) for x in maps[r]]
    assert maps==begin


def extend(rows,carry,marks,left):
    used = [{x:m[x] for x in row[5:]} for row,m in zip(rows,carry['begin'])]
    free = sorted(set(ID).difference(*(set(v.values()) for v in used)))
    assert len(free)>=8
    for r,row in enumerate(rows):
        for j in range(5):
            symbol = free[4+r] if r and j==left[r] else free[j]
            used[r].setdefault(row[j],symbol)
    maps = []
    for m in used:
        assert len(m)==len(set(m.values()))
        m.update(zip(sorted(set(ID)-m.keys()),sorted(set(ID)-set(m.values()))))
        maps.append([m[j] for j in ID])
    z = [[m[x] for x in v[:5]] for m,v in zip(maps,rows)]
    # The first exchange can only affect the relative names up through
    # its column. Later observations must already line up.
    for r in range(1,4):
        if z[r][left[r]+1:]!=z[0][left[r]+1:]:
            return False
    h = list(ID)
    steps = [[()]*4 for _ in range(5)]+carry['steps']
    for p in range(4,0,-1):
        if p not in left:
            continue
        r = left.index(p)
        changes = repair(z[r],z[0],p)
        if changes is None:
            return False
        first,second = changes
        for k in range(4):
            t = tuple(h[i] for i in (first if k==r else second))
            steps[p][k] = t
            maps[k] = [moved(x,t) for x in maps[k]]
        h = [h[moved(x,second)] for x in ID]
    verify(rows,maps,steps,left,marks)
    return True


def earlier(b):
    counts = Counter()
    for i in b.roots[4].ids:
        word = b.lex.labels[i]
        alts = b.near[i].ids
        freq = Counter(next(j+1 for j,(x,y) in enumerate(zip(word,b.lex.labels[t])) if x!=y)
                       for t in alts)
        for a,b1,c in permutations(range(1,5),3):
            counts[a,b1,c] += freq[a]*freq[b1]*freq[c]
    return counts


def run():
    t = Timer()
    for cell in CELLS:
        for i in range(25):
            positive(*cell,i,extended=verify)
    rows = word_rows(L.EYES,10)
    carry = {}
    marks,cost = search([v[5:] for v in rows],carry)
    flags = {v:extend(rows,carry,marks,(0,*v)) for v in permutations(range(1,5),3)}
    langs = {}
    for lang in ('EN','FI'):
        c = earlier(book(lang))
        second = support(book(lang),marks)
        good = sum(c[v] for v,k in flags.items() if k)
        langs[lang] = dict(nearer=second,farther=good,ordered=good*second,
                       patterns=sum(k and c[v]>0 for v,k in flags.items()))
    data = dict(tested=len(flags),constructed=sum(flags.values()),words=langs,
                controls=100,timing=t.end())
    print(data)
    save('extension',data)


if __name__=='__main__':
    resource.setrlimit(resource.RLIMIT_CPU,(595,600))
    run()
