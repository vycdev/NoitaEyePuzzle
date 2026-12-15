"""Exact sensitivity to deleting whole transitive groups of copied actions."""
from model import *

@lru_cache(None)
def kernel():
    k=C.CDLL(str(TMP/'errors.dylib'))
    p=C.c_char_p
    i=C.c_int
    k.sensitivity.argtypes=[i,p,p,p,i,i,p,i,i,C.c_double,C.c_void_p]
    k.physical.argtypes=[i,p,p,i,i,i,C.c_void_p,C.c_void_p]
    return k

@lru_cache(None)
def axes(frame):
    labels=d.j.components(d.edges(frame))
    groups=[]
    for tracks0 in tracks.coordinates(frame):
        axis={}
        for track in tracks0:
            for x,i in track.items():
                assert axis.setdefault(x,labels[i])==labels[i]
        assert sorted(axis)==list(range(min(axis),max(axis)+1))
        groups.extend(axis[k] for k in sorted(axis))
    assert len(set(groups))==len(groups)==51
    spans=[]
    for option in (tracks.basis(frame),d.runs(frame,2)):
        ranges=[]
        for p,a,q,b,n in option:
            u=groups.index(labels[p*d.N+a])
            assert all(labels[p*d.N+a+j]==labels[q*d.N+b+j]==groups[u+j] for j in range(n))
            ranges.append((p,a,q,b,n,u))
        spans.append(ranges)
    return groups,labels,spans

def materials(wire,decks,cell):
    stop,frame,inv=cell
    g=c.body(wire,frame)
    h=max(map(len,g))
    bar=d.bar(wire,decks[stop],frame)
    labels=C.create_string_buffer(9*h*16)
    good=C.create_string_buffer(h*(h+1))
    kernel().physical(len(g),bytes(map(len,g)),w.flat(g),stop,inv,bar,labels,good)
    Q=c.masks(stop,inv,h)
    pre,post,edges=tm.seam(g,bar,Q)
    assert pre[-1]==post[0]
    adj=bytes(e in edges[s] for s in range(h) for e in range(h+1))
    assert adj==good.raw
    buf=bytearray(len(labels))
    back=[[row.index(x) for x in range(83)] for row in Q]
    for p,row in enumerate(g):
        for t,x in enumerate(row):
            for j in range(min(t+1,16)):
                buf[(p*h+t)*16+j]=back[t-j][x]
    assert buf==labels.raw
    return (bytes(buf),adj),(labels.raw,good.raw)

def score(data,b,q,spans,rev,bound=51):
    out=(C.c_uint64*160)()
    result=kernel().sensitivity(len(b),*data,b,q,len(spans),w.flat(spans),rev,bound,30,out)
    assert result==0
    return dict(nodes=out[0],legal=out[1],classes=out[2],minimum=out[3],count=out[4],
                hist=list(out[5:57]),one=list(out[57:108])),list(out[108:])

def intervals(z,frame):
    conflicts=set()
    for p,a,q,b,n,u in axes(frame)[2][1]:
        for i,j in it.combinations(range(n),2):
            if (z[p][a+i]==z[p][a+j])!=(z[q][b+i]==z[q][b+j]):
                conflicts.add((u+i,u+j))
    return sorted(conflicts,key=lambda x:x[1])

def reduced(frame,drop):
    groups,labels,spans=axes(frame)
    lost={groups[u] for u in drop}
    return [(i,j) for i,j in d.edges(frame) if labels[i] not in lost]

def audit(wire,decks,cell,rule,code,minimum,selected=None):
    stop,frame,inv=cell
    h=max(map(len,wire))-frame
    tr,_=calendar(decode(code,rule[-1]),bins2(stop,h,rule))
    z=d.undo(wire,cell,tr)
    assert not c.failures(z,d.bar(wire,decks[stop],frame))
    conflicts=intervals(z,frame)
    # Independent finite hitting search using the shortest uncovered interval.
    @lru_cache(None)
    def cover(todo):
        if not todo:return ()
        i,j=min(todo,key=lambda x:x[1]-x[0])
        return min(((x,)+cover(tuple((a,b) for a,b in todo if not a<=x<=b))
                    for x in range(i,j+1)),key=len)
    points=cover(tuple(conflicts))
    assert len(points)==minimum
    if selected is not None:points=(selected,)
    assert all(any(a<=x<=b for x in points) for a,b in conflicts)
    E=reduced(frame,points)
    assert d.check_slots(z,E,2)
    assert c.replay(wire,decks,cell,tr,z,ranges=[])['bars']==0 or frame==3
    return list(points)

