"""Construct anonymous local maps for a two-change spelling pattern.
The putative exchanges and read classes are per occurrence, with no cipher key.
"""
import resource
from itertools import permutations, combinations, product
from collections import Counter
from local825 import OUT
from data815 import L, model, physical, stream, CELLS, CORE, EDGES
from packets import Case, insert, book, SEED
from masks import word_rows
from screen import save
from distance825 import pools
from joint825 import signature
from run import Timer
from endings import test

ID = tuple(range(83))


def moved(x,t):
    return t[1-t.index(x)] if x in t else x


def backward(row,names,extra,ref):
    # Outside names on E3 may be set canonically. Leave two additional
    # outside names available beside its three in the actual six cells.
    free = [x for x in dict.fromkeys(row[:6]) if x not in names]
    used = list(names.values())+extra
    orders = [extra[:len(free)]] if ref else permutations(extra,len(free))
    seen = set()
    for vals in orders:
        chart = {**names,**dict(zip(free,vals))}
        y = tuple(chart[x] for x in row[:6])
        for t in ((),*combinations(used,2)):
            if t and not set(t).intersection(y):
                continue
            z = tuple(moved(x,t) for x in y)
            if z not in seen:
                seen.add(z)
                yield z,(chart,t)


def repair(x,y,p):
    # Close open paths to get a minimum-swap permutation of the names.
    # From earlier cells of this panel x to their common coordinates y.
    f = dict(zip(x[:p],y[:p]))
    if len(f)!=len(set(y[:p])) or any(f[i]!=j for i,j in zip(x[:p],y[:p])):
        return
    for a in f.keys()-set(f.values()):
        b = a
        while b in f:
            b = f[b]
        f[b] = a
    ops = []
    arr = list(ID)
    for a,b in f.items():
        if arr[a]!=b:
            t = arr[a],b
            ops.append(t)
            if len(ops)>2:
                return
            arr = [moved(k,t) for k in arr]
    assert all(arr[i]==j for i,j in f.items())
    if arr[x[p]]==y[p]:
        if len(ops)==2 or y[p] in y[:p]:
            return
        ops.append((y[p],next(k for k in ID if k not in y[:p+1])))
    return tuple((ops+[(),()])[:2])


def forward(rows,begin,steps,marks):
    # Invert the initial maps, then apply each change as physical swaps
    # of entries in a list. Check the four read classes before every move.
    cards = [[m.index(k) for k in ID] for m in begin]
    for j,col in enumerate(zip(*rows)):
        coords = [c.index(x) for c,x in zip(cards,col)]
        for a,b in EDGES:
            diff = (j==5 or (j!=0 and j in (marks[a],marks[b])))
            assert (coords[a]!=coords[b])==diff
            if not diff:
                assert steps[j][a]==steps[j][b]
        for c,swap in zip(cards,steps[j]):
            if swap:
                x,y = swap
                c[x],c[y] = c[y],c[x]
    return [[c.index(x) for x in ID] for c in cards]


def construct(rows,marks,pack,carry=None):
    end = []
    for chart,_ in pack:
        v = dict(chart)
        v.update(zip(sorted(set(ID)-v.keys()),sorted(set(ID)-set(v.values()))))
        end.append([v[j] for j in ID])
    maps = [m[:] for m in end]
    steps = [[()]*4 for _ in range(34)]
    steps[5] = [t for _,t in pack]
    for r,(_,t) in enumerate(pack):
        maps[r] = [moved(x,t) for x in maps[r]]
    ref = [[m[x] for x in row[:6]] for m,row in zip(maps,rows)]
    # At the earlier distinct changes undo one exchange on the singleton
    # and one common exchange on the three other rows. Conjugate through
    # the current coordinates of the E3 reference.
    h = list(ID)
    for p in range(4,0,-1):
        if p not in marks:
            continue
        r = marks.index(p)
        first,second = repair(ref[r],ref[0],p)
        for k in range(4):
            t = tuple(h[i] for i in (first if k==r else second))
            steps[p][k] = t
            maps[k] = [moved(x,t) for x in maps[k]]
        h = [h[moved(x,second)] for x in ID]
    assert forward(rows,maps,steps,marks)==end
    if carry is not None:
        carry.update(begin=maps,steps=steps,end=end)
    return sum(bool(t) for v in steps for t in v)


