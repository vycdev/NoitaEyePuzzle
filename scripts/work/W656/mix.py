"""Partial inverse closure among order-three moves."""
from time import process_time as cpu
from pack import rng, save, verify, rows, search
from inverse import pack
from minimum import load


def select(arcs,r,s,rand,strip=False):
    # Decide which undirected adjacencies to leave to single directed rows.
    a = [{y for x,y in arcs if x==v} for v in range(83)]
    b = [{x for x,y in arcs if y==v} for v in range(83)]
    und = [a[i]|b[i] for i in range(83)]
    out = [0]*83
    inc = [0]*83
    def move(x,y):
        und[x].remove(y)
        und[y].remove(x)
        if y in a[x]:
            out[x]+=1
            inc[y]+=1
        if x in a[y]:
            out[y]+=1
            inc[x]+=1
    def loss(x,y):
        if ((x,y) in arcs and (out[x]==s or inc[y]==s)
            or (y,x) in arcs and (out[y]==s or inc[x]==s)):
            return None
        return (int((x,y) in arcs and (y,x) in arcs),
                -max(0,len(und[y])-2*r),out[y] if (y,x) in arcs else inc[y],rand.random())
    while True:
        x = max(range(83),key=lambda x:len(und[x]))
        if len(und[x])<=2*r:
            break
        options = [(v,y) for y in sorted(und[x]) if (v:=loss(x,y)) is not None]
        if not options:
            return
        move(x,min(options)[1])
    # Spread spare work to relieve dense reciprocal rows.
    targets = [i for i in range(83) if len(und[i])>=max(2*r-1,2)]
    rand.shuffle(targets)
    for x in targets:
        options = [(v,y) for y in sorted(und[x]) if (v:=loss(x,y)) is not None]
        if options:
            move(x,min(options)[1])
    if strip:
        order = [(x,y) for x in range(83) for y in sorted(und[x]) if x<y]
        for x,y in sorted(order,key=lambda p:(int(p in arcs and p[::-1] in arcs),rand.random())):
            if loss(x,y) is not None:
                move(x,y)
    return {(x,y) for x,g in enumerate(und) for y in g if x<y}


def stars():
    for k in range(19,33):
        r,s = k-16,32-k
        triples = [[(0,2*i+1,2*i+2)] for i in range(16)]
        p = rows(triples,83,True)
        p += [[row.index(i) for i in range(83)] for row in p[:r]]
        edges = {(x,y) for row in p for x,y in enumerate(row) if 0 in (x,y)}
        assert len({x+y for x,y in edges})==32==2*(r+s)
        verify(p,edges,83,k,True)
        assert len({x+y for x,y in edges|{(0,33)}})>2*(k-r)


def main(strip=False):
    stars()
    arcs = {(x,y) for b in load() for x,y in zip(b,b[1:])}
    for k in range(19,32):
        r,s = k-16,32-k
        start = cpu()
        fails = [0]*3
        for i in range(6 if strip else 256):
            rand = rng('mix'+str(k),i)
            if cpu()-start>880:
                break
            edges = select(arcs,r,s,rand,strip)
            if not edges:
                fails[0]+=1
                continue
            und = pack(edges,83,r,rand)
            if not und:
                fails[1]+=1
                continue
            paired = rows(und,83,True)
            rest = arcs-{(x,y) for row in paired for u,v in enumerate(row) for x,y in ((u,v),(v,u))}
            single = search(rest,83,s,start+900,True,rand)
            if single is None:
                fails[2]+=1
                continue
            p = paired+[[row.index(i) for i in range(83)] for row in paired]+rows(single,83,True)
            verify(p,arcs,83,k,True)
            save(('strip' if strip else 'mix')+str(k),dict(bank=p,fails=fails,cpu=cpu()-start))
            break
        print(k,fails,cpu()-start,flush=True)


if __name__=='__main__':
    main()
