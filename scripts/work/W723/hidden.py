import csv
import json
import random
import subprocess
import time
from boundary import GEN,OUT,save


def controls():
    rng=random.Random(723)
    reused=0
    for a in (27,30,37):
        groups=[list(range(i,82,a)) for i in range(a)]
        for trial in range(32):
            initial=[rng.sample(v,rng.randint(1,len(v))) for v in groups]
            lines=[]
            for j in range(9):
                bags_now=[v[:] for v in initial]
                for v in bags_now:
                    rng.shuffle(v)
                seq=[]
                hide=set(range(3) if trial%2 else rng.sample(range(120),3))
                for i in range(120):
                    v=rng.randrange(a)
                    if not bags_now[v]:
                        bags_now[v]=groups[v][:]
                        rng.shuffle(bags_now[v])
                    seq.append(bags_now[v].pop()+(83 if i in hide else 0))
                lines.append(bytes(seq))
            assert len({x for line in lines for x in line if x>=83})<=27
            reused+=len({x for line in lines for x in line if x>=83})<27
            yield ' '.join([f'C{a}',*[v.hex() for v in lines]])
    assert reused>0


def main():
    before=time.perf_counter()
    pending={k for k in json.loads((OUT/'block_bounds.json').read_text())['remaining']}
    common={r['packet']:bin(int(r['common'],16)).count('1') for r in
            csv.DictReader((OUT/'cliques.tsv').open(),delimiter='\t')}
    weak={k:n for k,n in common.items() if n<=64}
    feed=list(controls())
    for line in (GEN/'packets.txt').open():
        key,_,*panels=line.split()
        if key in weak:
            feed.append(' '.join([key,*panels]))
    results={}
    for line in subprocess.check_output([GEN/'hidden'],input='\n'.join(feed)+'\n',text=True).splitlines():
        key,*data=line.split()
        tries,nodes,caps,mask,high,low=map(int,data)
        assert not mask or bin(high<<64|low).count('1')==38+3*bin(mask).count('1')
        results[key]=dict(full=weak[key],subsets=tries,nodes=nodes,caps=caps,
                          panels=mask,clique=hex(high<<64|low),initial_already_excluded=key not in pending)
    assert set(weak)==set(results)
    info=dict(controls=96,covered_full=sum(x>64 for x in common.values()),results=results,
              seconds=time.perf_counter()-before)
    print(info)
    save('hidden',info)


if __name__=='__main__':
    main()
