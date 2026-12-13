"""Blind periodic aliases. Inversion of the first two ranks forces both letters."""
import time,hashlib
from collections import Counter,defaultdict
from draws import *

def support(code):
    row=[66]
    for t,z in enumerate([code[0]]+list(code[1:])*67,1):
        row.append(audit.CHART[row[-1]][(z+17*t)%82])
    return len(set(row))==83

def tally(n):
    groups=defaultdict(list)
    for k,(a,b) in enumerate(running.PAIRS):
        for x in range(n):
            for y in range(n):
                groups[bytes(running.mix([x,y,x],(a,b)))].append((k,x,y))
    # Independently enumerate reset output and second output first, recover
    # their unique preimages, check complete orbit by literal lookup.
    for k,(a,b) in enumerate(running.PAIRS):
        found=0
        for u in range(82):
            x=audit.TABLES[b].index(u)
            if x>=n:continue
            for v in range(82):
                y=audit.TABLES[(a*x+b)%40].index(v)
                if y>=n:continue
                z=audit.scan([x,y]*5,a,b,False)
                assert z==[u]+z[1:3]*4+[v]
                assert (k,x,y) in groups[bytes(z[:3])]
                found+=1
        assert found==n*n
    results={}
    valid={s for s in groups if support(s)}
    for kind in ['constant','alternating','either']:
        stats=Counter()
        examples={}
        h=hashlib.sha256()
        for code in sorted(groups):
            members=[r for r in groups[code] if kind=='either' or (r[1]==r[2])==(kind=='constant')]
            if not members:continue
            h.update(code)
            h.update(bytes([len(members)]))
            for r in members:h.update(bytes(r))
            texts={(x,y) for k,x,y in members}
            assert len({k for k,x,y in members})==len(members)
            for tag in ['all_']+(['supported_'] if code in valid else []):
                stats[tag+'classes']+=1
                stats[tag+'settings']+=len(members)
                if len({x==y for x,y in texts})>1:stats[tag+'mixed']+=1
                category='unique' if len(members)==1 else 'key_only' if len(texts)==1 else 'text_alias'
                stats[tag+category]+=len(members)
                stats[tag+category+'_classes']+=1
                if len(texts)>stats[tag+'max_texts']:
                    stats[tag+'max_texts']=len(texts)
                    examples[tag]=[list(code),members]
        for tag,(code,members) in examples.items():
            previous=None
            for k,x,y in members:
                key=(*running.PAIRS[k],0)
                rows=[[0]+([x,y]*68)[:m-1] for m in LENGTHS]
                wire=emit(rows,key)
                assert wire==audit.forward(rows,key) and rows==audit.invert(wire,key)
                assert previous is None or wire==previous
                assert samples.full(wire)==(bytes(code) in valid)
                previous=wire
        assert stats['all_settings']==64*{'constant':n,'alternating':n*(n-1),'either':n*n}[kind]
        results[kind]=dict(counts=stats,examples=examples,sha256=h.hexdigest())
        print(n,kind,dict(stats),flush=True)
    return results

if __name__=='__main__':
    start=time.process_time()
    data={str(n):tally(n) for n in (26,29,82)}
    write(OUT/'blind.json',dict(data=data,cpu=time.process_time()-start))
