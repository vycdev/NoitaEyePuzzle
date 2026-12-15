"""Exact, independent decisions on the common schedule and all table entries."""
from model import *

def project(wire,cell,blocked,budget):
    stop,frame,inv=cell
    g=c.body(wire,frame)
    return tm.raw(g,d.runs(frame,2),stop,inv,blocked,budget=budget,name='calendar')

def masks(proj):
    n=proj['projections']
    arr=(C.c_uint64*(2*n))()
    native().export_marks(arr)
    for i in range(n):
        yield (arr[2*i]+(arr[2*i+1]<<64))<<proj['lo']

def cuts(x):
    while x:
        yield (x&-x).bit_length()-1
        x&=x-1

def gaps(proj,frame):
    # Keep every gap within c77..96, including optional starts.
    full=Counter()
    long=Counter()
    merged=0
    common=None
    for v in masks(proj):
        u=v<<frame
        marks=list(cuts((u&((1<<97)-1))>>77))
        assert set([0,5,10,15,19])<=set(marks)
        full[''.join(str(j-i) for i,j in zip(marks,marks[1:]))]+=1
        a=(u&((1<<59)-1)).bit_length()-1
        b=next(cuts(u>>59))+59
        assert a<58 and b>70
        long[str(a)+'-'+str(b)]+=1
        merged|=v
        common=(v if common is None else common&v)
    assert list(cuts(merged))==proj['possible'] and list(cuts(common))==proj['mandatory']
    return dict(raw_required=[x+frame for x in cuts(common)],gap_patterns=full,
                long_hold=long,raw_possible=[x+frame for x in cuts(merged)])

def test_codes(wire,decks,cell,b,q,codes):
    paths={}
    single=Counter()
    for code in codes:
        tab=decode(code,q)
        tr,clip=calendar(tab,b)
        assert partial(tab,b,tr)==code
        path=tuple(tr)
        if path not in paths:
            paths[path]=verify(wire,decks,cell,tr)
        single.update({i:15**tab.count(0) for i in paths[path]['single']})
    return dict(distinct=len(paths),exception=single)

def run(eyes):
    rows=preflight()
    assert len(read('validation')['practice'])==48
    if eyes:
        assert len(read('controls')['packets'])==16
    native()
    start=time.monotonic()
    t=time.process_time()
    tags=[('eyes',rows,w.DECKS)] if eyes else list(controls(rows))
    archived=json.loads(Path('results/work/W818/count_split.json').read_text())
    reference=next(x['cases'] for x in archived['packets'] if x['tag']=='eyes')
    cache={}
    data=[]
    arm='eyes' if eyes else 'controls'
    budget=1800 if eyes else 600
    for tag,wire,decks in tags:
        tic=time.process_time()
        cases=[]
        for i,cell in enumerate(d.CELLS):
            stop,frame,inv=cell
            g=c.body(wire,frame)
            blocked=d.bar(wire,decks[stop],frame)
            h=max(map(len,g))
            d.check_prefix(wire,frame)
            banned=[p for p,row in enumerate(g) if c.masks(stop,inv,h)[0][blocked]==row[0]]
            key=(w.flat(g),cell,bool(banned))
            base=dict(cell=cell,bar=blocked,first_bar=banned)
            if key in cache:
                origin,rec,witness=cache[key]
                if witness:assert verify(wire,decks,cell,witness,exceptions=False)
                cases.append(dict(**base,alias=origin,ways=rec['ways'],legal=rec['legal'],tables=rec['tables']))
                continue
            # Forward split and independently derived comparison interval.
            m,tr=counts.one('split',wire,cell,blocked,budget=35)
            assert m['status'] in (0,1)
            rec=dict(**base,ways=m['ways'],legal=m['legal'],split_cpu=m['cpu'],rules={},tables=0)
            if eyes:
                old=reference[i]
                assert old['cell']==list(cell) and old['ways']==m['ways'] and old['legal']==m['legal']
            proj=None
            if tr:
                rec['unrestricted_witness']=verify(wire,decks,cell,tr,exceptions=False)
                proj=project(wire,cell,blocked,35)
                assert proj['ways']==m['ways']
                rec['projection']=proj
                if eyes:rec['shape']=gaps(proj,frame)
            # Directly enumerate the nominal rules even if the split count is zero.
            data0=pack(g,d.runs(frame,2),cell,blocked)
            for rule in RULES:
                q=rule[-1]
                b=bins(stop,h,rule)
                t0=time.process_time()
                plain,codes=solve(data0,b,q,0)
                fwd=time.process_time()-t0
                x=dict(direct=plain,cpu=fwd)
                if proj:
                    forced,again=solve(data0,b,q,0,proj)
                    mid,second=solve(data0,bins2(stop,h,rule),q,1)
                    assert again==second==codes
                    assert forced['tables']==mid['tables']==plain['tables']
                    x.update(forced=forced,projection=mid)
                else:assert not codes
                if codes:x.update(test_codes(wire,decks,cell,b,q,codes))
                rec['tables']+=plain['tables']
                rec['rules'][name(rule)]=x
                assert time.process_time()-t<budget
            cases.append(rec)
            cache[key]=tag,rec,tr
        print(tag,[(x['cell'],x['ways'],x['tables']) for x in cases if x['ways']],round(time.process_time()-tic,4),flush=True)
        data.append(dict(tag=tag,cases=cases,cpu=time.process_time()-tic))
        save(arm,dict(packets=data,cpu=time.process_time()-t,wall=time.monotonic()-start))

if __name__=='__main__':
    assert sys.argv[1] in ('eyes','controls')
    run(sys.argv[1]=='eyes')
