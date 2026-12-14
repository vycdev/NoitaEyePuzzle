"""Summarize controls and local-only generated outputs."""
import hashlib
import json
import sys
from prepare745 import G,O

def controls():
    out={}
    for s,k in [('test','central'),('test2','priority')]:
        lines=(G/(s+'.log')).read_text().splitlines()
        tiny=dict(zip(lines[0].split()[1:],map(float,lines[1].split()[1:])))
        names=lines[2].split()[1:]
        # Original baseline did not yet report restarts.
        original='restarts' not in names
        if original:names.insert(-1,'restarts')
        data=[]
        for row in lines[3:]:
            a=row.split()[1:]
            if original:a.insert(-1,'0')
            assert len(a)==len(names)
            data.append(dict(zip(names,[*map(int,a[:-1]),float(a[-1])])))
        assert len(data)==16 and all(r['one_rejected'] for r in data)
        assert tiny['cases']==118098 and tiny['feasible']==43572
        assert all(r['full_status'] in (1,2,3) for r in data)
        n=sum(r['full_status']==1 for r in data)
        if k=='priority':assert n==16
        out[k]=dict(tiny=tiny,full_pass=n,plants=data)
    for name in ['lower','interval','interval2','negative']:
        entries=(G/(name+'.log')).read_text().split()
        out[name]=dict(zip(entries[::2],map(float,entries[1::2])))
    assert out['lower']['rejected']==95382 and out['negative']['pair_rejected']==16
    assert out['interval2']['multiple']==13756
    out['python']=(G/'forward.log').read_text().strip()
    assert 'events 16704' in out['python']
    (O/'controls.json').write_text(json.dumps(out,indent=2)+'\n')

def manifest():
    names='phases order pair.log paircheck.log lower.log test.log test2.log interval.log interval2.log negative.log forward.log'.split()
    with (O/'generated.tsv').open('w') as f:
        print('filename','bytes','sha256',sep='\t',file=f)
        for name in names:
            b=(G/name).read_bytes()
            print(name,len(b),hashlib.sha256(b).hexdigest(),sep='\t',file=f)
    sizes=[p.stat().st_size for p in O.iterdir() if p.is_file()]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print('result bytes',sum(sizes),'max',max(sizes))
if __name__=='__main__':
    {'controls':controls,'manifest':manifest}[sys.argv[1]]()
