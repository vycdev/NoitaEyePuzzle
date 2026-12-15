"""Prioritized domain propagation and exact replay on large open-start cells."""
from opening import *
from openrun import execute

def test_quick(proc):
    result=dict(graph=tiny_graphs(proc),practice=positive(proc),compare=[])
    w,_=public()
    old=json.loads((OUT/'open_small.json').read_text())
    for name,cid,k,row in old['cases']:
        if k!=1 or cid not in (13,23):continue
        z=send(proc,L.Cell(cid),w,1,3,14,.5)
        for width,info in z['width'].items():
            assert info['proof']==row['width'][str(width)]['proof']==info['total']
        print('checked',cid,z['cpu'],flush=True)
        result['compare'].append(z)
    assert len(result['compare'])==2
    save('quick',result)

if __name__=='__main__':
    I.prepare()
    job=sys.argv[1]
    with process('quick') as proc:
        if job=='test':
            test_quick(proc)
        else:
            assert len(json.loads((OUT/'quick.json').read_text())['practice'])==48
            limit={'13':280,'23':490}[job]
            book=json.loads((OUT/'opening.json').read_text())['packets']
            w,_=public()
            group=list(packets(w))
            result=execute(proc,group[-1:],limit,book,job)
            save('open_'+job,result)
