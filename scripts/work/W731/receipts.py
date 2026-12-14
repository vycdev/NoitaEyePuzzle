"""Reconcile the per-layer primary and independent decision receipts."""
from pathlib import Path
from collections import Counter
import hashlib
import json
import sys
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'results/work/W731'
BULK=ROOT/'generated/work_W731'

def dual():
    primary={}
    for line in (BULK/'dual.txt').read_text().splitlines():
        i,v,d,e,*widths=line.split()
        primary[int(i)]=dict(status=v,depth=int(d),edges=int(e),widths=list(map(int,widths)))
    assert set(primary)==set(range(0,96,4))
    joined={}
    for suffix in (0,1):
        for line in (BULK/f'join{suffix}.txt').read_text().splitlines():
            left,s=line.split('|')
            i,w,v,d,e,*bill=left.split()
            i,w,d,e=int(i),int(w),int(d),int(e)
            widths=list(map(int,s.split()))
            p=primary[i]
            assert i//4%2==suffix
            # A width at end of the composite step is the same as after
            # all its constituent steps, independent of prefix pruning.
            for j,a in enumerate(widths):
                old=j if j<3 else j+w-1
                if old<len(p['widths']):
                    assert a==p['widths'][old]
                if w==3 and old>4:
                    prior=joined[i][0]['widths']
                    if old-1<len(prior):
                        assert a==prior[old-1]
            if v=='-':
                assert widths[-1]==0 and d==len(widths)+w-2
                if p['status']=='-':
                    assert d==p['depth']
            joined.setdefault(i,[]).append(dict(window=w,status=v,depth=d,edges=e,
                                               bill=list(map(int,bill)),widths=widths))
    assert set(joined)==set(primary)
    for i,rec in primary.items():
        rec['joined']=joined[i]
        last=joined[i][-1]
        assert last['status']=='-'
        rec['first_dead_raw']=21+last['depth']
    for k in (0,8):
        items=[x for i,x in primary.items() if (i%16)//8==k//8]
        print(k,'dead raw c',Counter(x['first_dead_raw'] for x in items),
              'final edges',sum(x['joined'][-1]['edges'] for x in items))
    plant=[line.split() for line in (BULK/'join_plant.txt').read_text().splitlines()]
    assert {int(x[0]) for x in plant if x[2]=='+' and x[3]=='49'}=={0,28,52,72}
    (OUT/'dual.json').write_text(json.dumps(dict(cells=primary,plants=plant),indent=1)+'\n')

def main_controls():
    raw=(BULK/'plant.txt').read_text().splitlines()
    assert len(raw)==96*6
    edges=[0,0,0,0,0]
    for i,line in enumerate(raw):
        row=line.split()
        assert int(row[0])==i//6
        if i%6==5:
            assert row[1]==row[5]=='+' and row[2]==row[6]=='136'
            assert len(row)==136+8
            edges[0]+=int(row[3])
        else:
            assert all(row[k]=='+' for k in (2,5,7,8))
            for j,k in enumerate((4,6,9,10),1):
                edges[j]+=int(row[k])
    conflicts=[x.split() for x in (BULK/'conflict.txt').read_text().splitlines()]
    assert len(conflicts)==96 and all(x[1]=='-' for x in conflicts)
    print('control edges',edges,'conflict depth',Counter(x[2] for x in conflicts))
    return dict(control_edges=edges,conflict_depth=Counter(x[2] for x in conflicts))

def digest(p):
    data=p.read_bytes()
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())

def manifest():
    allow=['plant.in','conflict.in','plant.txt','conflict.txt','eye.in','blocks.txt','reset.txt',
           'dual_eyes.in','dual_plant.in','dual_states.in','dual.txt','join0.txt','join1.txt',
           'join_plant.txt','affine_plant.in','affine_plant.txt','affine_eyes.in',
           'columns27.dat','columns30.dat','affine0.txt','affine1.txt',
           'fork_eyes.in','fork_plant.in','fork_plant.txt','fork0.txt','fork1.txt']
    data={'generated':{name:digest(BULK/name) for name in allow}}
    data.update(main_controls())
    (OUT/'manifest.json').write_text(json.dumps(data,indent=1)+'\n')

if __name__=='__main__':
    if sys.argv[1]=='dual':
        dual()
        main_controls()
    if sys.argv[1]=='manifest':
        manifest()
