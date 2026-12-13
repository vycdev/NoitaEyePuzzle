from space import *
from bisect import bisect_left


def main():
    start=time.process_time()
    cases=generate(sources()[0],'development',False)
    previous=read(OUT/'space.json')['results']
    results=[]
    for i,c in enumerate(cases):
        wire=c['wire']
        r=previous[i]
        p=r['p']
        mask=r['example'][1]
        dist=[]
        for j,row in enumerate(wire):
            if not (mask>>j&1):continue
            sampler=samples.EulerSampler(row[24:])
            rng=rng_for('W623','products',i,j)
            trails=set(bytes(sampler.draw(rng)) for _ in range(2048))
            dist.append(sorted(sum(x!=y for x,y in zip(row[24:],t)) for t in trails))
        assert len(dist)==3
        combos=sum(m*n*l for (x,m),(y,n),(z,l) in product(*(Counter(s).items() for s in dist))
                   if x+y+z>=199)
        pairs=sorted(x+y for x in dist[0] for y in dist[1])
        assert combos==sum(len(pairs)-bisect_left(pairs,199-z) for z in dist[2])
        del pairs
        lower=max(combos,1)*r['lower']
        assert lower<=r['total']
        caps=[]
        upper=r['letters']
        if r['caps']:
            data=bytearray()
            for a,b in KEYS:
                for t in range(136):
                    labels=audit.chart(a,b,t%41)
                    data.extend(labels[(d-17*t)%82] for d in range(82))
            for q in r['caps']:
                for row in wire:
                    data.extend([len(row),q,29]+row)
            raw=subprocess.check_output([BULK/'trails'],input=data).decode().splitlines()
            for offset,q in enumerate(r['caps']):
                bound=[]
                for j,line in enumerate(raw[9*offset:9*offset+9]):
                    if line=='CAP':
                        bound.append(r['counts'][j])
                    else:
                        hist=line.split('|')[0].split()[1:]
                        bound.append(sum(int(x.split(':')[1]) for x in hist))
                upper+=prod(bound)-r['total']
                caps.append([q,bound])
        info=dict(unique=list(map(len,dist)),combinations=combos,lower=lower,upper=upper,caps=caps,
            letters_bound=min(1,upper/(lower-1)),intact_bound=min(1,r['three']/(lower-1)))
        results.append(info)
        print(i,info,flush=True)
    write(OUT/'products.json',dict(cpu=time.process_time()-start,results=results))


if __name__=='__main__':main()