def search(rows,carry=None):
    names = []
    for r in rows:
        names.append({x:i for i,x in enumerate(dict.fromkeys(r[6:]))})
    n = len(names[0])
    extra = list(range(n,n+5))
    opts = [list(backward(row,names[i],extra,i==0)) for i,row in enumerate(rows)]
    for ref,origin in opts[0]:
        groups = []
        for possible in opts[1:]:
            good = {}
            for x,item in possible:
                if x[5]==ref[5]:
                    continue
                for p in range(4,0,-1):
                    if x[p+1:5]!=ref[p+1:5]:
                        break
                    if (p,x[5]) not in good and repair(x,ref,p) is not None:
                        good[p,x[5]] = item
            groups.append(good)
            if not good:
                break
        if len(groups)<3:
            continue
        for keys in product(*groups):
            marks,ends = zip(*keys)
            if len(set(marks))==len(set(ends))==3:
                mark = (0,*marks)
                pack = [origin]+[g[k] for g,k in zip(groups,keys)]
                count = construct(rows,mark,pack,carry)
                return mark,count


def support(b,mark):
    roots,choices,_ = pools(b)
    want = tuple(sum(1<<j for j in range(5) if j==4 or j+1 in (mark[r],mark[s]))
                 for r,s in EDGES)
    n = 0
    for i in roots.ids:
        for alt in permutations(choices[i][2].ids,3):
            words = [b.lex.labels[x] for x in (i,*alt)]
            n += signature(words)==want
    return n


def positive(lang,act,i,extended=None):
    case = Case(lang,act,i,f'{SEED}/attain')
    g = stream(*case.args,'changes')
    mark = (0,*g.sample(range(1,5),3))
    segs = [bytearray(case.template) for _ in range(4)]
    for k,j in enumerate(mark):
        if k:
            segs[k][5+j] = g.choice([x for x in range(case.K-1) if x!=segs[k][5+j]])
    for r,c in zip(segs,g.sample(range(case.K-1),4)):
        r[10] = c
    if extended:
        more = (0,*g.sample(range(1,5),3))
        for k,r in enumerate(segs):
            r[:6] = bytes([case.K-1])+case.template[:5]
            r[11] = case.K-1
            if k:
                r[more[k]] = g.choice([x for x in range(case.K-1) if x!=r[more[k]]])
    tx = insert(case.base,segs)
    ct = model.encode(tx,case.key)
    assert physical(tx,case.key)==ct
    width = 39 if extended else 34
    rows = word_rows(ct,width-29)
    actions = [f(ID) for f in case.key['U']]
    common = [Counter(v).most_common(1)[0][0] for v in zip(*actions)]
    assert sorted(common)==list(ID)
    start = []
    for p,c in CORE:
        a = list(L.D)
        for j in tx[p][:c+27-width]:
            a = [a[t] for t in actions[j]]
        start.append([a.index(t) for t in ID])
    steps = []
    h = list(ID)
    for t in range(width):
        h = [h[x] for x in common]
        moves = []
        for s in segs:
            u = actions[s[t+39-width]]
            delta = [j for j in ID if common[j]!=u[j]]
            assert len(delta) in (0,2)
            moves.append(tuple(h[j] for j in delta))
        steps.append(moves)
    if extended:
        extended(rows,start,steps,more,mark)
    else:
        forward(rows,start,steps,mark)


def run():
    t = Timer()
    for case in CELLS:
        for i in range(25):
            positive(*case,i)
    rows = word_rows(L.EYES,5)
    assert not test(rows)['all_pairs']
    answer = search(rows)
    out = dict(controls=100,found=bool(answer))
    if answer:
        marks,count = answer
        out.update(exchanges=count,words={l:support(book(l),marks) for l in ('EN','FI')})
    save('attain',dict(**out,timing=t.end()))
    print(out,t.end())


if __name__=='__main__':
    resource.setrlimit(resource.RLIMIT_CPU,(595,600))
    run()
