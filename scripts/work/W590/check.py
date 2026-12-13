"""Reproduce the two primary null tables and perform Follow-up 1."""
from collections import Counter
import csv, subprocess
from trial import *


def fixed():
    atlas = json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
    names = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
    mask = {k:set() for k in names}
    assert len(atlas['rows'])==18
    for row in atlas['rows']:
        for k,span in zip(row['bodies'],row['coordinates']):
            mask[k].update(range(*span))
    assert {k:len(v) for k,v in mask.items()}==atlas['overlap']['unique_endpoint_coverage']
    return [[j for j in range(23,n) if j+1 not in mask[k]] for k,n in zip(names,SIZES)]


def constrained(wires,free,i):
    g = rng('N',i)
    out = []
    for w,pos in zip(wires,free):
        rest = [w[j] for j in pos]
        while True:
            x = list(w)
            g.shuffle(rest)
            for j,v in zip(pos,rest):
                x[j] = v
            if legal(x):
                assert sorted(x)==sorted(w)
                out.append(bytes(x))
                break
    return out


def main():
    start = time.perf_counter()
    with open('data/derived/trigrams.csv') as f:
        rows = list(csv.DictReader(f))
    panels = [[int(r['digits_base5'],5) for r in rows if r['message']==k]
              for k in dict.fromkeys(r['message'] for r in rows)]
    wires = [bytes(w[2:]) for w in panels]
    assert all(w[1]==66 for w in panels) and wires==list(map(bytes,load()[2]))
    obs = json.loads((OUT/'trial.json').read_text())['E']
    free = fixed()
    packets = [(PAIR,wires)]+[(PAIR,shuffle(wires,'N1',i)) for i in range(199)]
    packets.extend((axes('axes',i),wires) for i in range(199))
    packets.extend((PAIR,constrained(wires,free,i)) for i in range(999))
    def line(w):
        return ' '.join(map(str,b''.join(w)))
    data = [line(wires)] + [' '.join((*pair,line(w))) for pair,w in packets]
    output = subprocess.check_output([ROOT/'exact'],input='\n'.join(data),text=True)
    key,*lines = output.splitlines()
    top_pair = tuple(key.split())
    hist,*tab = [list(map(int,l.split())) for l in lines]
    v = scores(wires,top_pair)
    assert max(v)==max(i for i,k in enumerate(hist) if k)
    show(wires,top_pair,v.index(max(v)),'exact')
    assert sum(hist)==720*360 and len(tab)==len(packets)
    assert tab[:399]==[obs['scores']]+obs['N1']['table']+obs['axes']['table']
    for (pair,w),s in zip(packets,tab):
        assert scores(w,pair)==s
    n = tab[399:]
    top = min(range(999),key=lambda i:(-max(n[i]),str(i)))
    j = n[top].index(max(n[top]))
    show(packets[top+399][1],PAIR,j,'N'+str(top))
    result = dict(exact_top=top_pair,exact={i:k for i,k in enumerate(hist) if k},exact_ge=sum(hist[max(tab[0]):]),
                  N=dict(free=list(map(len,free)),hist=Counter(map(max,n)),top=top,arm=j,
                         numerator=1+sum(max(s)>=max(tab[0]) for s in n)),
                  seconds=time.perf_counter()-start)
    print(result)
    (OUT/'check.json').write_text(json.dumps(result,indent=1)+'\n')


if __name__=='__main__':
    main()
