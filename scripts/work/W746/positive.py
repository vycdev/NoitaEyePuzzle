"""Synthetic-only existence tests. No table supplied to the solver."""
from random import Random
from time import process_time, monotonic
import difference as D
import traces as T
from main import palette


def packet(rng,conf,lang,C):
    book = T.book(lang)
    alpha = T.L.keyed(rng.choice(T.WORDS),lang)
    B,g0,F,_,_ = T.material(conf,max(T.LENGTHS)-conf[1])
    h = [rng.randrange(82) for _ in B]
    while True:
        k = [rng.randrange(82) for _ in F]
        if all(k[d:]!=k[:-d] for d in range(1,len(k))):
            break
    wires = []
    for p,n in enumerate(T.LENGTHS):
        w = [T.L.C0[p],66,5][:conf[1]]
        prev = g0
        pos = rng.randrange(len(book)-n)
        for t,x in enumerate(book[pos:pos+n-conf[1]]):
            z = (C[alpha.index(x)]+h[prev]+k[t])%82
            deck = B.copy()
            deck.remove(prev)
            prev = deck[int(F[t,z])]
            w.append(prev)
        wires.append(w)
    return wires


def check(conf,wires,col,end):
    ev,back = T.trace(conf,wires)
    edges = T.constraints(ev,conf[1],col,'free')
    rev = T.reverse_constraints(back,conf[1],col,'free')
    m = 41 if all((x+41)%82 in col for x in col) else 82
    if m==41:
        assert all(v>>41==(v&((1<<41)-1)) for v in edges.values())
        edges = {e:v>>41 for e,v in edges.items()}
        rev = {e:{x%41 for x in v} for e,v in rev.items()}
    result,sol = D.decide(m,edges,rev,seconds=end-process_time())
    if sol is not None:
        T.replay(conf,wires,sol,col,'free')
    return result


def main():
    begin,wall = process_time(),monotonic()
    rng = Random(746)
    reports = {}
    for i in range(8):
        conf = (list(T.STARTS)[i%3],(1,3)[i//4],i%2)
        lang,rule = T.CELLS[(i%4 + i//4)%4]
        name = '/'.join((T.label(conf),lang,rule))
        col = palette(lang,rule)
        start = process_time()
        wires = packet(rng,conf,lang,col)
        other = (*conf[:2],1-conf[2])
        wrong = check(other,wires,col,start+59)
        right = check(conf,wires,col,start+59)
        assert right['status'] in ('SAT','UNKNOWN')
        reports[name] = dict(right=right,wrong=wrong,cpu=process_time()-start)
        print(name,reports[name],flush=True)
    T.save('positive',dict(cells=reports,cpu=process_time()-begin,wall=monotonic()-wall))


if __name__=='__main__':
    main()
