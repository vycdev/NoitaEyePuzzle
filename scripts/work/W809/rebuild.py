"""Reproduce the original certificates with the final source, ignoring timings."""
from decide import Pair
from domain import C,W,L,packets,tape,trace,save,OUT
from practice809 import practice
import time,json

def main():
    start=time.monotonic()
    read=lambda f:json.loads((OUT/(f+'.json')).read_text())
    p=Pair()
    controls=read('controls')
    assert json.loads(json.dumps(p.tiny()))==controls['tiny']
    for u,v in zip(practice(p.test),controls['practice'],strict=True):
        assert u.keys()==v.keys() and all(u[k]==v[k] for k in u if k!='cost')
    count=0
    for name,ws,D in packets():
        tag='eye' if name=='eye' else 'control'
        events={(i,f):trace(ws,D[L.NAMED[i][0]],f) for i in range(3) for f in (1,3)}
        for saved in read('decision_'+name)['rows']:
            i=saved['stop'];f=saved['frame']
            z=p.trial(events[i,f],tape(i),saved['s'],saved['length'],(27,37),group=tag)
            assert all(z[k]==saved[k] for k in z if k!='cpu')
            count+=1
    p.close()
    print(count,p.totals(),time.monotonic()-start)
    save('rebuild',dict(cases=count,cpu=p.totals(),elapsed=time.monotonic()-start))

if __name__=='__main__':main()
