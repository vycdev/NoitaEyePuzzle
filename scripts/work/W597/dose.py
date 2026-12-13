from sensitivity import *

doses=[0,1,4,8,12,16,20,24]
def propose(base,r):
    arms=[[v.copy() for v in base] for _ in range(2)]
    used=set()
    placements=[]
    maps=[]
    for v,f in zip(base,free):
        d=defaultdict(list)
        for t in f:d[v[t]].append(t)
        maps.append(dict(d))
    targets=[set(s) for s in starts]
    for attempt in range(1,10001):
        js=r.sample(range(9),3)
        if any(not targets[j] for j in js):continue
        common=[sorted(maps[j].keys() & maps[k].keys()) for j,k in zip(js,js[-1:]+js[:-1])]
        if not all(common):continue
        xyz=[r.choice(ls) for ls in common]
        triple=tuple(sorted(xyz))
        if len(set(xyz))<3 or triple in used:continue
        moves=[]
        for i,j in enumerate(js):
            a,b=xyz[i],xyz[(i+1)%3]
            u,w=r.choice(maps[j][a]),r.choice(maps[j][b])
            valid=sorted(t for t in targets[j] if u not in (t,t+1) and w not in (t,t+1))
            if not valid:break
            t=r.choice(valid)
            updates=[]
            for arm in [0,1]:
                v=arms[arm][j].copy()
                x,y=(w,u) if arm and i==2 else (u,w)
                if v[t]==v[x] or v[t+1]==v[y]:break
                v[t],v[t+1],v[x],v[y]=v[x],v[y],v[t],v[t+1]
                if not clean(v):break
                updates.append(v)
            if len(updates)<2:break
            moves.append((j,t,u,w,updates))
        if len(moves)<3:continue
        used.add(triple)
        placements.append([xyz,[(j,t,u,w) for j,t,u,w,_ in moves]])
        for j,t,u,w,updates in moves:
            for arm in [0,1]:arms[arm][j]=updates[arm]
            for k in (t,t+1,u,w):
                x=base[j][k]
                maps[j][x].remove(k)
                if not maps[j][x]:del maps[j][x]
                targets[j].difference_update([k-1,k])
        if len(placements) in doses:
            yield len(placements),placements,arms,attempt
        if len(placements)==max(doses):return
    if len(placements)<max(doses):
        for d in doses:
            if d>len(placements):yield d,placements,arms,10000

def check(base,placements,q,arm):
    seen=set()
    locked=set()
    replica=[v.copy() for v in base]
    for xyz,moves in placements:
        assert len({j for j,t,u,w in moves})==len(set(xyz))==3
        assert tuple(sorted(xyz)) not in seen
        seen.add(tuple(sorted(xyz)))
        for i,(j,t,u,w) in enumerate(moves):
            assert t in starts[j]
            for k in [t,t+1,u,w]:
                assert k in free[j] and (j,k) not in locked
                locked.add((j,k))
            dest=[xyz[i],xyz[(i+1)%3]]
            if arm==1 and i==2:dest.reverse()
            assert q[j][t:t+2]==dest
            for k in [u,w]:
                slot=t+dest.index(base[j][k])
                assert base[j][slot]!=base[j][k]
                replica[j][slot]=base[j][k]
                replica[j][k]=base[j][slot]
    assert q==replica
    return verify(q,base,0)

def run():
    st=time.perf_counter()
    p=load()
    records=[]
    for i in range(128):
        base=shuffle(p,rng('dosebase',i))
        ref=[r[0] for r in generate(p,0,f'doseref-{i}',199)]
        def summarize(q,placements,arm):
            t,f,u=check(base,placements,q,arm)[:3]
            return [t,f,u,1+sum(v>=t for v in ref)]
        observed=summarize(base,[],0)
        row=[[0,0,0,observed,observed]]
        for d,placements,arms,tries in propose(base,rng('doseedit',i)):
            row.append([d,len(placements),tries,*[summarize(q,placements,arm) for arm,q in enumerate(arms)]])
        assert [x[0] for x in row]==doses
        records.append(row)
        if i%16==15:print(i+1,tries,len(placements),time.perf_counter()-st,flush=True)
    z=dict(records=records)
    for d,group in zip(doses,zip(*records)):
        n=[r[1] for r in group]
        report=z[d]=dict(achieved=statistics.mean(n),minimum=min(n),full=n.count(d))
        for k,label in [(3,'cyclic'),(4,'transitive')]:
            report[label]=dict(means=[statistics.mean(r[k][i] for r in group) for i in range(3)],
                               calls=sum(r[k][3]<=10 for r in group))
        delta=[r[3][0]-r[4][0] for r in group]
        report['difference']=[statistics.mean(delta),statistics.stdev(delta)]
        print(d,report)
    z['seconds']=time.perf_counter()-st
    (out/'dose.json').write_text(json.dumps(z)+'\n')
    print(z['seconds'])
if __name__=='__main__':run()
