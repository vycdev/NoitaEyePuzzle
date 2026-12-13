"""Measure word order and splitting needed in permissive placements."""
from condition import *
from collections import defaultdict

def stats(t,y,pos):
    skipped=inv=0
    lines=True
    for j in (0,6):
        group=range(j,j+6)
        inv+=sum(pos[i]>pos[k] for i,k in it.combinations(group,2))
        lines &= max(pos[j:j+3])<min(pos[j+3:j+6])
        skipped+=max(pos[k]+len(t[k]) for k in group)-min(pos[k] for k in group)-sum(len(t[k]) for k in group)
    signs=defaultdict(set)
    for i,w in enumerate(t):
        for k,c in enumerate(w):signs[c].add(y[i//6][pos[i]+k])
    return inv,skipped,max(map(len,signs.values())),sum(map(len,signs.values())),int(lines)

def run():
    start=time.monotonic()
    keys=[key[2:] for key,_ in inputs(groups(sources()[1],0),0) if not key[0]]
    x=base.eyes();words=sources()[1]
    matches=[]
    for j in range(2):
        p=engine(j,True)
        a,b=evaluate(p,keys,words,x,True)
        p.stdin.close();assert p.wait()==0
        matches.append(b)
    assert matches[0]==matches[1] and len(set(matches[0]))==2740
    d=[]
    for m in range(2):
        t=groups(words,m)
        rows=[(stats(t,[x[p],x[q]],pos),p,q,pos) for mode,p,q,pos in matches[0] if mode==m]
        panels=Counter(NAMES[p]+'-'+NAMES[q] for r,p,q,pos in rows)
        d.append(dict(arm=m,total=len(rows),retained=sum(r[-1] for r,*_ in rows),
                 minima=[min(rows,key=lambda a:a[0][j]) for j in range(4)],panels=panels))
    result=dict(modes=d,seconds=time.monotonic()-start)
    print(result)
    (OUT/'metrics.json').write_text(json.dumps(result,indent=1)+'\n')
if __name__=='__main__':run()
