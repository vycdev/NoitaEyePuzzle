from sync import *

def design(tag):
    a=structure('interval')[1]
    byrow=tag.startswith('free')
    width=1 if tag.startswith('swap') else 2
    raw=[]
    for panel in range(9 if byrow else 1):
        for s,clocks in groupby(range(len(a)),key=lambda t:(panel,) if byrow and panel in a[t] else () if byrow else a[t]):
            if not s:continue
            g=list(clocks)
            if width==1:
                for t in range(int(tag[-1]),len(g)-1,4):raw.append((s,g[t:t+2]))
            else:
                parity=g[0]%2 if tag=='phase-local' else int(tag.endswith('odd'))
                times=[t for t in g[:-1] if t%2==parity]
                if times:raw.append((s,times))
    intact={(j,t) for s,g in raw for j in s for t in g} if width==2 else set()
    groups=[(s,g) for s,g in raw if len(g)>1]
    ix={(j,t+k):i for i,(s,g) in enumerate(groups) for j in s for t in g for k in range(width)}
    parts=[{i} for i in range(len(groups))]
    for (j,t),i in ix.items():
        u=ix.get((j,t+1))
        if u is not None:
            v=next(x for x in parts if i in x)
            w=next(x for x in parts if u in x)
            if v!=w:v.update(w);parts.remove(w)
    return width,groups,parts,ix,intact

def edge_bag(q):
    return Counter((j,v[i],v[i+1]) for j,(v,ix) in enumerate(zip(q,starts)) for i in ix)

def one(p,tag):
    w,groups,parts,ix,intact=design(tag)
    lines=[line([len(v),*v,len(f),*f]) for v,f in zip(p,free)]
    lines.append(line([w,len(parts)]))
    for part in parts:
        lines.append(line([len(part)]))
        for i in sorted(part):
            s,g=groups[i]
            lines.append(line([len(g),*g,len(s),*s]))
    for i in range(9999):
        seed=struct.unpack('>8I',hashlib.sha256(f'W597|{tag}|{i}'.encode()).digest())
        lines.append(line([int(i<128),*seed]))
    res=subprocess.run(['generated/work_W597/sync'],input=''.join(lines),capture_output=True,check=True,text=True)
    t=[];loss=[];changed=[];attempts=[]
    base=edge_bag(p)
    bins=defaultdict(list)
    for i,row in enumerate(res.stdout.splitlines()):
        a,b,c,d,k,*v=map(int,row.split())
        if i<128:
            q=[]
            for l in L:q.append(v[:l]);v=v[l:]
            assert not v and verify(q,p,0)[0]==a and k==sum((base-edge_bag(q)).values())
            for s,g in groups:
                def inventory(z):
                    return sorted(tuple(z[j][h:h+w] for j in s) for h in g)
                assert inventory(p)==inventory(q)
            assert all((j,h) in ix or x==q[j][h] for j,r in enumerate(p) for h,x in enumerate(r))
        loss.append(k);changed.append(c);attempts.append(d);t.append(a)
        bins[k//20*20].append(a)
    assert len(t)==9999
    retained=[]
    if w==2:
        labels=defaultdict(set)
        for j,i in intact:labels[tuple(p[j][i:i+2])].add(j)
        for x,y,z in cycles(p):
            if any(len(set(v))==3 for v in product(labels[x,y],labels[y,z],labels[z,x])):
                retained.append([x,y,z])
    return dict(T=tail(15,t),maxAttempt=max(attempts),intact=len(intact),retained=retained,changed=statistics.mean(changed),
                loss=statistics.mean(loss),bins={k:[len(v),sum(x<=15 for x in v),statistics.mean(v)] for k,v in sorted(bins.items())})
if __name__=='__main__':
    st=time.perf_counter()
    p=load()
    z={};ps={}
    for tag in ['phase-local','phase-even','phase-odd','free-even','free-odd','swap-0','swap-2']:
        r=z[tag]=one(p,tag)
        ps[tag]=r['T']['p']
        print(tag,r['changed'],r['loss'],r['T']['mean'],ps[tag],len(r['retained']),flush=True)
    z['adjusted']=holm(ps)
    z['seconds']=time.perf_counter()-st
    (out/'phase.json').write_text(json.dumps(z)+'\n')
    print(z['adjusted'],z['seconds'])
