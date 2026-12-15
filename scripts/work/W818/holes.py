"""One exceptional tied group. Keep move ties and compare right across holes."""
from counts import *

ODD=((1,33,2,38,20),(6,61,8,62,29),(6,91,7,94,11),(7,38,8,37,25))

@lru_cache(None)
def locations(frame):
    groups=defaultdict(set)
    for i,k in j.components(edges(frame)).items():
        groups[k].add(i)
    choices=[sorted(g) for k,g in sorted(groups.items()) if len({x%2 for x in g})==2]
    assert len(choices)==85
    ix={i:k for k,g in enumerate(choices) for i in g}
    reduced=basis(frame)+[(p,a-frame,q,b-frame,n) for p,a,q,b,n in ODD]
    assert set(reduced)<=set(runs(frame,1))
    seq=[ix[p*N+a-frame+t] for p,a,q,b,n in ODD for t in range(n)]
    assert sorted(seq)==list(range(85))
    return choices,reduced

@lru_cache(None)
def methods():
    s=C.CDLL(str(TMP/'single.dylib'))
    o=C.CDLL(str(TMP/'omit.dylib'))
    o.init.argtypes=[C.c_char_p,C.c_int,C.c_int]
    assert o.init(w.flat(w.SPANS),15,48)>0
    i=C.c_int
    p=C.c_char_p
    common=[i,p,p,i,p,i,i,i,i,i]
    suffix=[p,C.c_double,C.c_void_p,C.c_void_p]
    s.singletons.argtypes=common+[i]+suffix
    o.omit.argtypes=common+suffix
    return s.singletons,o.omit

def run_single(route,g,spans,holes,stop,inv,blocked,alpha=83,maximum=16,budget=2.):
    h=max(map(len,g))
    n=len(holes)
    assert c.paths(h,maximum)<2**128
    args=(len(g),bytes(map(len,g)),w.flat(g),len(spans),w.flat(spans),alpha,stop,inv,maximum,blocked)
    f,r=methods()
    tic=time.process_time()
    counts=[]
    witnesses={}
    stats=Counter()
    if route=='single':
        ix={i:k for k,G in enumerate(holes) for i in G}
        group=bytes(ix[p*N+a+t] if (a-b)%2 else 255 for p,a,q,b,m in spans for t in range(m))
        tr=C.create_string_buffer(n*h)
        out=(C.c_uint64*(2*n+6))()
        if f(*args,n,group,budget,tr,out)<0:return None,{}
        for i in range(n):
            counts.append(out[2*i]+(out[2*i+1]<<64))
            if counts[-1]:witnesses[i]=list(tr.raw[i*h:(i+1)*h])
        stats.update(dict(zip(('nodes','bars','even','odd','comparisons','leaves'),out[2*n:])))
    else:
        assert route=='omit'
        for i,coords in enumerate(holes):
            flags=bytearray(len(g)*N)
            for x in coords:flags[x]=1
            tr=C.create_string_buffer(h)
            out=(C.c_uint64*7)()
            left=budget-(time.process_time()-tic)
            if left<=0 or r(*args,bytes(flags),left,tr,out)<0:return None,{}
            counts.append(out[0]+(out[1]<<64))
            if counts[-1]:witnesses[i]=list(tr.raw)
            stats.update(dict(zip(('nodes','tries','maps','bars','hits'),out[2:])))
    return dict(cpu=time.process_time()-tic,counts=counts,stats=stats),witnesses

def ok(z,spans,exception):
    for p,a,q,b,m in spans:
        pairs=[(z[p][a+t],z[q][b+t]) for t in range(m) if (a-b)%2==0 or p*N+a+t not in exception]
        if len(set(pairs))!=len({x for x,y in pairs}) or len(set(pairs))!=len({y for x,y in pairs}):
            return False
    return True

def verify(wire,decks,cell,tr,pos):
    stop,frame,inv=cell
    choices,reduced=locations(frame)
    z=undo(wire,cell,tr)
    blocked=bar(wire,decks[stop],frame)
    c.check_path(tr,max(map(len,z)))
    assert not c.failures(z,blocked) and extend(z,frame)
    check_prefix(wire,frame)
    holes=set(choices[pos])
    assert ok(z,runs(frame,1),holes) and ok(z,reduced,holes)
    assert not ok(z,runs(frame,1),set())
    rec=check_slots(z,edges(frame),1,holes=holes)
    assert rec
    for route in ROUTES:
        m,got=c.solve(route,c.body(wire,frame),runs(frame,2),stop,inv,blocked,fixed=tr)
        assert m['status']==1 and got==tr
    return rec

