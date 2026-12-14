"""Run at repository root with python3 -B. Rebuild before refining."""
import csv
import json
import subprocess
from pathlib import Path
from time import monotonic

G=Path('generated/work_W724')
O=Path('results/work/W724')
P=4484*82
names='east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()

def deal():
    d=list(range(83))
    s,p=234899046,2147483647
    a=json.loads(Path('results/work/W671/deck.json').read_text())
    tape=[]
    for i in range(82,0,-1):
        s=(16807*s)%p
        q,u=divmod(i*s,p)
        j=q+(u*2>p)
        assert j==a['j'][82-i] and s==a['raw_draws'][82-i]
        tape.append((i,j))
        d[i],d[j]=d[j],d[i]
    assert d==a['deck'] and d[74:]==a['c0_by_id']
    return d,tape

def lines():
    d,_=deal()
    data=json.loads(Path('data/derived/messages.json').read_text())['messages']
    v={key:[] for key in names}
    with Path('data/derived/trigrams.csv').open() as f:
        for x in csv.DictReader(f):
            row=v[x['message']]
            assert len(row)==int(x['index'])
            row.append(int(x['digits_base5'],5))
            assert row[-1]==int(x['value'])
    wires=[v[key] for key in names]
    assert wires==[data[key]['values'] for key in names]
    assert [r[0] for r in wires]==d[74:] and sum(map(len,wires))==1036
    return ''.join(' '.join(map(str,[len(w),*w]))+'\n' for w in wires)

def rebuild():
    started=monotonic()
    report=subprocess.check_output([G/'rebuild'],input=lines(),text=True)
    expected={}
    for dr in (1,-1):
        c=json.loads(Path('results/work/W700/history_%d.json'%dr).read_text())
        for f,h,w,tested,*v in c['rows']:
            if w==37:
                expected[dr,f-1+h]=v
    seen={}
    blocks=[]
    for line in report.splitlines():
        key,*a=line.split()
        if key=='seconds':
            seconds=float(a[0])
            continue
        if key=='block':
            dr,step,lo,i,n,*t=map(int,a)
            assert n==len(t)>0 and t==sorted(set(t)) and 0<=t[0]<=t[-1]<P
            blocks.append((n,dr,step,lo,i,t))
        else:
            assert key=='total'
            dr,i,*counts=map(int,a)
            seen[dr,i]=counts
    assert seen==expected and len(seen)==8
    totals=list(map(sum,zip(*seen.values())))
    assert totals==[1192,2943537,198,95382,0,0]
    assert len(blocks)==198 and sum(r[0] for r in blocks)==95382
    blocks.sort(key=lambda r:r[0])
    with (G/'phases').open('w') as f:
        print(len(blocks),file=f)
        for n,dr,step,lo,i,t in blocks:
            print(dr,step,lo,i,n,*t,file=f)
    summary=dict(cpu=seconds,wall=round(monotonic()-started,3),
                 cells=[[d,i,*c] for (d,i),c in seen.items()],totals=totals)
    print(summary)
    (O/'rebuild.json').write_text(json.dumps(summary)+'\n')

if __name__=='__main__':
    rebuild()
