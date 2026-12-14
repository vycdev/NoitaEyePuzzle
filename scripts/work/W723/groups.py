"""Shared initial bag states. Decisions only, no configurations retained."""
import csv
import random
import subprocess
import time
from boundary import GEN,OUT,save


def controls():
    rng=random.Random(723)
    for k in range(1,10):
        for size in (27,30):
            labels=[j%k for j in range(9)]
            rng.shuffle(labels)
            order=list(range(82))
            rng.shuffle(order)
            groups=[order[i::size] for i in range(size)]
            start=[[rng.sample(g,rng.randint(1,len(g))) for g in groups] for _ in range(k)]
            panels=[]
            for a in labels:
                pools=[v[:] for v in start[a]]
                for g in pools:
                    rng.shuffle(g)
                wire=[]
                for _ in range(120):
                    i=rng.randrange(size)
                    if not pools[i]:
                        pools[i]=groups[i][:]
                        rng.shuffle(pools[i])
                    wire.append(pools[i].pop())
                panels.append(bytes(wire).hex())
            yield ' '.join(['C'+''.join(map(str,labels))+'-'+str(size),*panels])


def main():
    before=time.perf_counter()
    pending={r['key'] for r in csv.DictReader((OUT/'weights.csv').open())
             if r['status']!='checked' or int(r['lower'])<=37}
    assert len(pending)==572
    feed=list(controls())
    for line in (GEN/'packets.txt').open():
        key,_,*panels=line.split()
        if key in pending:
            feed.append(' '.join([key,*panels]))
    assert len(feed)==18+len(pending)
    total=[1,255,3025,7770,6951,2646,462,36,1]
    assert sum(total)==21147
    with (OUT/'types.txt').open('w') as stream:
        subprocess.run([GEN/'types'],input='\n'.join(feed)+'\n',text=True,stdout=stream,check=True)
    full=[0]*9
    excluded=[0]*9
    timeout=edges=proofs=nodes=0
    for i,line in enumerate((OUT/'types.txt').read_text().splitlines()):
        key,*data=line.split()
        assert key==feed[i].split()[0]
        if i<18:
            assert data!=['timeout']
            continue
        if data==['timeout']:
            timeout+=1
            continue
        n,p,m,*dist=map(int,data)
        assert len(dist)==9 and m==p*703
        edges+=m
        proofs+=p
        nodes+=n
        for j,x in enumerate(dist):
            assert 0<=x<=total[j]
            full[j]+=x==total[j]
            excluded[j]+=x
    assert i==len(feed)-1
    summary=dict(controls=18,partitions=total,fully_excluded=full,excluded=excluded,timeout=timeout,
                 edges=edges,nodes=nodes,proofs=proofs,seconds=time.perf_counter()-before)
    print(summary)
    save('types',summary)


if __name__=='__main__':
    main()
