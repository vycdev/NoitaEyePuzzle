"""Recompute reachable labels explicitly, repair missing labels with paths."""
from letters import *
import subprocess


def reach(common):
    allowed=[list(positions(m)) for m in common]
    reach=[{66:None}]
    for t in range(1,136):
        ranks=[(z+17*t)%82 for z in allowed[(t-1)%41]]
        reach.append({d+(d>=p):p for p in reach[-1] for d in ranks})
    return reach


def repair(n,same,keys,c):
    opts=[list(positions(m)) for m in c]
    reachable=reach(c)
    assert len(set.union(*(set(d) for d in reachable)))==83
    rng=rng_for('W623','repair',n,same,*keys)
    for attempt in range(1000):
        wire=[]
        seen={66}
        missing=list(range(83))
        rng.shuffle(missing)
        for size in sorted(LENGTHS,reverse=True):
            row=[66]
            # Reserve a random position for a rare currently missing rank.
            holes=[y for y in missing if y not in seen]
            times={y:[t for t in range(1,size) if y in reachable[t]] for y in holes}
            if holes:
                y=min(holes,key=lambda v:len(times[v]) or 10000)
                if times[y]:
                    target=rng.choice(times[y])
                    trail=[]
                    for t in range(target,0,-1):
                        trail.append(y)
                        y=reachable[t][y]
                    row.extend(reversed(trail))
                    seen.update(row)
            for t in range(len(row),size):
                ranks=[(z+17*t)%82 for z in opts[(t-1)%41]]
                values=[d+(d>=row[-1]) for d in ranks]
                row.append(rng.choice([v for v in values if v not in seen] or values))
                seen.add(row[-1])
            wire.append(row)
        if len(seen)!=83: continue
        wire.sort(key=lambda x:LENGTHS.index(len(x)))
        packet_shape(wire)
        texts=[]
        for k in keys:
            key=(*pairs[k],0)
            x=audit.invert(wire,key)
            assert max(map(max,x))<n
            assert emit(x,key)==wire==audit.forward(x,key)
            texts.append(tuple(map(bytes,x)))
        if same: assert len(set(texts))==1
        return dict(keys=keys,attempt=attempt,distinct=len(set(texts)),
                    distance=min(hamming(u,v) for u,v in combinations(texts,2)),
                    wire=digest(dumps(wire)))
    return None


def run(row):
    n,same,lower=row['n'],row['same'],row['attained']
    cand=[]
    diag=[]
    proc=subprocess.Popen([BULK/'support',str(n),str(int(same)),str(lower)],stdout=subprocess.PIPE,text=True)
    for line in proc.stdout:
        if line.startswith('K '):
            keys=list(map(int,line.split()[1:]))
            if len(keys)==2: cand.append(tuple(keys))
        else:
            diag.append(line.strip())
    assert proc.wait()==0
    print(n,same,diag,flush=True)
    ticks=masks(n,same)
    stats=Counter()
    unknown=[]
    replay=[]
    for i,j in combinations(range(64),2):
        c=intersect(ticks[i],ticks[j])
        if not c: continue
        possible=len(set.union(*(set(d) for d in reach(c))))==83
        if 'END 10000001 1' not in diag[0]: assert possible==((i,j) in cand)
        if not possible:
            stats['unreachable']+=1
            continue
        w=construct(n,same,[i,j],c)
        if not w:
            w=repair(n,same,[i,j],c)
            stats['repaired' if w else 'unknown']+=1
        else: stats['initial']+=1
        if not w: unknown.append([i,j])
        else: replay.append(w)
    data=dict(n=n,same=same,diag=diag,stats=dict(stats),unknown=unknown,
              commitment=digest(dumps(replay)),minimum=min(w['distance'] for w in replay))
    print(data,flush=True)
    return data


if __name__=='__main__':
    start=time.process_time()
    data=[run(row) for row in read(OUT/'letters.json')['results']]
    write(OUT/'support.json',dict(cpu=time.process_time()-start,results=data))
