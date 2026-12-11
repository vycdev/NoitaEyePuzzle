"""Diagnose geometry aliases separately from planted seam recovery."""
from screen import Random, ORDER, edges, plant, scan, clean, menu, count, paircheck, save, perf_counter
from collections import Counter


def examine(packet,truth,delta=0):
    best = scan(packet,menu(list(map(len,packet))))[0][0]
    for (i,j),(w,s,h) in best.items():
        assert paircheck(packet[i][-w:],packet[j][s:s+w])==h
    return dict(count=count(best),
                exact=sum(best.get(e,())[:2]==a for e,a in truth.items()),
                aligned=sum(e in best and sum(best[e][:2])==sum(a)+delta for e,a in truth.items()),
                selected=[[i,j,*v] for (i,j),v in best.items()])


def run(seed,n):
    rng = Random(seed)
    rows = []
    for k in range(n):
        packet,truth = plant(rng,k)
        pos = examine(packet,truth)
        row = dict(pos=pos,truth=[[i,j,*v] for (i,j),v in truth.items()])
        if n==96 or k%2==0:
            order = list(ORDER)
            while set(edges(order)).intersection(truth):
                rng.shuffle(order)
            row['broken'] = count(scan(packet)[0][0],order)
        if n==96:
            alt = [v[:] for v in packet]
            for (i,j),(w,s) in truth.items():
                tail = packet[i][-w:]
                while True:
                    rng.shuffle(tail)
                    alt[i][-w:] = tail
                    if clean(alt[i]):
                        break
            row['shuffled'] = examine(alt,truth)
        if n==96 or k%2==1:
            for i,j in truth:
                packet[i].append(rng.choice([x for x in range(83) if x!=packet[i][-1]]))
            row['ragged'] = examine(packet,truth,1)
        rows.append(row)
    summary = Counter()
    for r in rows:
        for t in ('pos','ragged','shuffled'):
            if t in r:
                for m in ('exact','aligned','count'):
                    summary[t+'_'+m+'_'+str(r[t][m])]+=1
        if 'broken' in r:
            summary['broken_'+str(r['broken'])]+=1
    print(seed,summary,flush=True)
    return dict(summary=summary,rows=rows)


if __name__=='__main__':
    start = perf_counter()
    save('alignment.json',dict(original=run(46002,24),fresh=run(46003,96),seconds=perf_counter()-start))
