"""One-sided Euler support checks. Each witness is an edge trail, never a cipher key."""
from screen import load, Random, save, Counter, perf_counter, edges, paircheck, MENU
from power import hits


def complete(arcs,u):
    work = {v:list(bag.elements()) for v,bag in arcs.items()}
    path = [u]
    out = []
    while path:
        top = path[-1]
        if work.get(top):
            path.append(work[top].pop())
        else:
            out.append(path.pop())
    return out[::-1]


def search(word,target,skip=0,cap=2000000):
    # Work in the direction in which the matched endpoint comes first.
    arcs = {u:Counter() for u in word}
    for a,b in edges(word):
        arcs[a][b]+=1
    image,inv = {},{}
    nodes = 0
    prefix = []
    size = skip+len(target)

    def visit(u):
        nonlocal nodes
        nodes+=1
        if nodes>cap:
            raise TimeoutError
        pos = len(prefix)-skip
        fresh = False
        if pos>=0:
            x = target[pos]
            if x in image:
                if image[x]!=u:
                    return
            elif u in inv:
                return
            else:
                image[x],inv[u],fresh = u,x,True
        prefix.append(u)
        if len(prefix)==size:
            out = prefix[:-1]+complete(arcs,u)
            if len(out)==len(word):
                assert out[-1]==word[-1] and Counter(edges(out))==Counter(edges(word))
                assert paircheck(out[skip:size],target)>=0
                return out
        else:
            bag = arcs[u]
            if pos+1>=0 and target[pos+1] in image:
                choices = (image[target[pos+1]],)
            else:
                choices = bag
            for v in choices:
                if bag[v]:
                    bag[v]-=1
                    found = visit(v)
                    bag[v]+=1
                    if found:
                        return found
        prefix.pop()
        if fresh:
            del image[x],inv[u]
    try:
        witness = visit(word[0])
    except TimeoutError:
        return 'UNKNOWN',nodes,None
    return ('YES' if witness else 'NO'),nodes,witness


def tiny():
    rng = Random(46012)
    cases = 0
    for _ in range(60):
        x = [rng.randrange(4)]
        for k in range(9):
            x.append(rng.choice([a for a in range(4) if a!=x[-1]]))
        paths = []
        def walk(v,left):
            if not left:
                paths.append(v)
            for e in set(left):
                if e[0]==v[-1]:
                    remain = left.copy()
                    remain.remove(e)
                    walk(v+[e[1]],remain)
        walk(x[:1],list(edges(x)))
        for s in (0,2):
            for y in (x[s:s+7],rng.choice(paths)[s:s+7],[rng.randrange(4) for _ in range(7)]):
                truth = any(paircheck(v[s:s+7],y)>=0 for v in paths)
                assert search(x,y,s)[0]==('YES' if truth else 'NO')
                cases+=1
    return cases


def main():
    start = perf_counter()
    tests = tiny()
    packet = load()
    rows = []
    for i,j,w,s,t in MENU:
        if t or j!=i+1:
            continue
        x,y = packet[i],packet[j]
        for direction in ('donor','target'):
            target = y[s:s+w][::-1] if direction=='donor' else x[-w:]
            if hits(target[::-1] if direction=='donor' else target)<4:
                continue
            word = x[::-1] if direction=='donor' else y
            skip = 0 if direction=='donor' else s
            status,n,v = search(word,target,skip)
            row = dict(i=i,j=j,w=w,s=s,direction=direction,status=status,nodes=n)
            if v:
                row['witness'] = v[::-1] if direction=='donor' else v
            if direction=='donor' and status=='YES':
                status2,n2,v2 = search(x[23:][::-1],target)
                row.update(pinned=status2,pinned_nodes=n2)
                if v2:
                    row['pinned_witness'] = x[:23]+v2[::-1]
            rows.append(row)
    report = dict(tiny=tests,rows=rows,seconds=perf_counter()-start)
    save('support.json',report)
    print(Counter((r['direction'],r['i'],r['status'],r.get('pinned')) for r in rows),
          sum(r['nodes'] for r in rows),report['seconds'])


if __name__=='__main__':
    main()
