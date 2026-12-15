"""All draw positions and least width. Search the two free ends separately."""
from proof import *
import proof
import batch
LIB="wider"
batch.TMP=TMP

@lru_cache(None)
def kernel():
    a=tm.lib(LIB)
    p=C.c_char_p
    i=C.c_int
    a.rebuild.argtypes=[i,p,p,i,p,i,i,i,i,C.c_double,C.c_void_p]
    a.prepare_wide.argtypes=[i,i,p,i]
    a.decision.argtypes=[i,p,C.c_void_p,C.c_void_p,C.c_double]
    # Both linked projection implementations retain internal arrays.
    proof.lib=lambda:a
    return a

def prepare(g,bar,Q,proj,by_split):
    pre,post,edges=tm.seam(g,bar,Q)
    assert pre[-1]==post[0]
    h=len(Q)
    edge=bytes(e in edges[s] for s in range(h) for e in range(h+1))
    return kernel().prepare_wide(h,proj['last'],edge,int(by_split))

def test(b,b2,stats):
    assert b==b2
    answers=[]
    for i,seq in enumerate((b,b2)):
        tab=C.create_string_buffer(84)
        v=(C.c_uint64*3)()
        status=kernel().decision(i,seq,tab,v,10)
        assert status>=0,(i,stats,max(b)+1)
        stats['nodes'+str(i)]+=v[0]
        stats['seen'+str(i)]+=v[1]
        answers.append((calendar(tab.raw,b)[0],tab.raw.count(0)) if status else None)
    assert bool(answers[0])==bool(answers[1])
    stats['rules']+=1
    return [ans[0] for ans in answers if ans]

def tiny():
    kernel()
    r=rng('wider')
    stats=Counter()
    for h in range(6,14):
        for inv,k in it.product([0,1],range(6)):
            stop=r.randrange(100)
            n=7
            bar=r.randrange(n)
            j=r.randint(1,n-1)
            Q=c.generic(stop,inv,h,n,n-1)
            tr,_=c.uneven(h,r)
            g=[[Q[s][(t+bar+1)%n] for t,s in enumerate(tr)] for p in (0,1)]
            spans=[(0,1,1,3,h-4)]
            proj=tm.raw(g,spans,stop,inv,bar,n=n,name=LIB)
            assert proj['ways']
            prepare(g,bar,Q,proj,False)
            for q,m in it.product(range(1,4),'RF'):
                rule=(j,m,q)
                b=bins(stop,h,rule,n)
                got=test(b,bins2(stop,h,rule,n),stats)
                passes=set()
                for tab in it.product(range(2,17),repeat=q):
                    path,_=calendar(tab,b)
                    z=[[Q[s].index(x) for x,s in zip(row,path)] for row in g]
                    if holes.ok(z,spans,set()) and not c.failures(z,bar):
                        passes.add(tuple(path))
                    stats['tables']+=1
                assert bool(passes)==bool(got) and all(tuple(x) in passes for x in got)
                stats['positive']+=bool(passes)
    assert 0<stats['positive']<stats['rules']
    return stats

def build(wire,decks,cell,x,exception=None):
    kernel()
    stop,frame,inv=cell
    g=c.body(wire,frame)
    h=max(map(len,g))
    bar=d.bar(wire,decks[stop],frame)
    if exception is None:
        a=rebuild(wire,cell,bar)
        assert a['ways']==x['ways']
        p=tm.raw(g,d.runs(frame,2),stop,inv,bar,budget=30,name=LIB)
        assert p['projections']==a['n'] and p['ways']==a['ways']
    else:
        p=tm.project(wire,decks,cell,exception,name=LIB)
        assert p['ways']==x
    nodes=prepare(g,bar,c.masks(stop,inv,h),p,exception is None)
    return dict(projections=p['projections'],nodes=nodes,ways=p['ways'])

def check_single(wire,decks,cell,winners,details):
    stop,frame,inv=cell
    h=max(map(len,wire))-frame
    g=c.body(wire,frame)
    blocked=d.bar(wire,decks[stop],frame)
    groups,reduced=holes.locations(frame)
    totals,examples,stats=batch.evaluate(g,reduced,groups,stop,inv,blocked,budget=30)
    # Independent forward check of every single-exception count.
    forward,trs=holes.run_single('single',g,d.runs(frame,1),groups,stop,inv,blocked,budget=30)
    assert forward and totals==forward['counts']
    rec={}
    for i,n in enumerate(totals):
        if not n:continue
        for tr in (examples[i],trs[i]):
            assert holes.verify(wire,decks,cell,tr,i)
        summary=build(wire,decks,cell,n,i)
        good=[]
        for rule in winners:
            pair=test(bins(stop,h,rule),bins2(stop,h,rule),details)
            if pair:
                for tr in pair:assert holes.verify(wire,decks,cell,tr,i)
                good.append(rule)
        rec[i]=dict(**summary,hits=good)
    return rec

def cell_search(wire,decks,cell,x,best):
    tic=time.process_time()
    info=build(wire,decks,cell,x)
    stop,frame,inv=cell
    h=max(map(len,wire))-frame
    stats=Counter()
    endpoints=list(it.product((1,82),'RF'))
    unresolved=set(endpoints)
    found=[]
    levels=[]
    paths={}
    for q in range(1,84):
        full=q<=max(best,6)
        arms=list(it.product(range(1,83),'RF')) if full else sorted(unresolved)
        if not arms:break
        hits=[]
        for j,m in arms:
            rule=(j,m,q)
            pair=test(bins(stop,h,rule),bins2(stop,h,rule),stats)
            if not pair:continue
            if (j,m) in unresolved:unresolved.remove((j,m))
            hits.append(rule)
            for tr in pair:
                if tuple(tr) not in paths:
                    paths[tuple(tr)]=verify(wire,decks,cell,tr)
        if hits:
            best=min(best,q)
            found.extend(hits)
        levels.append([q,len(arms),len(hits)])
    single=check_single(wire,decks,cell,found,stats) if found else {}
    return dict(cell=cell,**info,levels=levels,hits=found,unknown_above83=sorted(unresolved),
                replays=len(paths),single=single,stats=stats,cpu=time.process_time()-tic),best

def run(eyes):
    start=time.monotonic()
    t=time.process_time()
    rows=preflight()
    arm='eyes' if eyes else 'controls'
    checks=tiny() if not eyes else read('wider_controls')['tiny']
    print('checks',checks,flush=True)
    ref=read(arm)['packets']
    packets=[]
    aliases={}
    tags=[('eyes',rows,w.DECKS)] if eyes else list(controls(rows))
    for (tag,wire,decks),packet in zip(tags,ref):
        assert tag==packet['tag']
        cases=[]
        best=84
        for x in packet['cases']:
            if not x['ways']:continue
            cell=tuple(x['cell'])
            if 'alias' in x:
                origin=x['alias']
                first=aliases[origin,cell]
                cases.append(dict(alias=origin,cell=cell))
                best=min([best]+[rule[2] for rule in first['hits']])
                continue
            rec,best=cell_search(wire,decks,cell,x,best)
            aliases[tag,cell]=rec
            cases.append(rec)
            print(tag,cell,best,rec['levels'][-1],len(rec['hits']),len(rec['single']),round(rec['cpu'],2),flush=True)
            assert time.process_time()-t<(950 if eyes else 330)
        packets.append(dict(tag=tag,cases=cases,minimum=best if best<=83 else None))
        save('wider_'+arm,dict(packets=packets,tiny=checks,cpu=time.process_time()-t,wall=time.monotonic()-start))

if __name__=='__main__':
    run(sys.argv[1]=='eyes')
