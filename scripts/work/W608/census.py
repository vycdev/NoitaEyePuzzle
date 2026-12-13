"""One row per packet and generating pair. Distances use running.PAIRS order."""
from draws import *
import time
from collections import defaultdict

def decode(row,p):
    x=running.restore(row,p)
    assert x==audit.scan(row,*p,True)
    assert audit.scan(x,*p,False)==row
    return bytes(x)

def main():
    start=time.process_time()
    books,counts,replay=sources()
    tables=running.tables_for(counts)
    report=[]
    for c in generate(books,'development',False):
        plain,key=c['plain'],c['key']
        n=26 if c['language']=='EN' else 29
        alt=[row[:] for row in plain]
        alt[0][1]=(alt[0][1]+1)%n
        for p in running.PAIRS:
            k=[*p,key[-1]]
            wire=emit(plain,k)
            changed=emit(alt,k)
            assert wire==audit.forward(plain,k) and changed==audit.forward(alt,k)
            rows=running.ranks(wire)
            edit=running.ranks(changed)
            inject=rows[0][:]
            inject[0]=(inject[0]+1)%n
            assert rows[1:]==edit[1:]
            groups=defaultdict(list)
            errors=[[],[],[]]
            matches=[[],[],[]]
            for i,q in enumerate(running.PAIRS):
                text=tuple(decode(r,q) for r in rows)
                first=[text[0],decode(edit[0],q),decode(inject,q)]
                groups[text[1:]].append((i,first))
                ds=[sum(a!=b for a,b in zip(s,t[1:])) for s,t in zip(text,plain)]
                for arm,head in enumerate(first):
                    truth=(alt if arm==1 else plain)[0][1:]
                    ds[0]=sum(a!=b for a,b in zip(head,truth))
                    errors[arm].append(sum(ds))
                    matches[arm].append(sum(1<<j for j,d in enumerate(ds) if not d))
                if p==q:
                    assert errors[0][-1]==errors[1][-1]==0
            aliases=[[],[],[]]
            for bucket in groups.values():
                for j in range(3):
                    by_first=defaultdict(list)
                    for i,f in bucket: by_first[f[j]].append(i)
                    aliases[j].extend(g for g in by_first.values() if len(g)>1)
            rec=dict(key=k,errors=errors,masks=matches,aliases=aliases,
                     support=[samples.full(wire),samples.full(changed)])
            if samples.full(wire):
                out=running.solve(wire,tables)
                audit.verify(wire,out,replay)
                o=out['offer']
                rec.update(winners=out['winners'],offer=o and o['key'],
                           wrong=o and hamming(o['text'],plain),lead=out['best']-out['runner_pair'])
            report.append(rec)
        print(c['language'],key,time.process_time()-start,flush=True)
    write(OUT/'census.json',dict(rows=report,cpu=time.process_time()-start))

if __name__=='__main__': main()
