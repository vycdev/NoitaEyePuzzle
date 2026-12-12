"""Complete the witness search by requiring an extra equality in a flank."""
from capacity import *


def conflicts(p,h,i,j,panel):
    starts=(i,j)
    candidate=[]
    for s in starts:
        for a,b in combinations(range(12),2):
            if b-a>1 and not (h<=a<b<h+9):
                if panel.choices((panel.idx[s+a],panel.idx[s+b])):
                    candidate.append((s+a,s+b))
    for pat in P:
        groups=[tuple(s+h+k for k in part) for s in starts for part in pat]
        if not all(panel.choices(tuple(panel.idx[k] for k in b)) for b in groups):
            continue
        for a,b in candidate:
            joined=(a,b)
            rest=[]
            for g in groups:
                if a in g or b in g:
                    joined=tuple(sorted(set(joined+g)))
                else:
                    rest.append(g)
            if any(y-x==1 for x,y in zip(joined,joined[1:])):
                continue
            spec=sorted((tuple(panel.idx[k] for k in g),g) for g in rest+[joined])
            req=tuple((0,rs) for rs,g in spec)
            ans=panel.solve(0,req)
            if ans:
                yield {k:v for v,(_,g) in zip(ans,spec) for k in g}


def witness(p,h,i,j,panel):
    rand=rng(f'resolve-{p}-{h}-{i}',j)
    tried=set()
    for pins in conflicts(p,h,i,j,panel):
        key=tuple(sorted(pins.items()))
        if key in tried:
            continue
        tried.add(key)
        for t in range(48):
            y=list(E[p])
            for g,c in zip(panel.gs,panel.h):
                bag=list((c-Counter(pins[k] for k in g if k in pins)).elements())
                rand.shuffle(bag)
                for k in g:
                    y[k]=pins[k] if k in pins else bag.pop()
            if not no_doubles(y) or canon(y[i:i+12])==canon(y[j:j+12]):
                continue
            a,b=y[i+h:i+h+9],y[j+h:j+h+9]
            if len(set(a))!=6 or canon(a)!=canon(b):
                continue
            assert all(y[k]==E[p][k] for k in A[p])
            assert all(sorted(y[k] for k in g)==sorted(E[p][k] for k in g) for g in panel.gs)
            packet=list(E)
            packet[p]=tuple(y)
            m=matrix(packet)
            assert m==local_replay(y,p)
            assert m[p,i,j] & (4 if h==3 else 2) and m[p,i,j]<8
            return [m[p,i,j],*score(m)[:2],y]
    return '?' if tried else 'impossible'


if __name__=='__main__':
    start=time.monotonic()
    data=json.loads((OUT/'capacity.json').read_text())
    out={}
    for h in (3,1):
        out[h]={}
        for name,r in data[str(h)].items():
            p=PANELS.index(name)
            panel=Panel(p)
            rows=[]
            for i,j,_,_,_,v,q in r['rows']:
                if v=='?':
                    rows.append([i,j,witness(p,h,i,j,panel)])
            out[h][name]=rows
            print(h,name,Counter('yes' if type(a)==list else a for i,j,a in rows),flush=True)
    out['seconds']=time.monotonic()-start
    print(out['seconds'])
    (OUT/'resolve.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
