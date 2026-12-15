"""Allow arbitrary first two cards and per-panel biases. Body starts at t=2."""
from biasrun import *

def positive(proc):
    counts=[]
    for cid in range(48):
        c=L.Cell(cid)
        r=rng('unrestricted-start',cid)
        m=c.A
        vals=[0]+r.sample(range(1,m),2)
        d=vals+[r.choice(vals) for _ in range(6)]
        U,V=[[r.randrange(m) for _ in range(83)] for j in range(2)]
        wires=[]
        for p,n in enumerate(lengths):
            w=[B.C0[p],66,5][:c.frame]
            w.extend(r.sample(range(83),2))
            # Include a first output barred by the old SD initialization.
            if p==0:
                w[c.frame]=c.first_prev()
                if w[-1]==w[-2]:w[-1]=(w[-1]+1)%83
            for t in range(2,n+1-c.frame):
                q=(U[w[-1]]-V[w[-2]]+c.tape[t]+d[p])%m
                j=r.randrange(m)
                x=c.Q[q][c.C[j]]
                chart=list(c.B)
                chart.remove(w[-1])
                w.append(chart[x])
                assert c.D[q][c.B.index(w[-1])-int(c.B.index(w[-1])>c.B.index(w[-2]))]==j
            wires.append(w)
        z=send(proc,c,wires,3,3,3,2,bias=d)
        assert z['width'][3]['yes']
        counts.append(z['width'][3]['nodes'])
    return counts

def local(proc,name,wires,decks,book,budget):
    start=process_time()
    rows=[]
    for cid in range(48):
        c=L.Cell(cid,decks)
        z=request(proc,c,wires,9,budget)
        row=dict(cid=cid,local=z)
        if not all(q['complete'] for q in z):
            row['limited']=z=request(proc,c,wires,3,budget)
        original=book[name]['records'][cid]
        prev=original.get('limited',original['local'])[0]['counts']
        if all(q['complete'] for q in z):
            assert all(x>=y for x,y in zip(z[0]['counts'],prev))
        rows.append(row)
    summary=dict(python=process_time()-start,records=rows)
    print(name,sum(all(q['complete'] for q in r['local']) for r in rows),
          sum(sum(r.get('limited',r['local'])[0]['counts']) for r in rows),flush=True)
    return summary

if __name__=='__main__':
    I.prepare()
    with process('initialrun') as proc:
        result=dict(practice=positive(proc),packets={})
    w,_=public()
    book=json.loads((OUT/'bias.json').read_text())['packets']
    with process('initial') as proc:
        for name,wires,decks in packets(w):
            result['packets'][name]=local(proc,name,wires,decks,book,.01 if name!='eyes' else 1.5)
            save('opening',result)
