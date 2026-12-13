"""Partial counts never upgrade a count cap. A completed witness proves existence."""
from trails import *
import sys


def run(i):
    start=time.process_time()
    old=read(OUT/'assign.json')
    wanted=[r[:4] for r in old['results'] if r[0]==i and r[4]=='cap']
    oldbest=next(e['d'] for e in old['examples'] if e['index']==i)
    books,counts,replay=sources()
    case=generate(books,'development',False)[i]
    data=bytearray()
    for a,b in KEYS:
        for t in range(136):
            labels=audit.chart(a,b,t%41)
            data.extend(labels[(d-17*t)%82] for d in range(82))
    parents=[]
    for _,p,q,n in wanted:
        wire=emit(case['plain'],(*KEYS[p],case['key'][2]))
        parents.append(wire)
        for row in wire:
            data.extend([len(row),q,n]+row)
    proc=subprocess.Popen([BULK/'assign','partial'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    proc.stdin.write(data)
    proc.stdin.close()
    records=[]
    best=None
    for (_,p,q,n),wire in zip(wanted,parents):
        exact=True
        hist=Counter({0:1})
        twin=[]
        for row in wire:
            line=proc.stdout.readline().decode().strip()
            if line=='CAP':
                exact=False
                hist.clear()
                continue
            if line.startswith('partial '):
                exact=False
                line=line[8:]
            info,raw=line.split('|',1)
            dist={int(k):int(v) for k,v in (term.split(':') for term in info.split()[1:])}
            hist=convolve(hist,dist)
            twin.append([ord(x)-33 for x in raw])
        score=max(hist,default=-1)
        matched=sum(v for d,v in hist.items() if d>=199)
        item=dict(p=p,q=q,n=n,exact=exact,maximum=score,leaves=sum(hist.values()),matched=matched)
        print(item,flush=True)
        if matched:
            assert hamming(twin,wire)==samples.check_null(wire,twin)==score
            alt=audit.invert(twin,(*KEYS[q],0))
            assert max(map(max,alt))<n
            assert emit(alt,(*KEYS[q],0))==twin==audit.forward(alt,(*KEYS[q],0))
            item['twin']=twin
            if score>oldbest:
                best=item
                oldbest=score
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
    write(OUT/f'exist{i}.json',dict(cpu=time.process_time()-start,native=cpu,results=records))


if __name__=='__main__':run(int(sys.argv[1]))
