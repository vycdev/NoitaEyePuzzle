"""Selector-independent lower bounds on pool count."""
from common import *
from random import Random
import eyes


def solve(graphs,depth=12):
    payload=''.join(f'{len(ts)} {min(len(ts),depth)} {pack(ts)}\n' for ts in graphs)
    results=[]
    for mode in ('union','separation'):
        then=time.monotonic()
        text=command('graph',[mode],payload)
        elapsed=time.monotonic()-then
        rows=[list(map(int,r.split())) for r in text.splitlines()]
        assert len(rows)==len(graphs)
        results.append((elapsed,rows))
    a,b=results
    assert [r[1:] for r in a[1]]==[r[1:] for r in b[1]]
    summary=[dict(bounds=r[1:],peak=max(r[1:]),union_nodes=r[0],split_nodes=s[0]) for r,s in zip(a[1],b[1])]
    return [a[0],b[0]],summary


def brute(rows):
    n=len(rows)
    def neighbors(choice):
        c=set().union(*(set(rows[i]) for i in choice))
        return 1+sum(i not in choice and not c.isdisjoint(row) for i,row in enumerate(rows))
    return [min(map(neighbors,itertools.combinations(range(n),k))) for k in range(1,n+1)]


def tiny():
    graphs=[]
    for n in range(1,6):
        edges=list(itertools.combinations(range(n),2))
        for mask in range(1<<len(edges)):
            rows=[[i] for i in range(n)]
            for j,(a,b) in enumerate(edges):
                if mask>>j&1:
                    rows[a].append(n+j)
                    rows[b].append(n+j)
            graphs.append(rows)
    times,z=solve(graphs)
    for ts,res in zip(graphs,z):
        assert brute(ts)==res['bounds']
    # Exhaust binary event columns, 3 ranks, 4 clocks. Every clock
    # order is already represented by another tape in this enumeration.
    cases=[]
    loads=[]
    for tape0 in itertools.product(range(8),repeat=4):
        ts=[[t for t,v in enumerate(tape0) if v>>y&1] for y in range(3)]
        ts=[r for r in ts if r]
        if not ts:
            continue
        cases.append(ts)
        loads.append(max(sum(min(row)<=t<=max(row) for row in ts) for t in range(4)))
    times2,z=solve(cases)
    assert all(r['peak']<=cap for r,cap in zip(z,loads))
    return dict(graphs=len(graphs),tapes=len(cases),times=[times,times2])


def weighted(rng,circle,letters,body,rule,deck):
    from bisect import bisect_right
    n=len(letters)
    ranks=list(range(82))
    rng.shuffle(ranks)
    schedule=[rng.randrange(65536) for _ in range(max(LENS))]
    schedule[1]=schedule[0]
    pools={char:[ranks.pop()] for char in letters}
    for v in ranks:
        pools[rng.choice(letters[:-1])].append(v)
    tables={c:(group,sorted(rng.sample(range(1,65536),len(group)-1)),rng.randrange(65536) if circle else 0)
            for c,group in pools.items()}
    packet=[]
    wires=[]
    start=w.start_of(*rule)
    enc,arg=(w.enc_sd,start) if rule[0]=='SD' else (w.enc_machine,rule[1])
    for i,m in enumerate(LENS):
        length=m-start+1
        off=rng.randrange(len(body)-length+1)
        vals=[]
        for t,char in enumerate(body[off:off+length]):
            group,breaks,rot=tables[char]
            vals.append(group[bisect_right(breaks,(schedule[t]+rot)%65536)])
        packet.append(vals)
        wires.append(enc(deck,vals,arg,[deck[74+i],66,5][:start]))
    replay(deck,rule,packet,wires)
    return [x for x in clocks(packet) if x]


def plants():
    import controls
    rng=Random(732)
    graphs=[]
    caps=[]
    for letters,body in controls.books():
        for b,rule in RULES:
            for circle in (False,True):
                graphs.append(weighted(rng,circle,letters,body,rule,w.decks()[b]))
                caps.append(len(letters)*(1+circle))
    times,z=solve(graphs)
    assert all(r['peak']<=cap for r,cap in zip(z,caps))
    return dict(controls=len(graphs),maxima=[max(r['peak'] for r in z[i::2]) for i in range(2)],times=times)


def main():
    before=time.monotonic()
    t=tiny()
    p=plants()
    print(t,p,flush=True)
    info,traces,packets=eyes.inputs()
    assert info==json.loads((OUT/'named.json').read_text())['inputs']
    assert all(all(ts) for ts in traces.values())
    times,z=solve(list(traces.values()))
    results=dict(zip(traces,z))
    for k,r in results.items():
        print(k,r)
    save('graph.json',dict(tiny=t,plants=p,times=times,results=results,wall=time.monotonic()-before))


if __name__=='__main__':
    main()
