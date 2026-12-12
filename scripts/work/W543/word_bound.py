"""Upper certificate on the best received score under arbitrary token order."""
from screen import *
from extrema import fixed, SCALE
import recount543 as replay
from functools import lru_cache


def assignment(mat):
    # Minimize -weight with shortest augmenting paths. 0 is a spare column.
    n = len(mat)
    u,v,p = [[0]*(n+1) for _ in range(3)]
    for i in range(1,n+1):
        p[0] = i
        j = 0
        used = set()
        d = [10**30]*(n+1)
        prev = [0]*(n+1)
        while p[j]:
            used.add(j)
            r = p[j]
            z = 0
            for k in range(1,n+1):
                if k in used:
                    continue
                x = -mat[r-1][k-1]-u[r]-v[k]
                if x<d[k]:
                    d[k],prev[k] = x,j
                if d[k]<d[z]:
                    z = k
            delta = d[z]
            for k in range(n+1):
                if k in used:
                    u[p[k]] += delta
                    v[k] -= delta
                elif k:
                    d[k] -= delta
            j = z
        while j:
            p[j] = p[prev[j]]
            j = prev[j]
    assert sorted(p[1:])==list(range(1,n+1))
    value = sum(mat[p[k]-1][k-1] for k in range(1,n+1))
    # Verify a dual feasible for every edge, with the same objective.
    assert -sum(u[1:])-sum(v[1:])==value
    assert all(-u[i]-v[k]>=x for i,row in enumerate(mat,1) for k,x in enumerate(row,1))
    return value


def histories(tokens):
    # suffix sets for histories ending with token i, allowing repeated indices.
    ends = {x[-1:] for x in tokens}
    pairs = {x[-2:] for x in tokens if len(x)>=2}
    pairs.update(a+x for x in tokens if len(x)==1 for a in ends)
    return [({x[-3:]} if len(x)>=3 else
             {x}|{a+x for a in ends} if len(x)==2 else
             {x}|{a+x for a in ends|pairs}) for x in tokens]


def make_bound(book,j):
    cost = fixed(book,PALETTES[j])

    @lru_cache(maxsize=300000)
    def val(s):
        return sum(cost(q) for q in quads(s))

    def bound(words):
        tokens = list(map(ranks,words))
        fixed_part = sum(map(val,tokens))
        heads = [x[:3] for x in tokens]
        hist = histories(tokens)
        # One column per successor plus a dummy end. Dummy predecessor = start.
        mat = [[max(val(c+h) for c in ctx) if i!=k else -10**20
                for k,h in enumerate(heads)]+[0] for i,ctx in enumerate(hist)]
        mat.append([0]*len(heads)+[-10**20])
        return (fixed_part+assignment(mat))/(1000*SCALE)
    return bound


def main():
    start = time.monotonic()
    report = json.loads((OUT/"screen.json").read_text())
    rows = json.loads((OUT/"packets.json").read_text())
    out = {}
    for j,src in (LANG,LANG[::-1]):
        book = load(src)
        bound = make_bound(load(j),j)
        m = replay.Model(replay.parse(j),PALETTES[j])
        rng = seed("micro-"+j,0)
        exact = 0
        for _ in range(64):
            words = [rng.choice(["A","B","IT","S","KA","KOTI","EYE","THEN"])
                     for _ in range(6)]
            ceiling = bound(words)
            best = max(sum(m.series("".join(p)))/1000 for p in itertools.permutations(words))
            assert best<=ceiling+1e-10
            exact += abs(best-ceiling)<1e-10
        limits = []
        for i,row in enumerate(rows[src]["test"]):
            verse = book[row["r"]]
            total = sum(bound(verse.cut(x,n)) for x,n in zip(row["starts"],LENGTHS))
            assert total+1e-10>=max(row[j]["intact"],row[j]["words"])
            limits.append(total)
        rejected = sum(x+1e-10<report["threshold"][j] for x in limits)
        print(j,rejected,max(limits),exact,flush=True)
        out[j] = dict(bounds=limits,rejected=rejected,tiny_exact=exact)
    out["seconds"] = time.monotonic()-start
    write("word_bound.json",out)


if __name__=="__main__":
    main()
