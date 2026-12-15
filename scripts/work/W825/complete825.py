"""Last-step charts with every pre-change agreement imposed in full coordinates."""
import json
from itertools import product, permutations, combinations
from functools import lru_cache
from collections import Counter
import resource
import numpy as np
from local825 import OUT
from data815 import L, CORE, EDGES, CELLS, model, physical, stream
from search import extract
from packets import Case, WINDOW, SEED, insert, book
from screen import save
from run import Timer
from star import expanded
from masks import independent, direct
from joint825 import options, signature
from attain import moved, ID
from charts import distance, forest
from distance825 import pools


def row_choices(row):
    # Preserve the type of final exchange for construction. It has no
    # bearing on earlier constraints once the named positions are known.
    a,v = long_options(row)
    assert a.shape[1]==12 and a.dtype==np.int32
    by = {}
    for key,seq in enumerate(a):
        by.setdefault(tuple(max(-1,int(x)) for x in seq[:-1]),key)
    return list(by),a[list(by.values())].copy(),[v[i] for i in by.values()]


def local(center,word,p,n,limit=2):
    # H sends E3 names to this role's normalized names after its first
    # change. The earlier words are unchanged. A negative name is free
    # but must be outside the named core; it cannot coincide with another
    # name in the same row.
    tails = center[p+1:10]
    if any((v if v<n else -1)!=x for v,x in zip(tails,word[p+1:10])):
        return None
    blocked = set(tails)
    def visit(arr,ops):
        for j in range(p+1):
            x = arr[j]
            target = word[j]
            if j==p:
                if x!=target:
                    continue
                choices = ID
            elif target>=0:
                if x==target:
                    continue
                choices = (target,)
            else:
                if x>=n and x not in blocked:
                    continue
                choices = range(n,83)
            if len(ops)>=limit:
                return None
            for y in choices:
                if x==y or (j<p and y in blocked):
                    continue
                t = (x,y)
                ans = visit(tuple(moved(v,t) for v in arr),ops+(t,))
                if ans is not None:
                    return ans
            return None
        return ops
    return visit(center[:p+1],())


def solve(rows,patterns,f):
    n = len(set(rows[0][11:]))
    opts = [row_choices(row) for row in rows]
    cache = {}
    for j,(r,s) in enumerate(EDGES):
        a,b = opts[r][1],opts[s][1]
        z = np.zeros((len(a),len(b)),np.uint32)
        masks = {p[j] for p in patterns}
        f(a.ctypes.data,len(a),b.ctypes.data,len(b),sum(1<<m for m in masks),z.ctypes.data,1)
        for mask in masks:
            cache[r,s,mask] = ((z>>mask)&1).astype(bool)
    centers = [tuple(x if x>=0 else n+i for i,x in enumerate(q)) for q in opts[0][0]]
    allow = {}
    for (r,s,m),mat in cache.items():
        if r!=0:
            continue
        p = 5+(m&15).bit_length()
        for i,k in zip(*np.nonzero(mat)):
            action = local(centers[i],opts[s][0][k],p,n)
            if action is None:
                mat[i,k] = False
            else:
                allow[s,m,i,k] = action
    def tuples(pattern):
        a,b,c,d,e,g = [cache[i,j,m] for (i,j),m in zip(EDGES,pattern)]
        for i in np.flatnonzero(a.any(1)&b.any(1)&c.any(1)):
            for j in np.flatnonzero(a[i]):
                for k in np.flatnonzero(b[i]&d[j]):
                    for t in np.flatnonzero(c[i]&e[j]&g[k]):
                        yield (i,j,k,t)
    successes = {}
    for p in patterns:
        choice = next(tuples(p),None)
        if choice is not None:
            successes[p] = choice
    return successes,tuples,centers,opts,allow


def candidates():
    masks = json.loads((OUT/'masks.json').read_text())['allowed5']
    rows = extract(L.EYES,WINDOW,39)
    pats = sorted(p for p in independent(masks) if all(m.bit_count()==2 for m in p[:3]) and
            all(direct(rows[i],rows[j],tuple(u+6 for u in range(5) if z>>u&1)) for z,(i,j) in zip(p,EDGES)))
    global long_options
    solver,f = expanded()
    long_options = solver.__globals__['options']
    keep = solver(rows,pats,f,False)[0]
    assert len(keep)==14 and all(p[3]&16 for p in keep)
    return rows,sorted(keep),f


