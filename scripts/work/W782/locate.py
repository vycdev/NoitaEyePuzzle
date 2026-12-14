"""Finite two-passage source sensitivity. No returned letters or locations."""
import json
import math
import time
from shared import OUT, book, save, sd, validate_deal
from screen import Source, run_cell
from constraints import masks, bits
from power import cohort


def reset_tape(c, order, arm, xs, ys):
    M = masks(c)
    sizes = []
    for t in range(max(map(len,xs))):
        indices = range(31) if not t else (range(30) if arm=='F' else [c.tape[t]])
        opts = set(indices)
        for x,y in zip(xs,ys):
            if t < len(x):
                rows = list(bits(M[y[t]][x[t]]))
                opts &= set(rows) if t==0 else {(v-order[x[t-1]])%30 for v in rows if v!=30}
        direct = {v for v in indices if all(t>=len(x) or
                  c.Q[v if t==0 else (order[x[t-1]]+v)%30][c.C[x[t]]]==y[t]
                  for x,y in zip(xs,ys))}
        assert opts and opts==direct
        sizes.append(len(opts))
    return sizes[0],math.prod(sizes[1:])


def occurrences(src,x):
    i = src.text.find(x)
    pos = []
    while i>=0 and i<src.limit:
        pos.append(i)
        i = src.text.find(x,i+1)
    return pos


def main():
    validate_deal()
    start = time.process_time()
    src = Source(book())
    prior = json.loads((OUT/'power.json').read_text())['rows']
    rows = []
    timer = [0.,0.]
    for c,arm,rep,texts,order,first,k,wires,ys,alt in cohort():
        old = prior[len(rows)]
        assert (old['cid'],old['arm'],old['rep'])==(c.cid,arm,rep)
        assert alt is not None
        new_wires = [wires[0],sd.enc_sd(c.B,alt,c.frame,wires[1][:c.frame])]
        outcome = dict(cid=c.cid,arm=arm,rep=rep)
        for key,data,raw in [('plant',ys,wires),('swap',[ys[0],alt],new_wires)]:
            observed = {}
            def check(mode,ns,pairs):
                if ns[0]==22:
                    return
                x,y = [a[:n] for a,n in zip(texts,ns)]
                orig = [(i,j) for i in occurrences(src,x) for j in occurrences(src,y)]
                assert orig
                hits = set(pairs)
                assert len(hits)==len(pairs)
                found = all(a in hits for a in orig)
                assert found or all(a not in hits for a in orig)
                if key=='plant' and (mode=='F' or arm==mode):
                    assert found
                if key=='swap' and arm==mode:
                    assert found==(old['stages'][len(observed.get(mode,[]))]['status']=='ok')
                strings = {(src.text[i:i+ns[0]],src.text[j:j+ns[1]]) for i,j in pairs}
                assert ((x,y) in strings)==found
                observed.setdefault(mode,[]).append([len(pairs),len(strings),int(found)])
            run_cell(c,src,data,raw,timer,observer=check)
            outcome[key] = observed
        factors = []
        for ns in [(24,20),(40,40),(64,64)]:
            xs = [x[:n] for x,n in zip(texts,ns)]
            ypart = [y[:n] for y,n in zip(ys,ns)]
            factors.append(reset_tape(c,order,arm,xs,ypart))
        outcome['factors']=factors
        rows.append(outcome)
        if rep==15:
            print(c.cid,arm,time.process_time()-start,flush=True)
        assert time.process_time()-start < 1500
    assert len(rows)==len(prior)==384
    save('locate',dict(cpu=time.process_time()-start,timers=timer,rows=rows))


if __name__=='__main__':
    main()
