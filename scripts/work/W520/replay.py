"""Independent geometry, physical reconstruction, core equivalence and exhaustive witnesses."""
from collections import Counter, defaultdict
from itertools import combinations, product
import json,time
import screen as s


def rebuild():
    data=json.load(open('data/derived/messages.json'))['messages']
    out={}
    for name,m in data.items():
        p=name[0].upper()+name[-1]
        cells=defaultdict(dict)
        for r,line in enumerate(m['rows']):
            for c,v in enumerate(line):
                # lookup gives triangle parity and base-five exponent
                parity,e=(((0,2),(0,1),(1,0)),((0,0),(1,1),(1,2)))[r%2][c%3]
                key=(r//2,2*(c//3)+parity)
                assert e not in cells[key]
                cells[key][e]=v
        assert all(len(t)==3 for t in cells.values())
        vals=[sum(5**e*v for e,v in cells[k].items()) for k in sorted(cells)]
        assert vals==m['values']
        out[p]=vals[1:]
    return out


def geometry(b,width):
    fixed={p:[(0,24)] for p in s.P}
    for r in s.A:
        for p,span in zip(r['bodies'],r['coordinates']):
            fixed[p].append(tuple(span))
    free={p:[i for i in range(len(b[p])) if not any(a<=i<j for a,j in fixed[p])] for p in s.P}
    configs={}
    for r in s.A:
        alph=[]
        for p,(i,j) in zip(r['bodies'],r['coordinates']):
            x=b[p][i:j]
            alph.append({v:x.index(v) for v in x})
            assert [list(dict.fromkeys(x)).index(v) for v in x]==r['core_signature']
        for d in 'LR':
            legs=[]
            for p,(i,j) in zip(r['bodies'],r['coordinates']):
                if d=='L':
                    start=max([i-width]+[min(i,v) for u,v in fixed[p] if u<i])
                    ids=range(i-1,start-1,-1)
                else:
                    stop=min([len(b[p]),j+width]+[max(j,u) for u,v in fixed[p] if v>j])
                    ids=range(j,stop)
                legs.append((p,tuple(ids)))
            configs[r['id']+d]=(legs,*alph)
    return free,configs


def tokens(b,c):
    legs,*dicts=c
    return [[(i,d[b[p][i]]) for i in idx if b[p][i] in d]
            for (p,idx),d in zip(legs,dicts)]


def brute(x,y):
    # Enumerate both power sets with all physical embeddings.
    def subsets(a):
        h=defaultdict(list)
        for n in range(len(a)+1):
            for ix in combinations(range(len(a)),n):
                h[tuple(a[i][1] for i in ix)].append(ix)
        return h
    l,r=subsets(x),subsets(y)
    common=l.keys() & r.keys()
    best=max(map(len,common))
    paths=[]
    substring=physical=0
    for v in sorted(common):
        for a,b in product(l[v],r[v]):
            pairs=[(x[i][0],y[j][0],x[i][1]) for i,j in zip(a,b)]
            if len(v)==best and v: paths.append(pairs)
            if v and a[-1]-a[0]==b[-1]-b[0]==len(v)-1:
                substring=max(substring,len(v))
                if all(abs(t[0]-u[0])==abs(t[1]-u[1])==1 for t,u in zip(pairs,pairs[1:])):
                    physical=max(physical,len(v))
    return best,substring,physical,paths


def dp(x,y):
    a=[0]*(len(y)+1)
    streak=a[:]
    best=0
    for i in x:
        b=[0]
        run=[0]
        for j,k in enumerate(y):
            if i==k:
                b.append(a[j]+1)
                run.append(streak[j]+1)
                best=max(best,run[-1])
            else:
                b.append(max(a[j+1],b[-1]))
                run.append(0)
        a,streak=b,run
    return a[-1],best


def audit(b,cfg,free):
    table={}
    for k,c in cfg.items():
        x,y=tokens(b,c)
        a,d,h,paths=brute(x,y)
        u,v=[[t for i,t in seq] for seq in (x,y)]
        assert dp(u,v)==s.score(u,v)==(a,d)
        available=[Counter(m[b[p][i]] for i in free[p] if b[p][i] in m)
                   for (p,idx),m in zip(c[0],c[1:])]
        cap=sum((available[0]&available[1]).values())
        overlap=sum((Counter(u)&Counter(v)).values())
        mx=[0,0]
        if overlap>=2:
            for i,j in product(range(3,len(x)+1),range(3,len(y)+1)):
                l,f,g,_=brute(x[:i],y[:j])
                mx=[max(mx[0],l-f),max(mx[1],l-g)]
        table[k]=dict(widths=[len(idx) for p,idx in c[0]],bound=[len(x),len(y)],
                      overlap=overlap,pool=cap,lcs=a,substring=d,physical=h,paths=paths,
                      prefix_max=mx)
    return table


def replay_total(z,cfg):
    gains={}
    for k,c in cfg.items():
        if min(len(leg) for p,leg in c[0])<3: continue
        x,y=tokens(z,c)
        if min(len(x),len(y))>=3:
            a,d=dp([v for i,v in x],[v for i,v in y])
            gains[k]=a-d
    return gains


def histcheck(b,cfg,free,groups,receipt):
    for arm in ['N','order']:
        counts=Counter()
        for case in range(999):
            g=s.rng(arm,case)
            z={p:x[:] for p,x in b.items()}
            for p,idx in (free.items() if arm=='N' else groups):
                v=[b[p][i] for i in idx]
                while True:
                    g.shuffle(v)
                    for i,t in zip(idx,v): z[p][i]=t
                    if arm=='order' or not any(z[p][i]==z[p][i+1] for i in range(len(z[p])-1)): break
            for p in s.P:
                assert sorted(z[p])==sorted(b[p])
                assert all(z[p][i]==v for i,v in enumerate(b[p]) if i not in free[p])
            if arm=='order':
                for c in cfg.values():
                    for x,y in zip(tokens(b,c),tokens(z,c)):
                        assert [i for i,v in x]==[i for i,v in y]
                        assert sorted(v for i,v in x)==sorted(v for i,v in y)
            counts[str(sum(replay_total(z,cfg).values()))]+=1
        assert counts==receipt['hist'][arm]


def main():
    start=time.monotonic()
    b=rebuild()
    assert b==s.inputs()
    free,cfg=geometry(b,20)
    orig,sides,dup=s.design(b)
    assert free==orig
    for k,c in cfg.items():
        assert c[0]==sides[dup.get(k,k)][0]
    saved=json.loads((s.OUT/'screen.json').read_text())
    assert replay_total(b,cfg)==saved['gains']
    base=audit(b,cfg,free)
    histcheck(b,cfg,free,saved['groups'],saved)
    words=[t for n in range(6) for t in product(range(2),repeat=n)]
    for x,y in product(words,repeat=2):
        assert dp(x,y)==s.score(x,y)==brute(list(enumerate(x)),list(enumerate(y)))[:2]
    _,wide=geometry(b,200)
    full=audit(b,wide,free)
    complete=s.test(b,free,wide,'full|')
    assert complete['gains']==replay_total(b,wide)
    print(complete)
    for k,v in base.items():
        if min(v['widths']): print(k,v,'wide',full[k] if full[k]!=v else '=')
    controls=json.loads((s.OUT/'controls.json').read_text())
    for kind,rows in controls.items():
        for i,row in enumerate(rows):
            z=s.plant(b,free,sides,s.choose(sides),kind,i)
            assert replay_total(z,cfg)==row['gains']
            obs=sum(row['gains'].values())
            tails=[(1+sum(n for v,n in h.items() if int(v)>=obs))/1000 for h in row['hist'].values()]
            rep=any(len({p for k in pair for p,idx in cfg[k][0]})==4
                    for pair in combinations([k for k,g in row['gains'].items() if g],2))
            assert row['hit']==(rep and sorted(tails)[0]<=.025 and max(tails)<=.05)
    report=dict(primary=base,unlimited=full,wide_test=complete,binary_checks=len(words)**2)
    (s.OUT/'replay.json').write_text(json.dumps(report,indent=1)+'\n')
    print(time.monotonic()-start)


if __name__=='__main__': main()
