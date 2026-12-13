from weighted import *
from sensitivity import holm
from operator import or_
import subprocess

def finish(states,ways,sbits):
    def chunks(v):
        assert v<2**192
        return ' '.join(str((v>>(64*j))%(2**64)) for j in range(3))
    bymask=defaultdict(list)
    for (v,a,b),w in states.items():bymask[v].append((a,b,w))
    values=list(bymask)
    print("remaining masks",len(values),len(ways),flush=True)
    total=sum(ways.values())
    result=defaultdict(int)
    for j in range(0,len(values),2000):
        batch=values[j:j+2000]
        inp=[chunks(sbits),f'{len(ways)} {len(batch)}']+[f'{chunks(x)} {w}' for x,w in ways.items()]
        inp.extend(map(chunks,batch))
        data=subprocess.run(['generated/work_W597/finish'],input='\n'.join(inp)+'\n',text=True,
                            capture_output=True,check=True).stdout.splitlines()
        assert len(data)==len(batch)
        for v,row in zip(batch,data):
            nums=list(map(int,row.split()))
            counts=[(*divmod(k,193),n) for k,n in zip(nums[::2],nums[1::2])]
            assert sum(n for x,y,n in counts)==total
            for a,b,w in bymask[v]:
                for x,y,n in counts:
                    result[0,a+x,b+y]+=w*n
    return result

def pooled(p,rows):
    # Candidate directed triangles ignore panel matching, retaining
    # a conjunction for every side not fixed by conditioning.
    options=defaultdict(set)
    for i,r in enumerate(rows):
        v=p[r['j']][r['l']:r['h']]
        for t,(x,y) in enumerate(zip(v,v[1:])):
            if any(m>>t&1 for m in r['masks']):
                options[x,y].add((i,t,0))
                options[y,x].add((i,t,1))
            else:options[x,y].add(None)
    assert all(len(s)==1 for s in options.values())
    events={}
    for x,y in options:
        if y<=x:continue
        for z in range(x+1,83):
            if (y,z) in options and (z,x) in options:
                events[x,y,z]=tuple(sorted((options[x,y]|options[y,z]|options[z,x])-{None}))
    return events

def verify(p,rows,tot,special):
    for rep in range(128):
        r=rng('exactcheck',rep)
        masks=[r.choice(row['masks']) for row in rows]
        q=witness(p,rows,masks,r)
        def which(ev):
            return {k for k,v in ev.items() if all((masks[i]>>t)&1==s for i,t,s in v)}
        assert which(special)==cycles(q).keys()
        arcs={(v[i],v[i+1]) for v,ix in zip(q,starts) for i in ix}
        assert which(tot)=={(x,y,z) for x,y in arcs if x<y for a,z in arcs if a==y and z>x and (z,x) in arcs}

def calculate(rows,tot,special,order):
    # Bit numbers stand for oriented cycles, not paths.
    allbits=(1<<len(tot))-1
    sbits=sum(1<<j for j,k in enumerate(tot) if k in special)
    affected=[0]*len(rows)
    ways=[]
    for i,r in enumerate(rows):
        tests=defaultdict(int)
        for j,ev in enumerate(tot.values()):
            for u,t,s in ev:
                if i==u:
                    tests[t,s]|=1<<j
                    affected[i]|=1<<j
        z=Counter()
        for m,w in zip(r['masks'],r['ways']):
            a=allbits
            for (t,s),bits in tests.items():
                if (m>>t)&1!=s:a&=~bits
            z[a]+=w
        ways.append(z)
    order=sorted(set(range(len(rows)))-set(order))+order
    states={(allbits,0,0):1}
    trace=[]
    for k,i in enumerate(order):
        rem=reduce(or_,[affected[j] for j in order[k+1:]],0)
        finished=allbits^rem
        if i==11 and not rem:
            states=finish(states,ways[i],sbits)
            trace.append((i,len(ways[i]),len(states)))
            break
        nxt=defaultdict(int)
        for (v,a,b),w in states.items():
            for mask,u in ways[i].items():
                live=v&mask
                closed=live&finished
                nxt[live&rem,a+bin(closed).count('1'),b+bin(closed&sbits).count('1')]+=u*w
            if len(nxt)>3000000:raise RuntimeError('state cap')
        states=nxt
        trace.append((i,len(ways[i]),len(states)))
        if len(ways[i])>1:print(trace[-1],flush=True)
    assert all(v==0 for v,a,b in states)
    return {(a,b):c for (v,a,b),c in states.items()},trace

def audit():
    st=time.perf_counter()
    p=load()
    rows,special=model(p)
    tot=pooled(p,rows)
    assert all(ev==tot[k] for k,ev in special.items())
    verify(p,rows,tot,special)
    print('events',len(tot),len(special),flush=True)
    tab,trace=calculate(rows,tot,special,[7,18,0,12,10,9,8,11])
    margin,alt=calculate(rows,special,special,[12,10,9,8,0,18,7,11])
    h=Counter()
    for (a,b),c in tab.items():h[b,b]+=c
    assert h==margin
    mass=prod(sum(row['ways']) for row in rows)
    assert sum(tab.values())==mass
    av=Fraction(sum(b*c for (a,b),c in tab.items()),mass)
    assert av==Fraction(json.loads((out/'weighted.json').read_text())['exactMean'])
    z=dict(mass=mass,trace=trace,alt=alt,distribution=sorted(tab.items()))
    ps={}
    for k in ['P','T','TgivenP']:
        q=Counter()
        for (a,b),c in tab.items():
            if k=='TgivenP' and a!=44:continue
            q[a if k=='P' else b]+=c
        n=sum(q.values())
        lo=sum(w for x,w in q.items() if x<=(44 if k=='P' else 15))
        z[k]=dict(le=lo,n=n,p=lo/n,mean=sum(w*x for x,w in q.items())/n)
        ps[k]=lo/n
        print(k,z[k],flush=True)
    z['adjusted']=holm(ps)
    z['seconds']=time.perf_counter()-st
    (out/'exact.json').write_text(json.dumps(z)+'\n')
    print(z['adjusted'],z['seconds'])
if __name__=='__main__':audit()