def controls():
    counts = Counter()
    for lang,act in CELLS:
        for i in range(10):
            case = Case(lang,act,i,f'{SEED}/complete')
            g = stream(*case.args,'changes')
            segs = [bytearray(case.template) for _ in range(4)]
            for s,x in zip(segs,g.sample(range(case.K-1),4)):
                s[10] = x
                s[11] = case.K-1
                s[:6] = bytes([case.K-1])+case.template[:5]
            for s,u in zip(segs[1:],g.sample(range(6,10),3)):
                s[u] = g.choice([x for x in range(case.K-1) if x!=s[u]])
            tx = insert(case.base,segs)
            ct = physical(tx,case.key)
            assert ct==model.encode(tx,case.key)
            rows = extract(ct,WINDOW,39)
            # Derive the actual names before the final exchanges and
            # compare to the wildcard constraints. Controls may repeat
            # a prefix glyph, unlike the eyes. Retain the distinct cases.
            S = [Counter(col).most_common(1)[0][0] for col in zip(*(f(ID) for f in case.key['U']))]
            decks = []
            for p,c in CORE:
                q = list(L.D)
                for x in tx[p][:c-2]:
                    q = case.key['U'][x](q)
                decks.append([q[k] for k in S])
            core = []
            q = list(ID)
            for x in segs[0][11:]:
                core.append(q[case.key['slots'][x]])
                q = case.key['U'][x](q)
            renaming = list(dict.fromkeys(core+list(ID)))
            n = len(set(core))
            labels = [tuple(renaming.index(q.index(x)) for x in r[:11]) for q,r in zip(decks,rows)]
            for j in range(1,4):
                if len(set(labels[j]))<11 or len(set(labels[0]))<11:
                    continue
                p = next(k for k in range(6,10) if segs[0][k]!=segs[j][k])
                word = tuple(x if x<n else -1 for x in labels[j])
                assert local(labels[0],word,p,n) is not None
                counts[lang+str(act)]+=1
    return counts


@lru_cache(None)
def shared(center,words,p,n):
    # A common first swap on the reference. Each differing letter gets
    # one remaining swap. Only a fixed output at p can collide with
    # another fixed alternative, as free names have ample spare choices.
    active = set(center[:p+1])
    moves = [()]+[(x,y) for x,y in combinations(ID,2) if x in active or y in active]
    for common in moves:
        start = tuple(moved(x,common) for x in center)
        valid = []
        for word in words:
            forced = None
            for j in range(p):
                x = start[j]
                if word[j]>=0:
                    if word[j]!=x:
                        forced = [(x,word[j])]
                        break
                elif x<n or x in center[p+1:10]:
                    forced = [(x,v) for v in range(n,83) if x!=v]
                    break
            if forced is None:
                z = word[p]
                forced = [()]+([(z,v) for v in ID if v!=z] if z>=0 else [])
            opts = {}
            for op in forced:
                if any((moved(start[j],op)!=word[j] if word[j]>=0 else
                     (moved(start[j],op)<n or moved(start[j],op) in center[p+1:10]))
                       for j in range(p)):
                    continue
                z = moved(word[p],op)
                if z!=start[p]:
                    opts.setdefault(z,op)
            if not opts:
                break
            valid.append(opts)
        if len(valid)==len(words):
            for response in product(*valid):
                fixed = [u for u in response if u>=0]
                if len(fixed)==len(set(fixed)):
                    return common,tuple(v[u] for v,u in zip(valid,response))


