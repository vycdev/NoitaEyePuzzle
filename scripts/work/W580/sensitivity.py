from collections import Counter
import itertools as it
import time, json
from test import OUT, inputs, evaluate, scores, maxima, MODES, rng, frame
from trim import inverse

def raw_replay(raw,grid):
    # DP over panels, occupied raw values and joint hit counts.
    state=Counter({(0,(0,)*8):1})
    for j in range(9):
        nxt=Counter()
        for (used,hits),n in state.items():
            for i,v in enumerate(raw):
                if used>>i&1: continue
                tally=tuple(h+(v in row[j]) for h,row in zip(hits,grid))
                nxt[used|1<<i,tally]+=n
        state=nxt
    out=Counter()
    for (used,hits),n in state.items():
        assert used==511
        out[max(hits)]+=n
    return out

def main():
    start=time.perf_counter()
    bodies,raw,_=inputs()
    eye=json.loads((OUT/'eye.json').read_text())
    null=[]
    for i in range(999):
        r=rng('chart',i)
        symbols=[v for v in range(1,84) if v!=67]
        r.shuffle(symbols)
        symbols.insert(66,67)
        mapping=bytes([0]+symbols+list(range(84,256)))
        packet=[b.translate(mapping) for b in bodies]
        grid=evaluate(packet,raw)
        assert grid==[[inverse(frame(b,m),84*m[2]) for b in packet] for m in MODES]
        null.append(maxima(scores(grid,raw)))
    p=[(1+sum(y>=x for y in col))/1000 for x,col in zip(eye['observed'],zip(*null))]
    print(p,flush=True)
    grid=eye['gaps']
    exact=Counter(maxima(scores(grid,t))[1] for t in it.permutations(raw))
    assert exact==raw_replay(raw,grid)
    print(exact)
    report=dict(seconds=time.perf_counter()-start,chart=null,tails=p,exact=exact)
    (OUT/'sensitivity.json').write_text(json.dumps(report))
    print(report['seconds'])

if __name__=='__main__': main()
