import time
import subprocess
import random
from collections import Counter
from boundary import GEN,OUT,save


def plants():
    rng=random.Random(723)
    for rule in (0,1):
        for size in (27,30,37):
            pools=[list(range(i,82,size)) for i in range(size)]
            for _ in range(8):
                packet=[]
                for p in range(9):
                    use=[v[:] for v in pools]
                    for v in use:
                        if rule:
                            rng.shuffle(v)
                        else:
                            cut=rng.randrange(len(v))
                            v[:]=v[cut:]+v[:cut]
                    current=[v[:] for v in use]
                    seq=[]
                    for i in range(128):
                        j=rng.randrange(size)
                        if not current[j]:
                            current[j]=use[j][:]
                            if rule:
                                rng.shuffle(current[j])
                        seq.append(current[j].pop(0))
                    packet.append(bytes(seq).hex())
                yield ' '.join([f'C{rule}{size}',*packet])


def main():
    before=time.perf_counter()
    feed=list(plants())
    data=[' '.join([key,*payload]) for key,_,*payload in
          map(str.split,(GEN/'packets.txt').read_text().splitlines())]
    with (OUT/'omissions.txt').open('w') as stream:
        subprocess.run([GEN/'omit'],input='\n'.join(feed+data)+'\n',text=True,stdout=stream,check=True)
    stats=Counter()
    hist=[Counter(),Counter()]
    for i,line in enumerate((OUT/'omissions.txt').open()):
        key,*values=line.split()
        assert key==data[i].split()[0]
        a,b,count,positive,edges,nodes,cap,timeout=map(int,values)
        assert positive*703==edges
        for h,x in zip(hist,(a,b)):
            h[x]+=1
        stats.update(dict(subsets=count,proved=positive,edges=edges,nodes=nodes,cap=cap,timeout=timeout))
    assert i+1==len(data)
    failed=[]
    for line in (GEN/'panels.txt').open():
        key,depths,errors,*_=line.split()
        if errors.count('-')<9:
            failed.append(errors.count('-'))
    result=dict(plants=len(feed),seconds=time.perf_counter()-before,stats=stats,cycle=hist[0],fresh=hist[1],
                complete_for_incomplete=Counter(failed))
    print(result)
    save('omissions',result)


if __name__=='__main__':
    main()
