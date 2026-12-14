"""How many distinct schedules work after freely skipping signs?"""
from time import monotonic
from collections import Counter
import json
from itertools import combinations
from subprocess import check_output
from lattice import TMP
from weave import OUT, TEXT, WORDS, panels, check_hit, pattern
from routes import bitpath, encode


def period(path):
    both=path[:min(30-path[::-1].index(l) for l in (0,1))+1]
    direct=next(d for d in range(1,len(both)+1) if both[d:]==both[:-d])
    # Compute independently from the longest proper border.
    pi=[0]*len(both)
    for j in range(1,len(both)):
        k=pi[j-1]
        while k and both[k]!=both[j]:
            k=pi[k-1]
        pi[j]=k+(both[j]==both[k])
    assert len(both)-pi[-1]==direct
    return direct


def solve(v,rows):
    jobs=[(f,sol) for f,g in rows for sol in g]
    data=' '.join(map(str,(''.join(TEXT),len(v)-1,len(jobs),*v[1:])))+'\n'
    data+=''.join(' '.join(map(str,(f,*sol)))+'\n' for f,sol in jobs)
    lines=check_output([str(TMP/'clocks')],input=data,text=True).splitlines()
    count,lower,mp,*pos=map(int,lines[0].split())
    path=bitpath(mp,31)
    t=encode(TEXT,path,0)
    assert pos==sorted(set(pos)) and len(pos)==31
    check_hit([v[j] for j in pos],[(l,c,b) for c,l,b in t],path,WORDS)
    anchors=[j for j,x in enumerate(t) if t.count(x)>1]
    assert sum(pos[b]-pos[a]>b-a for a,b in zip(anchors,anchors[1:]))==lower
    table={bitpath(x,31):cost for x,cost in (map(int,line.split()) for line in lines[1:])}
    assert min(table.values())==lower
    periods=Counter(period(p) for p in table)
    words=set()
    for order in combinations(range(6),3):
        q=list(map(iter,WORDS))
        words.add(tuple(l for i in range(6) for l in [int(i not in order)] for c in next(q[l])))
    return dict(pairs=count,schedules=len(table),periods=periods,words=len(words&table.keys()),
                lower_bound=Counter(table.values()),example=[''.join(map(str,path)),pos]),set(table)


if __name__=='__main__':
    start=monotonic()
    out={}
    schedules=[]
    for n,v in panels().items():
        rows=json.loads((TMP/(n+'.json')).read_text())
        if rows:
            ans,paths=solve(v,rows)
            schedules.append(paths)
            out[n]=ans
            print(n,ans,monotonic()-start,flush=True)
    out.update(intersection=len(set.intersection(*schedules)),seconds=monotonic()-start)
    print(out['intersection'])
    (OUT/'clocks.json').write_text(json.dumps(out,indent=2)+'\n')
