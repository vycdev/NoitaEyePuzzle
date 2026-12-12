"""Sensitivity on the same nine multisets and seams as the observation."""
from run import *
from itertools import permutations

def inventories(rows):
    freq=[Counter(row[i] for i in free) for row,free in zip(rows,FREE)]
    info={}
    pool={}
    for d in (1,2):
        counts=Counter()
        for x,y in permutations(BASE,2):
            a=[j for j in range(6) if min(freq[j][x],freq[j][y])>=d]
            b=[j for j in range(6,9) if min(freq[j][x],freq[j][y])>=d]
            counts[len(a),len(b)]+=1
            if len(a)>=2 and len(b)>=2 and d==1: pool[x,y]=(a,b)
        assert sum(counts.values())==83*82
        info[d]=sorted(counts.items())
    return pool,info

def fill(row,j,targets,r):
    free=FREE[j]
    remains=Counter(row[i] for i in free)
    remains.subtract(t for w in targets for t in w)
    assert min(remains.values())>=0
    tokens=list(remains.elements())
    for attempt in range(1000):
        q=bytearray(row)
        open_sites=set(free)
        sites=[]
        for w in targets:
            eligible=[i for i in EDGES[j] if i in open_sites and i+1 in open_sites]
            if not eligible: break
            i=r.choice(eligible)
            q[i:i+2]=bytes(w)
            sites.append((i,w))
            open_sites.difference_update([i,i+1])
        if len(sites)<len(targets): continue
        r.shuffle(tokens)
        for i,t in zip(sorted(open_sites),tokens): q[i]=t
        if no_doubles(q): return bytes(q),sites,attempt+1
    return None

def sample(rows,pool,d,r):
    if not d: return shuffle(rows,r),[],[],[]
    for attempt in range(1000):
        available=list(pool)
        targets=[[] for _ in rows]
        chosen=[]
        for _ in range(d):
            if not available: break
            w=r.choice(available)
            chosen.append(w)
            for panels in pool[w]:
                for j in r.sample(panels,2): targets[j].append(w)
            available=[p for p in available if not set(p)&set(w)]
        if len(chosen)<d: continue
        filled=[fill(row,j,t,r) for j,(row,t) in enumerate(zip(rows,targets))]
        if any(f is None for f in filled): continue
        other,sites,tries=zip(*filled)
        assert len(set(t for w in chosen for t in w))==2*d
        for w in chosen:
            for side in [range(6),range(6,9)]:
                assert sum(any(u==w for i,u in sites[j]) for j in side)==2
        for j,s in enumerate(sites):
            assert all(i in EDGES[j] and tuple(other[j][i:i+2])==w for i,w in s)
            assert len({c for i,w in s for c in (i,i+1)})==2*len(s)
        return other,chosen,sites,[attempt+1,*tries]
    raise RuntimeError('No valid dictionary')

def main():
    start=time.monotonic()
    _,rows=load()
    pool,hist=inventories(rows)
    info={'hist':hist,'pool':sorted(pool.items())}
    n=score([packet(shuffle(rows,rng('eye-N',i))) for i in range(999)])
    assert sorted(Counter(v[0] for v in n).items())==[(k,f) for k,f in
        json.loads((OUT/'primary.json').read_text())['eye']['hist']['N'][0]]
    for d in [3,4,0]:
        arm='margin'+str(d)
        records=[]
        for i in range(24):
            q,chosen,sites,tries=sample(rows,pool,d,rng(arm,i))
            audit(rows,q,'N')
            obs=replay(packet(q))
            assert score([packet(q)])[0]==obs
            batch=[packet(rename(q,rng(f'{arm}.{i}-R',k))) for k in range(999)]
            rr=score(batch)
            assert rr[0]==replay(batch[0])
            p=[(1+sum(line[0]>=obs[0] for line in v))/1000 for v in (n,rr)]
            adj=holm(p)
            trace=[obs[k:k+11] for k in range(3,len(obs),11)]
            learned=[a for a in trace if tuple(a[:2]) in chosen]
            records.append(dict(chosen=chosen,sites=sites,tries=tries,obs=obs[:3],trace=trace,
                                learned=len(learned),transferred=sum(sum(x>0 for x in a[8:])>=2 for a in learned),
                                p=p,holm=adj,call=max(adj)<=.05 and obs[2]>=3))
        info[arm]=records
        print(d,sum(t['call'] for t in records),time.monotonic()-start,flush=True)
    info['seconds']=time.monotonic()-start
    save('margins.json',info)

if __name__=='__main__': main()
