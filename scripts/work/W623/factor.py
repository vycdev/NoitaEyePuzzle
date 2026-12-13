"""Reconcile factored polynomials with the physical lower bounds."""
from trails import *
import sys


def main(i):
    start=time.process_time()
    books,counts,replay=sources()
    case=generate(books,'development',False)[i]
    data=bytearray()
    for a,b in KEYS:
        for t in range(136):
            labels=audit.chart(a,b,t%41)
            data.extend(labels[(d-17*t)%82] for d in range(82))
    old=read(OUT/f'exist{i}.json')['results']
    check=next(r for r in read(OUT/'trails.json')['results'] if r[:4]==[i,31,31,29])
    targets=[(31,31)]+[(r['p'],r['q']) for r in old if r['matched']]
    parents=[]
    for p,q in targets:
        wire=emit(case['plain'],(*KEYS[p],case['key'][2]))
        parents.append(wire)
        for row in wire:
            data.extend([len(row),q,29]+row)
    proc=subprocess.Popen([BULK/'factor'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    proc.stdin.write(data)
    proc.stdin.close()
    records=[]
    best=None
    current=max(r['maximum'] for r in old)
    for (p,q),wire in zip(targets,parents):
        hist=Counter({0:1})
        twin=[]
        nodes=0
        capped=[]
        for j,row in enumerate(wire):
            line=proc.stdout.readline().decode().strip()
            if line=='CAP':
                capped.append(j)
                continue
            info,raw=line.split('|',1)
            nodes+=int(info.split()[0])
            dist={int(k):int(v) for k,v in (term.split(':') for term in info.split()[1:])}
            hist=convolve(hist,dist)
            twin.append([ord(x)-33 for x in raw])
        score=max(hist,default=-1)
        matched=sum(v for d,v in hist.items() if d>=199)
        item=dict(p=p,q=q,nodes=nodes,capped=capped)
        if not capped:
            item.update(maximum=score,leaves=sum(hist.values()),matched=matched)
            if p==31:
                assert check[4:]==[score,sum(hist.values()),matched]
            else:
                prev=next(r for r in old if r['p']==p and r['q']==q)
                assert score>=prev['maximum'] and matched>=prev['matched']
                assert samples.check_null(wire,twin)==score
                alt=audit.invert(twin,(*KEYS[q],0))
                assert max(map(max,alt))<29 and emit(alt,(*KEYS[q],0))==twin
                if score>current:
                    best=item
                    item['twin']=twin
                    current=score
        print({k:v for k,v in item.items() if k!='twin'},flush=True)
        records.append(item)
    cpu=float(proc.stdout.readline())
    assert proc.wait()==0
    if best:
        twin=best['twin']
        selected=running.solve(twin,running.tables_for(counts))
        audit.verify(twin,selected,replay)
        best['selected']=selected
        if selected['offer']:
            for row in selected['offer']['text']:print(''.join(running.ABC[x] for x in row))
    write(OUT/f'factor{i}.json',dict(cpu=time.process_time()-start,native=cpu,results=records))


if __name__=='__main__':main(int(sys.argv[1]))