def make(rows,key,choice,centers,opts,allow):
    from extend825 import verify
    n = len(set(rows[0][11:]))
    center = centers[choice[0]]
    marks = (0,)+tuple((m&15).bit_length() for m in key[:3])
    ops = {}
    assignments = {}
    for p in set(marks[1:]):
        roles = [j for j in range(1,4) if marks[j]==p]
        if len(roles)==1:
            r = roles[0]
            a = allow[r,key[r-1],choice[0],choice[r]]
            first,second = a+((),)*(2-len(a))
            alts = {r:second}
        else:
            assert all(key[EDGES.index((u,v))]&(1<<(p-1)) for u,v in combinations(roles,2))
            words = tuple(opts[j][0][choice[j]] for j in roles)
            found = shared(center,words,p+5,n)
            if found is None:
                return False
            first,more = found
            alts = dict(zip(roles,more))
        ops[p+5] = first,alts
        assignments.update({r:(first,b) for r,b in alts.items()})
    spare = set(range(n,83))-set(center)
    for a,b in assignments.values():
        spare.difference_update(a,b)
    coords = [center]
    last = {center[10]}
    for r in range(1,4):
        word = opts[r][0][choice[r]]
        p = marks[r]+5
        first,second = assignments[r]
        y = [moved(moved(x,first),second) for x in center]
        values = y[:p]+[word[p]]+list(center[p+1:10])+[word[10]]
        for k in (p,10):
            if values[k]<0:
                values[k] = min(spare)
                spare.remove(values[k])
        assert all((x if x<n else -1)==z for x,z in zip(values,word))
        assert len(set(values))==11 and values[p]!=y[p] and values[10] not in last
        last.add(values[10])
        coords.append(values)
    steps = [[()]*4 for _ in range(39)]
    end = []
    maps = []
    for r,row in enumerate(rows):
        variant,code = opts[r][2][choice[r]]
        ids = list(dict.fromkeys(row[11:]))
        m = dict(zip(row[:11],coords[r]))
        if code<0:
            k = -1-code
            x = m.get(ids[k],next(v for v in range(n,83) if v not in coords[r]))
            assert x>=n
            op = k,x
        elif code:
            op = tuple(i for i,v in enumerate(variant) if v!=ids[i])
            assert len(op)==2
        else:
            op = ()
        steps[10][r] = op
        for j,x in enumerate(ids):
            z = moved(j,op)
            assert m.setdefault(x,z)==z
        assert len(m)==len(set(m.values()))
        m.update(zip(sorted(set(ID)-m.keys()),sorted(set(ID)-set(m.values()))))
        maps.append([m[x] for x in ID])
        end.append([moved(m[x],op) for x in ID])
    h = list(ID)
    for p,(first,alts) in sorted(ops.items(),reverse=True):
        for k in range(4):
            t = tuple(h[x] for x in alts.get(k,first))
            steps[p][k] = t
            maps[k] = [moved(x,t) for x in maps[k]]
        h = [h[moved(x,first)] for x in ID]
    verify(rows,maps,steps,(0,)*4,marks)
    # Independent forward relabelling via lists of physical cards.
    cards = [[m.index(x) for x in ID] for m in maps]
    partial = []
    for j,col in enumerate(zip(*rows)):
        classes = [c.index(x) for x,c in zip(col,cards)]
        if 6<=j<=10:
            partial.append(classes)
        for t,c in zip(steps[j],cards):
            if t:
                u,v = t
                c[u],c[v] = c[v],c[u]
    assert signature(list(zip(*partial)))==key
    assert all([c.index(x) for x in ID]==m for c,m in zip(cards,end))
    return True


def run():
    t = Timer()
    chk = controls()
    rows,pats,f = candidates()
    successes,tuples,centers,opts,allow = solve(rows,pats,f)
    full = []
    for p,choice in sorted(successes.items()):
        for q in tuples(p):
            if make(rows,p,q,centers,opts,allow):
                full.append(p)
                break
    words = {}
    for lang in ('EN','FI'):
        b = book(lang)
        roots,choices,_ = pools(b)
        freq = Counter()
        for i in roots.ids:
            for alts in permutations(choices[i][2].ids,3):
                freq[signature([b.lex.labels[x] for x in (i,*alts)])]+=1
        words[lang] = dict(patterns=sum(bool(freq[p]) for p in full),types=sum(freq[p] for p in full))
    data = dict(controls=chk,retained=len(successes),distinct=sum(len(set(p[:3]))==3 for p in full),constructed=len(full),words=words,
                profiles=[len(v[0]) for v in opts],timing=t.end())
    save('complete',data)
    print(data)


if __name__=='__main__':
    resource.setrlimit(resource.RLIMIT_CPU,(270,280))
    run()
