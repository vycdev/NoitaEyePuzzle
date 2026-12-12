"""Count all two-cell erasure sets on forward unrestricted windows."""
import json
import itertools as it
import time
import sys
import recount
from sensitivity import Join, valid
from screen import data, forms, WORDS, OUT


def cases(ws):
    cells = [(i,j) for i,w in enumerate(ws) for j in range(len(w))]
    for a,b in it.combinations(cells,2):
        test = list(ws)
        for i,j in (a,b):
            test[i] = test[i][:j]+'?'+test[i][j+1:]
        yield ' '.join(test),test


def run(method):
    start = time.monotonic()
    report = {}
    if method=='csv':
        recount.wire = recount.read()
    else:
        join = Join(data())
    for orig in forms(WORDS):
        counts = {}
        first = None
        for key,ws in cases(orig):
            if method=='csv':
                counts[key] = recount.recount([w.replace('?','.') for w in ws],True)['++++++']
            else:
                masks = []
                for w in ws:
                    rows = join.domain(w)[0]
                    masks.append(sum(1<<j for j,r in enumerate(rows) if r[2]=='+'))
                n = 0
                for rows in join.search(ws,initial=masks):
                    if not n:
                        assert valid(''.join(ws),sum((r[3] for r in rows),()))
                        assert len(set(r[0] for r in rows))==6
                    if first is None:
                        first = key,[r[:3] for r in rows]
                    n+=1
                counts[key] = n
            if len(counts)%50==0:
                print(orig[4],len(counts),sum(counts.values()),time.monotonic()-start,flush=True)
        report[orig[4]] = dict(counts=counts,first=first)
        print(orig[4],len(counts),sum(x>0 for x in counts.values()),sum(counts.values()),first)
    report['elapsed'] = time.monotonic()-start
    print(report['elapsed'])
    if method=='csv':
        reference = json.loads((OUT/'two.json').read_text())
        for form in ('AL','ALl'):
            assert report[form]['counts']==reference[form]['counts']
            key,rows = reference[form]['first']
            recount.verify(key.replace('?','.').split(),rows)
    else:
        (OUT/'two.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    run(sys.argv[1])
