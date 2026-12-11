"""Replication with a second, adjacency-conditioned null."""
from functools import partial
from math import comb
from time import perf_counter
from collections import Counter
import json
from plants import OUT, generate, draw
from screen import trial, FREE, fit, evaluate


class Conditional:
    def __init__(self):
        self.tries = Counter()

    def __call__(self, rows, rng):
        for row,idx in zip(rows,FREE):
            part = [row[i] for i in idx]
            for t in range(1,10001):
                rng.shuffle(part)
                for i,x in zip(idx,part):
                    row[i] = x
                if all(x!=y for x,y in zip(row,row[1:])):
                    self.tries[t] += 1
                    break
            else:
                raise RuntimeError('UNKNOWN, rejection cap')


def run(seed, size, offset):
    sampler = partial(draw,randomized=seed!=459)
    meta,data = generate(seed,size,sampler)
    null = Conditional()
    records = {}
    for j,(name,panels) in enumerate(data.items()):
        rec = meta[name[:2]]['trials'][int(name[2:])]
        records[name] = {}
        for k,(arm,rows) in enumerate(zip('DOA',panels)):
            eligible = {x for x,n in Counter(sum(rows,[])).items() if n<=12}
            chosen = fit(rows,eligible)
            ev = evaluate(rows,chosen)
            rank = 1000
            if ev['score']:
                rank = trial(rows,rec['reserved'],offset+3*j+k,null=null)['rank']
            records[name][arm] = [rank,len(set(chosen)&set(rec['reserved'])),
                                  sum(ev['held'][x] for x in rec['reserved'])]
    summary = {}
    for lang in meta:
        sample = [v for k,v in records.items() if k.startswith(lang)]
        for a in 'DOA':
            counts = dict(total=len(sample),calls=sum(v[a][0]<=50 for v in sample),
                          correct=sum(v[a][0]<=50 and v[a][1]>0 for v in sample),
                          exposed=sum(v[a][0]<=50 and v[a][2]>0 for v in sample))
            if a!='D':
                win = sum(v['D'][0]<=50<v[a][0] for v in sample)
                loss = sum(v[a][0]<=50<v['D'][0] for v in sample)
                p = sum(comb(win+loss,i) for i in range(win,win+loss+1))/2**(win+loss)
                counts.update(win=win,loss=loss,p=p)
            summary[lang+a] = counts
    print(seed,summary,flush=True)
    (OUT/f'conditional{seed}.json').write_text(json.dumps(dict(summary=summary,records=records,
                                                        tries=null.tries)))


if __name__ == '__main__':
    begin = perf_counter()
    run(459,24,4594000)
    print(perf_counter()-begin,flush=True)
    run(45904,96,4595000)
    print(perf_counter()-begin)
