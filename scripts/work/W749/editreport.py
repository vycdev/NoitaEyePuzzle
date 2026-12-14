"""Compare paired and cumulative decision counts by exceptional clock."""
import json
import hashlib
from common import TMP, OUT, CELLS, save, registry


def read(mode):
    return [json.loads(s) for s in (TMP/f'edit_{mode}.jsonl').read_text().splitlines()]


def check():
    a,b=read('boundary'),read('hits')
    assert len(a)==len(b)==16*4*33
    summary={}
    totals=[]
    for d in range(1,5):
        e_counts=[[0]*8 for e in range(33)]
        key_checks=hashlib.sha256()
        cell_counts=[]
        for i in range(16):
            byclock=[]
            for e in range(33):
                j=(4*i+d-1)*33+e
                x,y=a[j],b[j]
                assert x[:4]==y[:4]==[i,d+1,e,82 if d<4 else 1]
                assert x[6:-1]==y[6:-1]
                key_checks.update(json.dumps(x[6:-1],separators=(',',':')).encode())
                values=[v[0] for v in x[6:-1]]
                assert values==sorted(values,reverse=True) and values[0]<=82**(d+1)*x[3]
                byclock.append(values)
                for k,v in enumerate(values):e_counts[e][k]+=v
            cell_counts.append(byclock)
        combined=list(map(sum,zip(*e_counts)))
        nominal=16*33*82**(d+1)*(82 if d<4 else 1)
        totals.append(nominal)
        print(d,nominal,combined)
        summary[d]=dict(sha256=key_checks.hexdigest(),nominal=nominal,totals=combined,
                        cells=cell_counts,clock_totals=e_counts)
    x,y=read('forward'),read('replay')
    n,distinct,overlap,tgen=json.loads((TMP/'edit_independent.json').read_text())
    assert distinct==json.loads((OUT/'edit_registry.json').read_text())['count']
    assert len(x)==len(y)==16 and n==len(registry())*33*82
    for i,(r,s) in enumerate(zip(x,y)):
        assert r[:2]==s[:2]==[i,distinct*82] and r[4:-1]==s[4:-1]
    reg=[[v[0] for v in r[4:-1]] for r in x]
    nfree=2*82**4+82**3-3*82**2
    new=nfree*(33*81+1)+(distinct-overlap)*82
    data=dict(order=['E3/W3','+E1','+W1','+E2','+W2','+E4','+W4','+E5'],groups=summary,
              registry=reg,overlap_shapes=overlap,registry_totals=list(map(sum,zip(*reg))),
              distinct_per_cell=new,nominal=sum(totals)+16*82*n,
              cpu=[a[-1][-1],x[-1][-1],b[-1][-1],y[-1][-1],tgen])
    assert max(a[-1][-1]+x[-1][-1],b[-1][-1]+y[-1][-1])<1500
    save('exception',data)
    print({k:v for k,v in data.items() if k not in ('groups','registry')})


if __name__=='__main__':check()
