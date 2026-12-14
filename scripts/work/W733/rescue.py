"""Cross-check only the eight isolated sparse schedules, no chart or message outputs."""
import subprocess
from shared import *
from prefix import inputs

def schedules():
    reuse=json.loads((OUT/'reuse.json').read_text())
    for name,row in reuse['per_pair']['E1-W1'].items():
        for _,rules in row['passing']:
            for r in rules:yield name,r
    yield 'D9-M-F2U1',[11,68,37,44]

def apply(x,s):
    i,a,j,b=s
    return [(v+(a*x[t-i] if t>=i else 0)+(b*x[t-j] if t>=j else 0))%82 for t,v in enumerate(x)]

def transform(Y,s):
    i,a,j,b=s
    h=[1]
    for t in range(1,64):
        h.append((-(a*h[t-i] if t>=i else 0)-(b*h[t-j] if t>=j else 0))%82)
    inv=[]
    for row in Y:
        out=[sum(v*w for v,w in zip(row,h[t::-1]))%82 for t in range(64)]
        assert apply(out,s)==row[:64]
        inv.append(out)
    relative=[]
    for row,u in zip(Y,inv):
        seq=[]
        for t in range(64):
            d=row[t]-Y[4][t]
            if t>=i:d-=a*seq[t-i]
            if t>=j:d-=b*seq[t-j]
            seq.append(d%82)
        assert seq==[(r-z)%82 for r,z in zip(u,inv[4])]
        relative.append(seq)
    return inv,relative

def check(packets,which,mask):
    # Coefficient group (0,0), request projected bound then exact low-overlap.
    req=[(k*1681,mask) for k in range(len(packets))]
    payload=inputs(packets+[packets[0]]*(12-len(packets)),req)
    run=subprocess.run([TMP/('prefix'+which),'64','10000000','1400'],text=True,
                       input=payload,capture_output=True,check=True)
    stats=[]
    for line in run.stdout.splitlines():
        group,status,large,small,cpu=line.split()
        assert int(group)==len(stats)*1681
        stats.append([int(status)&3,(int(status)>>2)&3])
    assert len(stats)==len(req)
    return dict(status=stats,high_nodes=int(large),low_nodes=int(small),cpu_cpp=float(cpu))

if __name__=='__main__':
    start=limit()
    configs=list(schedules())
    assert len(configs)==8
    rng=random.Random(733)
    src=sources()
    controls=[]
    for n,(tag,s) in enumerate(configs):
        text,alpha,idx=src['FI' if n%2 else 'EN']
        slots=rng.sample(range(41),30)
        starts=rng.sample(idx.tolist(),9)
        x=[[slots[alpha.index(c)] for c in text[k:k+64]] for k in starts]
        x[4]=[slots[-1]]*64
        digits=[rng.randrange(82) for _ in range(64)]
        Y=[[(v+w)%82 for v,w in zip(apply(row,s),digits)] for row in x]
        _,rel=transform(Y,s)
        assert rel==[[(v-slots[-1])%82 for v in row] for row in x]
        controls.append(rel)
    info=dict(configs=configs)
    for k in 'CD':
        r=check(controls,k,2)
        assert r['status']==[[3,1]]*8
        info['control'+k]=r
    data=eyes()
    raw,rel=zip(*(transform(data[tag],s) for tag,s in configs))
    info['C']=check(list(raw),'C',3)
    info['D']=check(list(rel),'D',3)
    print(info['C'],info['D'])
    save('rescue',info,start)
