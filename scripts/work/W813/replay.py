"""Cross-check full masks or the deepest panel deletion. Eye only."""
import json, sys, time, subprocess
from pathlib import Path
from proof import observations,exclude
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'results/work/W813'

def load(name):
    return json.loads((OUT/(name+'.json')).read_text())

def deepest():
    start=time.process_time()
    data=observations(83,3)
    del data[5]
    tried=exclude(data,6)
    target=[v for h,v,_ in load('omiteye0')['cells'] if h[1:]==[2,3,'H',5]]
    assert len(target)==1 and tried==target[0][-1][7:13]
    return dict(tried=tried,cpu=time.process_time()-start)

def full():
    from decide import make_data
    pairs=list(make_data('eye',1,11,13,'full'))
    raw=subprocess.check_output([ROOT/'generated/work_W813/full','1','600'],
            input=''.join(row for _,row in pairs),text=True)
    ref=[load('period%deye1'%i)['cells'] for i in (11,12,13)]
    times=[]
    lines=iter(raw.splitlines())
    for i,(hdr,_) in enumerate(pairs):
        for j in range(3):
            assert hdr==ref[j][i][0]
            assert list(map(int,next(lines).split()))==ref[j][i][1][0]
        assert next(lines).startswith('end ')
        times.append(float(next(lines).split()[1]))
    assert len(times)==6 and not list(lines)
    return dict(cpu=times,cells_checked=18)

if __name__=='__main__':
    name=sys.argv[1]
    result={'deepest':deepest,'full':full}[name]()
    print(result)
    (OUT/(name+'.json')).write_text(json.dumps(result)+'\n')
