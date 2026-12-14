"""Audit support frequencies for the relaxed word rules. A failed state is bin 82."""
from common import CELLS, TMP, L, save, registry
import json


def read(name):
    lines = (TMP / f'{name}.jsonl').read_text().splitlines()
    info = {}
    totals=[len(registry())*82,82**2,82**3,82**4,82**4]
    cpu=0
    for i,line in enumerate(lines):
        ci,pi,d,n,s,*hist,cpu=json.loads(line)
        assert ([4,5,0,1,2,3,6,7,8].index(pi),ci,d)==(i//80,i//5%16,i%5)
        assert n==totals[d]==sum(v for k,v in hist) and len(dict(hist))==len(hist)
        assert cpu<1500 and all(0<=k<=82 and v>0 for k,v in hist)
        info[pi,ci,d]=[str(s),dict(hist)]
    return info,cpu


def report():
    x,t=read('longsets')
    y,u=read('longscan')
    assert all(x[k]==y[k] for k in x.keys()&y.keys())
    print('audited rows',len(x),len(y),'CPU',t,u)
    details={}
    summary={}
    for pi,label in enumerate(L.PANELS):
        rows={}
        for d in range(5):
            aggregate={}
            for ci,cell in enumerate(CELLS):
                key=pi,ci,d
                if key not in x or key not in y:continue
                digest,hist=x[key]
                rows[cell.name+'/d'+str(d)]=[digest,hist]
                for k,v in hist.items():aggregate[k]=aggregate.get(k,0)+v
            if len([k for k in rows if k.endswith('/d'+str(d))])!=16:
                continue
            summary.setdefault(label,{})[d]=dict(min=min(aggregate),min_count=aggregate[min(aggregate)],
                                                  counts=[sum(v for k,v in aggregate.items() if k<=cap)
                                                          for cap in (26,29,36)],zero=aggregate.get(82,0))
        if rows:
            save('long_'+label,rows)
            details[label]=len(rows)
        if label in summary:print(label,[(d,s['min'],s['min_count'],s['counts'],s['zero']) for d,s in summary[label].items()])
    save('long',dict(rows=[len(x),len(y)],cpu=[t,u],checked=details,panels=summary))


if __name__=='__main__':report()
