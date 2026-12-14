"""Run one forward-count partition, or check both against the reverse count."""
import json
import os
import random
import subprocess
import sys
import time
from collections import Counter
from period import G,P,S,SIZES,OUT,BULK,full_order,naive,run,save


def chunk(part):
    t=time.perf_counter()
    if part==0:
        small=[]
        for p,g in ((251,6),(509,2),(1009,11),(2039,7)):
            full_order(p,g)
            for n in (6,7,9):
                sizes=[2,3,n-2,n-1]
                want=naive(p,g,n,sizes)
                got,_=run('queue',p,g,n,sizes,want,n*(p+1))
                assert want==got
                small.append([p,g,n,p-1])
        print('tiny',small,flush=True)
    full_order(P,G)
    rng=random.Random(695)
    seeds=[S]+[rng.randrange(1,P) for _ in range(999)]
    edges=[0,1250000000,P-1]
    left,right=edges[part:part+2]
    args=[P,G,83,*SIZES,pow(G,left,P),right-left,830000,6]
    print('start',args,flush=True)
    r=subprocess.run([str(BULK/'queue'),*map(str,args)],
                     input='\n'.join(map(str,seeds))+'\n',text=True,
                     capture_output=True,timeout=int(os.getenv('W695_LIMIT',2070)),check=True)
    lines=r.stdout.splitlines()
    probes={}
    while lines[0].startswith('probe'):
        x,*cells=map(int,lines.pop(0).split()[1:])
        probes[x]=cells
    counts=[list(map(int,r.split())) for r in lines[:-1]]
    masks={int(h):int(v) for h,v in (s.split(':') for s in lines[-1].split())}
    assert len(counts)==21 and sum(masks.values())==right-left
    save(f'chunk{part}',dict(args=args,probes=probes,counts=counts,masks=masks,
                            seconds=time.perf_counter()-t,runtime=r.stderr.strip(),
                            tiny=small if part==0 else []))
    print(r.stderr,counts[16:19],flush=True)


def compare():
    reference=json.loads((OUT/'period.json').read_text())
    x,y=[json.loads((OUT/f'chunk{i}.json').read_text()) for i in [0,1]]
    assert x['tiny']==reference['tiny']
    assert not x['probes'].keys() & y['probes'].keys()
    got=x['probes']|y['probes']
    truth=json.loads((OUT/'uniform.json').read_text())
    assert got=={str(S):truth['obs'], **{str(k):v for k,*v in truth['terminal_counts']}}
    assert Counter(x['masks'])+Counter(y['masks'])==reference['masks']
    target=reference['cell_and_joint']+[reference[k] for k in ('upper_and_squares','active_hist','sum_hist_127plus')]
    for j,(a,b,c) in enumerate(zip(x['counts'],y['counts'],target)):
        d=[k+l for k,l in zip(a,b)]
        if j<18:
            d[2:]=a[2:] if a[2]>=b[2] else b[2:]
        assert d==c,(j,d,c)
    print('agreed',len(got),len(reference['masks']),target[:19])


if __name__=='__main__':
    if len(sys.argv)==2:
        chunk(int(sys.argv[1]))
    else:
        compare()
