"""Check counts of all admissible per-panel shifts, including the two-class slice."""
from pairs import *
from itertools import product
from time import process_time,monotonic

def report(proc,k):
    answers=[]
    for side in range(2):
        ok,sec,nodes,*counts=proc.stdout.readline().split()
        answers.append(dict(complete=int(ok),cpu=float(sec),nodes=int(nodes),
                            counts=list(map(int,counts[::2])),checksum=list(map(int,counts[1::2]))))
    if all(z['complete'] for z in answers):assert answers[0]['counts']==answers[1]['counts']
    return answers

def request(proc,c,w,k,cap,mode=1):
    print(mode,c.A,c.frame,k,cap,file=proc.stdin)
    print(*c.C,file=proc.stdin)
    print(*c.B,file=proc.stdin)
    print(*c.tape,file=proc.stdin)
    for row in c.Q:print(*row,file=proc.stdin)
    print(len(w),file=proc.stdin)
    for seq in w:print(len(seq),*seq,file=proc.stdin)
    proc.stdin.flush()
    return report(proc,k)

def tiny(proc):
    r=rng('bias-tiny')
    total=Counter()
    for _ in range(600):
        n,m=r.randrange(3,6),r.choice((3,4,6))
        k=r.randrange(1,n+1)
        masks=[[r.randrange(int(r.random()>.15),1<<m) for p in range(n)] for i in range(r.randrange(1,8))]
        print(0,m,n,k,1,len(masks),file=proc.stdin)
        for mask in masks:print(*mask,file=proc.stdin)
        proc.stdin.flush()
        result=report(proc,k)
        counts=[0]*k
        for biases in product(range(m),repeat=n-1):
            values=(0,)+biases
            width=len(set(values))
            if width>k:continue
            if all(any(all((z>>((x+d)%m))&1 for z,d in zip(group,values)) for x in range(m))
                   for group in masks):counts[width-1]+=1
        assert all(z['complete'] and z['counts']==counts for z in result)
        total[bool(sum(counts))]+=1
    return dict(pos=total[True],neg=total[False])

def plant(cid,tag='bias-new',give=False):
    c=L.Cell(cid)
    r=rng(tag,cid)
    m=c.A
    offsets=r.sample(range(m),3)
    d=offsets+[r.choice(offsets) for _ in range(6)]
    r.shuffle(d)
    U,V=[[r.randrange(m) for _ in range(83)] for j in range(2)]
    first=r.randrange(m+1)
    wires=[]
    for p,n in enumerate(lengths):
        w=[B.C0[p],66,5][:c.frame]
        g=c.first_prev()
        h=None
        for t in range(n+1-c.frame):
            q=first if t==0 else (U[g]-V[h]+c.tape[t]+d[p])%m
            j=r.randrange(m)
            deck=list(c.B)
            deck.remove(g)
            h,g=g,deck[c.Q[q][c.C[j]]]
            w.append(g)
        wires.append(w)
    ys=[M.SD.y_sd(c.B,w,c.frame)[0] for w in wires]
    R,edges,events=inverse(c,wires,ys)
    assert first in R
    for (g,h),ev in events.items():
        assert all((S>>((U[g]-V[h]+d[p])%m))&1 for p,i,S in ev)
    if give:return c,wires,[(x-d[0])%m for x in d]
    return c,wires

def controls(proc):
    cases=[]
    for cid in range(48):
        c,wires=plant(cid)
        z=request(proc,c,wires,3,2)
        assert all(q['complete'] and q['counts'][2] for q in z)
        cases.append(z[0]['counts'])
    return cases

def phases():
    r=json.loads((OUT/'phases.json').read_text())
    out={**r['eyes']['packets'],**r['null']['packets']}
    for name,row in json.loads((OUT/'finish_controls.json').read_text())['phases']:
        out[name][row['cid']]=row
    return out

def run(proc,packet,reference,allowance):
    name,wires,decks=packet
    start=process_time()
    records=[]
    for cid in range(48):
        c=L.Cell(cid,decks)
        z=request(proc,c,wires,9,allowance)
        row=dict(cid=cid,local=z)
        if not all(q['complete'] for q in z):
            z=request(proc,c,wires,3,.8 if name=='eyes' else .006)
            row['limited']=z
        if all(q['complete'] for q in z):
            assert sum(z[0]['counts'][:2])==reference[cid]['proof']
        records.append(row)
        if name=='eyes':print(cid,z[0]['counts'],[q['complete'] for q in z],flush=True)
    stats=dict(python=process_time()-start,records=records)
    print(name,sum(all(q['complete'] for q in r['local']) for r in records),
          [sum(z[key][i]['cpu'] for z in records for key in ('local','limited') if key in z) for i in range(2)],
          stats['python'],flush=True)
    return stats

if __name__=='__main__':
    I.prepare()
    with process('bias') as proc:
        result=dict(tiny=tiny(proc),practice=controls(proc),packets={})
        print(result['tiny'],sum(sum(row) for row in result['practice']),flush=True)
        reference=phases()
        w,_=public()
        for packet in packets(w):
            name=packet[0]
            result['packets'][name]=run(proc,packet,reference[name],.6 if name=='eyes' else .015)
        save('bias',result)
