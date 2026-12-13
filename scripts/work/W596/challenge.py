"""Finite local-preserving perturbations on positive joint plants."""
import itertools,time,json
from collections import Counter
from screen import inputs,menu,OUT,plants,pairs_ok,legal
from power import masks,score


def edits(b,base,h):
    allowed=sorted(set(b)-set(b[:h]))
    for c in allowed:
        for v in sorted(set(range(83))-set(base.values())):
            yield 'replace',{c:v}
    for c,d in itertools.combinations(allowed,2):
        yield 'swap',{c:base[d],d:base[c]}


def main():
    start=time.monotonic()
    packets=[]
    plants(inputs(),packets)
    rows=[]
    total=Counter()
    arms=list(menu())
    for z,(xs,(key,at,_)) in enumerate(zip(packets,json.loads((OUT/'screen.json').read_text())['plants'])):
        p,i,q,j=at
        k,a,b,h=arms[z%4]
        assert k==key
        x=xs[p][i:i+len(a)]
        first=dict(zip(a,x))
        base=dict(zip(b,xs[q][j:j+len(b)]))
        hist=Counter()
        for kind,change in edits(b,base,h):
            new=base|change
            u=tuple(new[c] for c in b)
            ys=xs.copy()
            ys[q]=xs[q][:j]+u+xs[q][j+len(b):]
            if not legal(ys[q]) or len(set(itertools.chain(*ys)))!=83:
                hist[kind+'_excluded']+=1
                continue
            assert ys[p][i:i+len(a)]==x and pairs_ok(a,x) and pairs_ok(b,u)
            train=pairs_ok(a+b[h:-7],x+u[h:-7])
            full=pairs_ok(a+b[h:],x+u[h:])
            def permitted(t):
                return all(first[c]==new[c] if c in first else new[c] not in first.values() for c in t)
            assert train==permitted(b[:-7]) and full==permitted(b)
            hits=score(ys,masks(ys),arms)
            assert ([k,*at] in hits)==full
            if len(hits)>int(full):
                hist['other_coordinates']+=len(hits)-int(full)
                if not full:
                    hist['rescues']+=1
            label='legal' if full else 'extension' if train else 'training'
            hist[kind+'_'+label]+=1
        rows.append(hist)
        total.update(hist)
    out=dict(rows=rows,totals=total,elapsed=time.monotonic()-start)
    print(total,out['elapsed'])
    (OUT/'challenge.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
