"""Rebuild exactly the W724 frozen split under local paths."""
import hashlib
import re
import sys
from pathlib import Path
from collections import Counter
import csv
import subprocess
import json
sys.path.insert(0,'scripts/work/W724')
import prepare as prior

G=prior.G=Path('generated/work_W745')
O=prior.O=Path('results/work/W745')

def payload():
    data=prior.lines()
    lines=[list(map(int,x.split()))[1:] for x in data.splitlines()]
    assert all(w[1:3]==[66,5] for w in lines)
    for group,n in [(lines[:3],24),(lines[-3:],20)]:
        assert len(set(tuple(w[1:n+1]) for w in group))==1
        assert len(set(w[n+1] for w in group))>1
    s=234899046
    for i in range(83):
        s=s*16807%2147483647
        if i in (8,81,82):
            assert s=={8:1465118639,81:278659395,82:1914101305}[i]
    return data

def split():
    data=payload()
    prior.rebuild()
    cpu=json.loads((O/'rebuild.json').read_text())['cpu']
    use={}
    for name in ['pair','paircheck']:
        out=subprocess.check_output([G/name,str(1780-cpu)],input=data,text=True)
        (G/(name+'.log')).write_text(out)
        use[name]=float(out.splitlines()[-1].split()[1])+cpu
        print(name,out.splitlines()[-1],flush=True)
    by=[[] for _ in range(198)]
    todo=[]
    for s in (G/'pair.log').read_text().splitlines()[:-1]:
        b,l,h,tag,*_=s.split()
        b,l,h=map(int,(b,l,h))
        assert len(tag)==h-l+1
        by[b].extend(enumerate(tag,l))
        for m in re.finditer(r'\?+',tag):
            todo.append((m.end()-m.start(),b,l+m.start(),l+m.end()-1))
    agg=Counter()
    for b,(phase,s) in enumerate(zip((G/'phases').read_text().splitlines()[1:],
                            csv.DictReader(Path('results/work/W724/blocks.csv').open()))):
        dr,step,lo,i,n,*t=map(int,phase.split())
        assert t==[p for p,_ in by[b]]
        counts=Counter(c for _,c in by[b])
        agg.update(counts)
        assert [b,dr,step,lo,1+2*(i//2),i%2,n,counts['?']]==[int(s[k]) for k in
            'block dir step lo frame preload phases pair_unknown'.split()]
    assert agg==Counter({'G':51036,'S':391,'?':43955})
    assert 'rejected 51427 ' in (G/'paircheck.log').read_text()
    assert len(set(x[1] for x in todo))==116
    with (G/'order').open('w') as f:
        for n,b,l,h in sorted(todo):
            print(b,l,h,file=f)
    record=dict(prior_cpu=use,split=agg,remaining_intervals=len(todo),max_width=max(todo)[0],
                hashes={p:hashlib.sha256((G/p).read_bytes()).hexdigest() for p in ['order','phases']})
    print(record)
    (O/'split.json').write_text(json.dumps(record,indent=2)+'\n')

if __name__=='__main__':
    split()
