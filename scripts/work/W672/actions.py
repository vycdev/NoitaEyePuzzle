"""F: fixed banks generated on the two sides of the deal."""
from collections import Counter, defaultdict
from itertools import product
from time import perf_counter

import class_xgak
from literal import S,A,M,PM,I,EN,FI,HEAD,inv,data,GEN,PANELS,digest,save,ranks,display
from replay import draws,shuffle
from reserved import initial

PAD = bytes(range(83,256))
ALPHAS = (HEAD[:26]+" ",HEAD)


def rng_pair(offset):
    st = S*pow(A,offset,M)%M
    if offset < 0:
        assert st*pow(A,-offset,M)%M == S
    return PM(st),draws(S,offset)


def block(offset, count):
    r, alt = rng_pair(offset)
    result = []
    for _ in range(count):
        q = r.shuffle()
        assert q == shuffle(alt,I)
        result.append(q)
    return result


def perturb(offset,size):
    r, alt = rng_pair(offset)
    result = []
    for _ in range(size):
        bit = r.draw(1)
        x = r.draw()
        y = r.draw(81)
        y += (y>=x)
        assert bit == alt(2) and x == alt(83) and y == (I[:x]+I[x+1:])[alt(82)]
        result.append((bit,x,y))
    return result


def bases(d,readers,q):
    outside = [i for i in q if i not in readers]
    targets = outside[:len(readers)]
    chosen = dict(zip(readers,targets))
    others = iter([i for i in q if i not in targets])
    legal = [chosen[i] if i in chosen else next(others) for i in I]
    order = [v for pair in zip(readers,targets) for v in pair]+outside[len(targets):]
    ring = [None]*83
    for a,b in zip(order,order[1:]+order[:1]):
        ring[a] = b
    for g in (legal,ring):
        assert sorted(g) == I and set(g[r] for r in readers).isdisjoint(readers)
    return dict(next=q,prev=inv(q),d=d,p=inv(d),legal=legal,ring=ring)


def repair(rows, readers):
    h = next(i for i in I if i not in readers)
    result = []
    for row,r in zip(rows,readers):
        q = list(row)
        j = q.index(r)
        if j in readers:
            q[j],q[h] = q[h],q[j]
        assert q.index(r) not in readers
        result.append(q)
    return result


def banks(n,d,size,before):
    sites,q = block(-164 if before else n,2)
    activity = perturb(-164-3*size if before else n+164,size)
    independent = block(-82*size if before else n,size)
    readers = dict(zero=I[:size],one=I[1:size+1],spread=[1+81*i//(size-1) for i in range(size)],
                   d=d[:size],p=inv(d)[:size],random=sites[:size])
    for label,read in readers.items():
        for name,g in bases(d,read,q).items():
            for kind in ("none","half-pre","half-post","full-pre","full-post"):
                qs = []
                for bit,x,y in activity:
                    row = list(g)
                    if kind.startswith("full") or kind.startswith("half") and bit:
                        a,b = (row.index(x),row.index(y)) if kind.endswith("pre") else (x,y)
                        row[a],row[b] = row[b],row[a]
                    qs.append(row)
                for fix in (False,True):
                    yield (label,name,kind,fix),read,(repair(qs,read) if fix else qs)
        for orient,qs in [("forward",independent),("reverse",[inv(row) for row in independent])]:
            for fix in (False,True):
                yield (label,"independent",orient,fix),read,(repair(qs,read) if fix else qs)


def check(line,d,read,rows,table,alpha):
    # The reference physical deck indexes by letter. The inverse deck
    # table indexes by the old position of each observed symbol.
    cards = d
    pos = bytes(inv(d))
    path = []
    for card in line:
        x = pos[card]
        hits = [a for a,r in enumerate(read) if cards[r] == card]
        if x not in table:
            assert not hits
            break
        a,perm = table[x]
        assert hits == [a]
        path.append(a)
        pos = pos.translate(perm)
        cards = [cards[j] for j in rows[a]]
        assert cards[read[a]] == pos.index(read[a])
    if len(path) == len(line):
        key = make(d,read,rows)
        t = display(path,alpha)
        assert class_xgak.encode(key,ranks(t,alpha)) == line
        assert class_xgak.decode(key,line) == path
        return len(path),t
    return len(path),None


def make(d,read,rows):
    return dict(deck=d,read=read,shuffles=rows,classes=list(range(len(rows))))


def compile_table(read,rows):
    return {r:(a,bytes(inv(row))+PAD) for a,(r,row) in enumerate(zip(read,rows))}


def controls():
    tested = 0
    for alpha,text in zip(ALPHAS,(EN,FI)):
        d = list(initial(82)[0])
        for spec,read,rows in banks(82,d,len(alpha),False):
            if spec[0] != "random":
                continue
            key = make(d,read,rows)
            xs = ranks(alpha+text,alpha)
            wire = class_xgak.encode(key,xs)
            tab = compile_table(read,rows)
            assert check(wire,d,read,rows,tab,alpha) == (len(wire),alpha+text)
            bad = [d[next(i for i in I if i not in read)]]
            assert check(bad,d,read,rows,tab,alpha) == (0,None)
            tested += 1
    return tested


def main():
    before = perf_counter()
    plants = controls()
    print("plants",plants,flush=True)
    wires = data()
    hist = defaultdict(Counter)
    count = legal = pair_checks = 0
    seen = set()
    top = {}
    outputs = []
    path = GEN/"actions.tsv"
    GEN.mkdir(exist_ok=True,parents=True)
    with path.open("w") as f:
        print("n","alphabet","side","read","base","kind","repair","start",*PANELS,sep="\t",file=f)
        for n,alpha,side in product((9,82),ALPHAS,("before","after")):
            d = list(initial(n)[0])
            for spec,read,rows in banks(n,d,len(alpha),side=="before"):
                tab = compile_table(read,rows)
                settings = (n,len(alpha),side,*spec)
                seen.add((n,len(alpha),bytes(read),b"".join(map(bytes,rows))))
                if spec[-1]:
                    assert not class_xgak.forbidden_pairs(make(d,read,rows))
                    legal += 1
                    pair_checks += len(alpha)**2
                for start in (1,2,16):
                    depths = []
                    for panel,wire in zip(PANELS,wires):
                        k,text = check(wire[start:],d,read,rows,tab,alpha)
                        depths.append(k)
                        name = spec[1]
                        hist[name][k] += 1
                        if k>top.get(name,[-1])[0]:
                            top[name] = [k,settings,start,panel]
                        if text is not None:
                            outputs.append((settings,start,panel,text))
                            print(outputs[-1])
                    print(*settings,start,*depths,sep="\t",file=f)
                    count += 1
    assert count == 2*2*2*6*64*3
    info = dict(settings=count,panels=9*count,unique_banks=len(seen),repaired=legal,
                plants_and_corruptions=plants,pair_checks=pair_checks,histograms=hist,top=top,
                complete=outputs,file=digest(path),seconds=round(perf_counter()-before,5))
    save("actions.json",info)
    print(count,len(seen),legal,pair_checks,len(outputs),info["seconds"],top)


if __name__ == "__main__":
    main()