def tiny():
    r=rng('missing')
    stats=Counter()
    for h in range(4,11):
        for rep in range(8):
            # Two overlaps on a common axis of three synchronous tracks.
            q=3
            b=bytes(r.randrange(q) for i in range(h))
            data=bytes(r.randrange(4) for _ in range(3*h*16))
            adj=bytes(int((e==h or e>=s+2) and r.random()<.85)
                      for s in range(h) for e in range(h+1))
            simple=[(0,0,1,0,h,0),(1,0,2,0,h,0)]
            full=simple+[(0,0,2,0,h,0)]
            table=Counter()
            for tab in it.product(range(2,17),repeat=q):
                path,_=calendar(tab,b)
                stats['tables']+=1
                if all(adj[u*(h+1)+u+k] for u,k in Counter(path).items()):
                    table[tuple(path)]+=1
            hist=[0]*52
            one=[0]*51
            for path,mult in table.items():
                z=[[data[(p*h+i)*16+i-s] for i,s in enumerate(path)] for p in range(3)]
                for n in range(h+1):
                    good=[]
                    for points in it.combinations(range(h),n):
                        seq=(-1,)+points+(h,)
                        if all(len(set(zip(z[p][i+1:j],z[t][i+1:j])))==len(set(z[p][i+1:j]))==len(set(z[t][i+1:j]))
                            for i,j in zip(seq,seq[1:]) for p,t in it.combinations(range(3),2)):
                            good.append(points)
                    if good:
                        hist[n]+=mult
                        if n==1:
                            for pt, in good:one[pt]+=mult
                        break
            for i,spans in enumerate((simple,full)):
                rec,_=score((data,adj),b,q,spans,i)
                assert rec['hist']==hist and rec['one']==one and rec['legal']==sum(hist)
            stats['cases']+=1
            stats['paths']+=len(table)
            stats['legal']+=sum(hist)
    return stats

def run(wire,decks,cell,full):
    stop,frame,inv=cell
    t=time.process_time()
    h=max(map(len,wire))-frame
    data=materials(wire,decks,cell)[0]
    totals=[]
    for rule in RULES:
        b=bins(stop,h,rule)
        x,samples=score(data,b,rule[-1],axes(frame)[2][0],0,51 if full else 52)
        k=x['minimum']
        if k==1:
            assert sum(x['one'])>=x['count']
            for j,v in enumerate(x['one']):
                assert bool(v)==bool(samples[j])
        else:assert not any(x['one'])
        if not full:x['hist']=x['hist'][:k+1]
        x.update(rule=name(rule))
        totals.append((x,samples))
    return totals,time.process_time()-t

def main(eyes,begin,stop,complete):
    t=time.process_time()
    start=time.monotonic()
    arm='eyes' if eyes else 'controls'
    rows=preflight()
    saved=read('errors_'+arm) if begin else dict(packets=[],cpu=0,wall=0)
    check=saved['tiny'] if begin else tiny()
    print(check,flush=True)
    ref=read(arm)['packets']
    packets=saved['packets']
    assert len(packets)==begin
    tags=[('eyes',rows,w.DECKS)] if eyes else list(controls(rows))
    for pi in range(begin,stop):
        tag,wire,decks=tags[pi]
        packet=ref[pi]
        cases=[]
        for ci,cell in enumerate(d.CELLS):
            old=packet['cases'][ci]
            if 'alias' in old or not old['legal']:
                cases.append(dict(alias=old.get('alias'),cell=cell,minimum=None,skipped=not old['legal']))
                continue
            pairs,dt=run(wire,decks,cell,complete)
            minimum=min(x['minimum'] for x,_ in pairs)
            witnesses={}
            for (x,samples),rule in zip(pairs,RULES):
                if x['minimum']==minimum and minimum<=51:
                    j=next(k for k,v in enumerate(samples) if v)
                    witnesses[name(rule)]=audit(wire,decks,cell,rule,samples[j],minimum)
                    if not complete:break
            cases.append(dict(cell=cell,minimum=minimum,cpu=dt,witnesses=witnesses,rules=[x for x,_ in pairs]))
            print(tag,cell,minimum,round(dt,2),round(time.process_time()-t,2),flush=True)
            assert saved['cpu']+time.process_time()-t<(1200 if eyes else 344)
        packets.append(dict(tag=tag,cases=cases))
        save('errors_'+arm,dict(packets=packets,tiny=check,cpu=saved['cpu']+time.process_time()-t,
                                wall=saved['wall']+time.monotonic()-start))

if __name__=='__main__':main(sys.argv[1]=='eyes',int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]=='full')
