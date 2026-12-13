from bound import *
from itertools import product

def tight(x,d):
    g,p=events(x)
    k=max(p)[0]
    d=json.loads(json.dumps(d))
    for j in [5]:
        s=x[j]
        for t in range(len(s)):
            active=set(s[:t+1])&set(s[t:])
            if len(active)==k:
                w=d['weights'][j]
                for v in active:w[str(v)]=w.get(str(v),0)+1
    a,b,cap=exact_bound(x,d)
    assert a%b==0 and set(d['bonus'])=={1}
    needed=83-a//b
    must=sum(1<<v for v,z in enumerate(d['penalty']) if z)
    panel=[events([s])[0] for s in x]
    ws=[{int(v):z for v,z in row.items()} for row in d['weights']]
    assert all(not w for i,w in enumerate(ws) if i not in (4,5))
    @lru_cache(None)
    def opt(j,m):
        if not m:return 0,[0]
        u=m&-m
        v=u.bit_length()-1
        skip,sl=opt(j,m^u)
        take,tl=opt(j,m&~(u|panel[j][v]))
        take+=ws[j][v]
        return max(skip,take),(sl if skip>=take else [])+([c|u for c in tl] if take>=skip else [])
    sets=[sum(1<<v for v in w) for w in ws]
    rows=[]
    for c in schedules(g):
        gain=sum(b-d['penalty'][v] for v in bits(c))
        extras=[]
        for j in (4,5):
            m=sets[j]&~c&~must
            for v in bits(c):
                m&=~panel[j].get(v,0)
                gain+=ws[j].get(v,0)
            z,choices=opt(j,m)
            gain+=z
            extras.append(choices)
        if gain==cap:
            rows.extend((c,l|(c&sets[4]),r|(c&sets[5])) for l,r in product(*extras))
    return k,needed,must,sets[4],sets[5],rows
if __name__=='__main__':
    for frame,t in [('body',0),('payload',1)]:
        x=[s[t:] for s in inputs()]
        d=json.loads((OUT/(frame+'_strong.json')).read_text())
        k,needed,must,l,r,rows=tight(x,d)
        print(frame,k,needed,size(must),size(l),size(r),len(rows),len(set(c for c,_,_ in rows)),Counter(size(c) for c,u,v in rows))
        for i,m in enumerate([must,l,r]):
            print(sorted((sum(row[i]>>v&1 for row in rows),v) for v in bits(m))[:8])
