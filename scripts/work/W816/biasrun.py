"""Exact biased-table decisions. No emitted solution data."""
from bias import *

def tiny_graphs(proc):
    r=rng('bias-graphs')
    table=Counter()
    for i in range(1200):
        m=[3,4,6][i%3]
        n=6 if i%4==0 else 4
        side=n//2
        edges={(u,v):r.randrange(1,1<<m) for u in range(side) for v in range(side,n) if r.random()<.93}
        if not edges:edges[0,side]=1
        print(0,m,n,0,len(edges),i%2,1,1,file=proc.stdin)
        for (u,v),S in edges.items():print(u,v,S,file=proc.stdin)
        proc.stdin.flush()
        ok,nodes,checked=map(int,proc.stdout.readline().split())
        sat=any(all(S>>((x[u]-x[v])%m)&1 for (u,v),S in edges.items()) for x in product(range(m),repeat=n))
        assert ok==int(sat)
        if not sat:assert nodes==checked
        table[(sat,checked>1)]+=1
    # Four vertices must use three different colours pairwise. Give every
    # pair its own right vertex fixed to the first colour.
    edges={}
    index=4
    for i in range(4):
        for j in range(i):
            edges[i,index]=1
            edges[j,index]=6
            index+=1
    print(0,3,index,0,len(edges),0,1,1,file=proc.stdin)
    for (u,v),S in edges.items():print(u,v,S,file=proc.stdin)
    proc.stdin.flush()
    ok,nodes,checked=map(int,proc.stdout.readline().split())
    assert ok==0 and nodes==checked>1
    table[False,True]+=1
    return [[*k,v] for k,v in sorted(table.items())]

def send(proc,c,w,lo,k,cap,limit,order=0,bias=None,indices=None):
    mode=2 if bias is not None else (3 if indices is not None else 1)
    print(mode,c.A,c.frame,lo,k,order,cap,limit,file=proc.stdin)
    print(*c.C,file=proc.stdin)
    print(*c.B,file=proc.stdin)
    print(*c.tape,file=proc.stdin)
    for row in c.Q:print(*row,file=proc.stdin)
    print(len(w),file=proc.stdin)
    for seq in w:print(len(seq),*seq,file=proc.stdin)
    if bias is not None:
        print(sum(x<<(5*(8-i)) for i,x in enumerate(bias)),file=proc.stdin)
    if indices is not None:print(len(indices),*indices,file=proc.stdin)
    proc.stdin.flush()
    info=dict(width={},caps=defaultdict(list))
    while True:
        line=proc.stdout.readline().split()
        if line[0]=='seconds':
            info['cpu']=list(map(float,line[1:]))
            return info
        if line[0]=='cap':
            info['caps'][int(line[1])].append(int(line[2]))
        else:
            assert line[0]=='width'
            width=int(line[1])
            row=dict(zip('total done proof yes unknown branched nodes verified'.split(),map(int,line[2:])))
            assert row['done']==sum(row[key] for key in ('proof','yes','unknown'))
            if not row['yes'] and not row['unknown']:assert row['nodes']==row['verified']
            info['width'][width]=row

def checks(proc):
    result=dict(tiny=tiny_graphs(proc),practice=[])
    print(result,flush=True)
    for cid in range(48):
        c,wires,d=plant(cid,'bias-positive',True)
        z=send(proc,c,wires,3,3,2,1,bias=d)
        assert z['width'][3]['yes']==1
        result['practice'].append(z['width'][3]['nodes'])
    print('positive',max(result['practice']),flush=True)
    return result

def work(proc,samples,budget,book,job):
    py,wall=process_time(),monotonic()
    worklist=[]
    for name,w,d in samples:
        for record in book[name]['records']:
            cid=record['cid']
            view=record.get('limited',record['local'])
            assert all(q['complete'] for q in view)
            hist=view[0]['counts']
            for start,stop in [(3,3),(4,9)]:
                if len(hist)<stop:continue
                total=sum(hist[start-1:stop])
                if total:worklist.append((start,total,cid,name,stop,w,d,hist))
    worklist.sort(key=lambda t:t[:4])
    a=b=0.
    done=[]
    for i,(start,total,cid,name,stop,w,d,hist) in enumerate(worklist):
        room=budget-4-max(a,b)-(process_time()-py)
        if room<.1:break
        cap=room if job=='eyes' else min(room,.3+room/(len(worklist)-i))
        c=L.Cell(cid,d)
        z=send(proc,c,w,start,stop,cap,.2 if job=='eyes' else .025)
        assert all(q['total']==hist[k-1] for k,q in z['width'].items())
        init,sa,sb,elapsed=z['cpu']
        a+=elapsed-sb;b+=elapsed-sa
        done.append([name,cid,start,z])
        if job=='eyes' or i%50==0:
            print(i,name,cid,start,total,sum(v['done'] for v in z['width'].values()),
                  sum(map(len,z['caps'].values())),round(a,2),round(b,2),flush=True)
        if job=='eyes':
            save('bias_eyes',dict(batches=len(worklist),cases=done,cpu=[process_time()-py,a,b],wall=monotonic()-wall))
    return dict(batches=len(worklist),cases=done,cpu=[process_time()-py,a,b],wall=monotonic()-wall)

if __name__=='__main__':
    I.prepare()
    job=sys.argv[1]
    with process('biasrun') as proc:
        if job=='test':
            save('bias_test',checks(proc))
        else:
            assert job in ('eyes','null')
            assert len(json.loads((OUT/'bias_test.json').read_text())['practice'])==48
            book=json.loads((OUT/'bias.json').read_text())['packets']
            w,_=public()
            group=list(packets(w))
            summary=work(proc,group[-1:] if job=='eyes' else group[:-1],780 if job=='eyes' else 115,book,job)
            save('bias_'+job,summary)
