import json
from common import ROOT,OUT,data,shuffle
from main import frames,run
def masks():
    rows=json.loads((ROOT/'results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())['rows']
    assert len(rows)==18
    names='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
    fixed=[set() for _ in names]
    for row in rows:
        for name,(u,v) in zip(row['bodies'],row['coordinates']):
            fixed[names.index(name)].update(range(u,v))
    assert sum(map(len,fixed))==363
    return [s|set(range(24)) for s in fixed]

if __name__=='__main__':
    s=data()
    fixed=masks()
    jobs=[]
    for i in range(19):
        packet=shuffle(s,'M',i,fixed)
        assert all(all(a[k]==b[k] for k in m) for a,b,m in zip(packet,s,fixed))
        jobs.extend(frames(packet,0))
    rows,t=run(jobs)
    receipt=dict(M=[v[:9] for v in rows],seconds=t,fixed=list(map(len,fixed)))
    print(t,receipt['fixed'],sum(v[8] for v in rows))
    (OUT/'matched.json').write_text(json.dumps(receipt,indent=1)+'\n')