def tiny():
    r=rng('single-small')
    hist=Counter()
    for h in range(4,12):
        for limit in (3,7,16):
            for alpha,inv in it.product((3,7),(0,1)):
                stop=r.randrange(100)
                q=c.generic(stop,inv,h,alpha,alpha-1)
                spans=[(0,0,1,1,h-1),(0,0,2,0,h),(1,1,2,0,h-1)]
                holes=[(t,160+t+1,320+t) for t in range(h-1)]
                bar=r.randrange(alpha)
                for live in (True,False):
                    if live:
                        tr,_=c.uneven(h,r,2,limit)
                        g=[[q[s][(bar+t+1)%alpha] for t,s in enumerate(tr)] for p in range(3)]
                        t=r.randrange(1,h)
                        g[1][t]=r.randrange(alpha)
                    else:
                        g=[[r.randrange(alpha) for _ in range(h)] for p in range(3)]
                    expected=[0]*len(holes)
                    for mask in range(1<<(h-1)):
                        marks=[0]+[j for j in range(1,h) if mask>>(j-1)&1]+[h]
                        if any((b-a>limit or (b<h and b-a<2)) for a,b in zip(marks,marks[1:])):continue
                        path=[a for a,b in zip(marks,marks[1:]) for _ in range(b-a)]
                        hist['paths']+=1
                        z=[[q[s].index(x) for x,s in zip(row,path)] for row in g]
                        if not c.failures(z,bar):
                            for i,H in enumerate(holes):expected[i]+=ok(z,spans,H)
                    for method in ('single','omit'):
                        result,trs=run_single(method,g,spans,holes,stop,inv,bar,alpha,limit)
                        assert result['counts']==expected
                        for i,tr in trs.items():
                            z=[[q[s].index(x) for x,s in zip(row,tr)] for row in g]
                            assert not c.failures(z,bar) and ok(z,spans,holes[i])
                    hist['cases']+=1
                    hist['passes']+=sum(expected)
                    hist['menus']+=c.paths(h,limit)*len(holes)
    return hist

def practice():
    from practice import physical,inverse_positions
    rows=inputs()
    stats=Counter()
    for ix,cell in enumerate(CELLS):
        lang=('EN','FI')[ix%2]
        stop,frame,inv=cell
        B=w.DECKS[stop]
        b=c.bar(B,frame)
        r=rng('single-practice',lang,*cell)
        choices,reduced=locations(frame)
        text,_=w.packet(lang,frame,list(map(len,rows)),r)
        # Reserve one name for exactly one mixed-parity action group.
        A=len(w.book(lang)[1])
        pos=r.randrange(len(choices))
        for row in text:
            for t,x in enumerate(row):
                if t+frame>=33 and x==A-2:row[t]=0
        for i in choices[pos]:text[i//N][i%N]=A-2
        for _ in range(1000):
            key=w.nc.make_key('NC100',A,r)
            key['odd']=key['slots'][:]
            key['odd'][A-2]=r.choice(sorted(set(range(83))-set(key['slots'])))
            z=physical(text,B,key)
            if c.failures(z,b) or ok(z,runs(frame,1),set()):continue
            break
        else:raise RuntimeError('missing exceptional practice case')
        inverse_positions(text,B,key,z)
        assert ok(z,runs(frame,1),choices[pos])
        h=max(map(len,z))
        tr,_=c.uneven(h,r)
        g=w.print_cards(B,frame,z,83,[c.masks(stop,inv,h)[s] for s in tr])
        wire=[a[:frame]+b1 for a,b1 in zip(rows,g)]
        verify(wire,w.DECKS,cell,tr,pos)
        stats[lang]+=1
    return stats

def run(route):
    methods()
    t=time.process_time()
    rows=inputs()
    results=[]
    aliases={}
    for d,(tag,wire,decks) in zip(json.loads((OUT/'count_split.json').read_text())['packets'],
                                  list(controls(rows))+[('eyes',rows,w.DECKS)]):
        assert tag==d['tag']
        tic=time.process_time()
        for row,cell in zip(d['cases'],CELLS):
            assert row['status']>=0
            if row['status']==0:continue
            stop,frame,inv=cell
            b=bar(wire,decks[stop],frame)
            choices,reduced=locations(frame)
            key=('heads' if tag.startswith('heads') else tag,cell)
            if key not in aliases:
                aliases[key]=run_single(route,c.body(wire,frame),runs(frame,1) if route=='single' else reduced,
                                      choices,stop,inv,b,budget=60 if tag=='eyes' else (12 if route=='omit' else .5))
            m,trs=aliases[key]
            if m is None:
                rec=dict(tag=tag,cell=cell,status=-1)
            else:
                cases={pos:verify(wire,decks,cell,tr,pos) for pos,tr in trs.items()}
                rec=dict(tag=tag,cell=cell,status=int(bool(cases)),**m,witnesses=cases)
            print(route,tag,cell,rec['status'],len(trs),round(time.process_time()-tic,3),flush=True)
            results.append(rec)
        save(route,dict(cases=results,cpu=time.process_time()-t))
if __name__=='__main__':
    if sys.argv[1]=='tiny':
        t=time.process_time()
        test=tiny()
        print(test,flush=True)
        a=practice()
        print(a)
        save('single_tiny',dict(tiny=test,practice=a,cpu=time.process_time()-t))
    else:run(sys.argv[1])
