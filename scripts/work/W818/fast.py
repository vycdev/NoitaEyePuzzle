"""Counts by periodic cycle and minimum distinct nominal holds."""
from timing import *

def measure(d,h,budget=3):
    fn=lib().timing
    fn.argtypes=[C.c_double,C.c_void_p,C.c_void_p]
    out=(C.c_uint64*8)()
    buf=C.create_string_buffer(2*h)
    tic=time.process_time()
    status=fn(budget,buf,out)
    if status==-1:return None,()
    a=list(buf.raw[:h]) if out[0] else None
    b=list(buf.raw[h:])
    if a:
        c.check_path(a,h)
        assert rhythm.bits(a)[:-out[0]]==rhythm.bits(a)[out[0]:]
    c.check_path(b,h)
    steps=list(Counter(b).values())
    assert len(set(steps[:-1]))+int(not any(x>=steps[-1] for x in steps[:-1]))==out[4]
    return dict(period=dict(period=out[0],ways=out[1]+(out[2]<<64),projections=out[3]) if a else None,
                menu=dict(minimum=out[4],menus=out[5],menu_paths=out[6]+(out[7]<<64)),
                cpu=time.process_time()-tic,projection=d),(a,b)

def tiny():
    r=rng('short timing')
    counts=Counter()
    for h in range(5,16):
        for inv in (0,1):
            for _ in range(6):
                n=r.choice([3,5,7])
                stop=r.randrange(100)
                q=c.generic(stop,inv,h,n,n-1)
                b=r.randrange(n)
                tr,_=c.uneven(h,r)
                g=[[q[s][(t+b+1)%n] for t,s in enumerate(tr)] for j in range(3)]
                lo=r.randrange(0,h-2)
                end=r.randrange(lo+2,h)
                spans=[(0,lo,1,lo+1,end-lo),(1,lo,2,lo,end-lo+1)]
                d=raw(g,spans,stop,inv,b,n=n)
                v,(a,m)=measure(d,h)
                paths=Counter()
                periods=Counter()
                menus=Counter()
                for mask in range(1<<(h-1)):
                    cuts=[0]+[j for j in range(1,h) if mask>>(j-1)&1]+[h]
                    steps=[u-s for s,u in zip(cuts,cuts[1:])]
                    if min(steps[:-1],default=2)<2:continue
                    counts['trials']+=1
                    path=tuple(s for s,e in zip(cuts,cuts[1:]) for _ in range(e-s))
                    z=[[q[s].index(x) for x,s in zip(row,path)] for row in g]
                    if c.failures(z,b) or not ok(z,spans,set()):continue
                    counts['accepted']+=1
                    paths[path[lo:end+1]]+=1
                    bits=rhythm.bits(path)
                    for p in range(2,h):
                        if bits[p:]==bits[:-p]:periods[p]+=1
                    for menu in {frozenset(steps[:-1]+[x]) for x in range(max(2,steps[-1]),17)}:
                        menus[menu]+=1
                assert sum(paths.values())==d['ways'] and paths.keys()==unpack(d)
                if periods:
                    assert v['period']['period']==min(periods) and v['period']['ways']==periods[min(periods)]
                else:assert v['period'] is None
                k=min(map(len,menus))
                u=[x for menu,x in menus.items() if len(menu)==k]
                assert v['menu']==dict(minimum=k,menus=len(u),menu_paths=sum(u))
                counts['cases']+=1
    return counts

def run():
    t=time.process_time()
    test=tiny()
    prep=time.process_time()-t
    print(test,prep,flush=True)
    ref=json.loads((OUT/'count_split.json').read_text())['packets']
    single=json.loads((OUT/'single.json').read_text())['cases']
    data=[]
    rows=inputs()
    aliases={}
    for d,(tag,wire,decks) in zip(ref,list(controls(rows))+[('eyes',rows,w.DECKS)]):
        assert tag==d['tag']
        tic=time.process_time()
        cases=[]
        for cell,rec in zip(CELLS,d['cases']):
            if not rec['status']:continue
            opts={None:rec['ways']}
            for r in single:
                if r['tag']==tag and r['cell']==list(cell):
                    opts.update({i:x for i,x in enumerate(r['counts']) if x})
            for pos,ways in opts.items():
                key=('heads' if tag.startswith('heads') else tag,cell,pos)
                if key not in aliases:
                    proj=project(wire,decks,cell,pos,budget=10 if tag=='eyes' else 1.5)
                    assert proj['ways']==ways
                    v,paths=measure(proj,max(map(len,wire))-cell[1],budget=50 if tag=='eyes' else 1.5)
                    assert v
                    aliases[key]=(v,paths,tag)
                v,paths,orig=aliases[key]
                for tr in paths:
                    if tr is None:continue
                    if pos is None:assert replay(wire,decks,cell,tr,2)
                    else:verify(wire,decks,cell,tr,pos)
                cases.append(dict(cell=cell,exception=pos,source=orig,**v))
                if tag==orig:print(tag,cell,pos,v['projection']['projections'],v['period'],v['menu'],round(v['cpu'],2),flush=True)
        data.append(dict(tag=tag,cases=cases,cpu=time.process_time()-tic))
        save('fast',dict(tiny=test,prep=prep,packets=data,cpu=time.process_time()-t))
if __name__=='__main__':run()
