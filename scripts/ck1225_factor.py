"""Exact symbolic transport sets, factoring window powers never observed in an orbit.

Each cube fixes or frees q_w modulo a public orbit length. Distinct lengths
are coprime, so CRT is a bijection to named window powers. A small decision
diagram counts the union of cubes without materializing millions of tuples.
"""
from ck1225_transport import *
import signal
def bounded_factor(maps,lens,cap=.5):
    def expired(signum,frame):raise TimeoutError('STAGE2_COUNT_WALL_CAP')
    old=signal.signal(signal.SIGALRM,expired);signal.setitimer(signal.ITIMER_REAL,cap)
    try:return factor_assignments(maps,lens,cap_seconds=cap)
    finally:signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,old)
def cube_count(cubes,domains):
    @lru_cache(None)
    def visit(rows,ds):
        if not rows:return 0
        if not ds:return 1
        if any(all(v is None for v in r)for r in rows):return math.prod(ds)
        free=tuple(sorted(set(r[1:]for r in rows if r[0]is None),key=repr));vals=sorted({r[0]for r in rows if r[0]is not None})
        total=(ds[0]-len(vals))*visit(free,ds[1:])
        for v in vals:
            rr=tuple(sorted(set(free)|{r[1:]for r in rows if r[0]==v},key=repr));total+=visit(rr,ds[1:])
        return total
    return visit(tuple(sorted(set(cubes),key=repr)),tuple(domains))
def factor_assignments(maps,lens,cap_seconds=30):
    tick=time.monotonic();n=len(maps);comp=forest(maps,sum(lens));sizes=[len(c['nodes'])for c in comp];types=sorted(set(lens));capacity={m:lens.count(m)*m for m in types};allocs=[]
    def alloc(i,remain,chosen):
        if i==len(comp):
            if not any(remain.values()):allocs.append(tuple(chosen))
            return
        for m in types:
            if sizes[i]<=m and sizes[i]<=remain[m]:remain[m]-=sizes[i];alloc(i+1,remain,chosen+[m]);remain[m]+=sizes[i]
    alloc(0,capacity.copy(),[]);cubes=set();details=[]
    for alloc0 in allocs:
        if time.monotonic()-tick>cap_seconds:raise RuntimeError('FACTORED_COUNT_TIME_BUDGET')
        per=[]
        for m in types:
            cc=[c for c,t in zip(comp,alloc0)if t==m]
            active=sorted({j for c in cc for row in list(c['relations'])+list(c['vectors'].values())for j,v in enumerate(row)if v})
            # A zero coefficient column means that window has no observed edge
            # in these orbits. Its power is genuinely free modulo m.
            rows=tuple(sorted({tuple(row[j]for j in active)for c in cc for row in c['relations']}));vv=kernel(rows,m,len(active));good=[]
            for q0 in vv:
                q=[0]*n
                for j,v in zip(active,q0):q[j]=v
                sets=[{sum(a*b for a,b in zip(v,q))%m for v in c['vectors'].values()}for c in cc]
                if any(len(v)!=len(c['nodes'])for v,c in zip(sets,cc)):continue
                if fits(sets,m,lens.count(m)):
                    pattern=[None]*n
                    for j,v in zip(active,q0):pattern[j]=v
                    good.append(tuple(pattern))
            per.append(good)
            if not good:break
        if len(per)!=len(types)or any(not v for v in per):continue
        for product in itertools.product(*per):cubes.add(tuple(itertools.chain.from_iterable(product)))
        details.append(dict(component_orbits=alloc0,pattern_counts=list(map(len,per))))
    ds=[m for m in types for _ in range(n)];total=cube_count(cubes,ds)
    return dict(admissible_count=total,assignment_bits=math.log2(total)if total else'-inf',moduli=types,window_count=n,cubes=[list(c)for c in sorted(cubes,key=repr)],component_sizes=sizes,orbit_allocations=len(allocs),feasible_allocations=details,seconds=time.monotonic()-tick)
def member(q,receipt):
    values=[v%m for m in receipt['moduli']for v in q]
    return any(all(a is None or a==b for a,b in zip(c,values))for c in receipt['cubes'])
def qa():
    from ck1225_transport_qa import brute
    rng=random.Random(1262529500);rows=[]
    for _ in range(100):
        ds=[rng.randrange(2,5)for _ in range(4)];cubes=[tuple(None if rng.randrange(3)==0 else rng.randrange(d)for d in ds)for _ in range(rng.randrange(1,10))]
        expected=sum(any(all(a is None or a==b for a,b in zip(c,v))for c in cubes)for v in itertools.product(*[range(d)for d in ds]));assert cube_count(cubes,ds)==expected
    for lens in [[5],[2,3],[1,4],[2,2,3],[3,4]]:
        size=sum(lens);order=math.lcm(*lens)
        for i in range(5):
            names=rng.sample(range(size),size);inv={v:j for j,v in enumerate(names)};mm=[]
            for w in range(2):
                t=permutation(lens,rng.randrange(order));mm.append({g:inv[t[names[g]]]for g in rng.sample(range(size),rng.randrange(1,size+1))})
            expected=brute(mm,lens);got=factor_assignments(mm,lens);assert got['admissible_count']==len(expected)
            assert all(member(q,got)==(q in expected)for q in itertools.product(range(order),repeat=2));rows.append(dict(lens=lens,case=i,assignments=len(expected)))
    dump('FACTOR_ORACLE1225',dict(status='PASS',cube_checks=100,independent_literal_naming_checks=len(rows),rows=rows));print('FACTOR_ORACLE PASS',flush=True)
def complete():
    clock('factor_count_completion');assert read(R/'FACTOR_ORACLE1225.json')['status']=='PASS';out=[]
    for group,lens0 in [('C83',[83]),('C41_42',[41,42]),('C27_28_28',[27,28,28]),('MULTIPLY',[1,82]),('TWO_CYCLE',None)]:
        path=G/f'outputs/fresh_{group}.json'
        if not path.exists():continue
        rows=read(path);rr=[]
        for r in rows:
            clock('factor:'+group);i=r['i'];a=read(ROOT/r['answer']['path']);mm=[{int(g):h for g,h in m.items()}for m in read(ROOT/r['packet']['path'])['maps']];p=G/f'outputs/factored_{group}_{i}.json'
            got=read(p)if p.exists()else None
            if got is None and r['admissible_count']is None and group!='TWO_CYCLE':
                try:got=bounded_factor(mm,a['lens'])
                except (RuntimeError,TimeoutError):pass
            if got is not None:
                assert got['admissible_count']>0 and member(a['window_powers'],got)
                if r['admissible_count']is not None:assert got['admissible_count']==r['admissible_count']
                if not p.exists():write(p,got)
                rr.append(dict(i=i,language=r['language'],admissible_count=got['admissible_count'],assignment_bits=got['assignment_bits'],set_receipt=pin(p)))
            else:rr.append(dict(i=i,language=r['language'],admissible_count=r['admissible_count'],assignment_bits=r.get('assignment_bits'),set_representation='Original finite enumeration and sealed maps; unresolved counts remain UNKNOWN at the Stage2 time limit.',original_receipt=pin(path)))
        write(G/f'outputs/factored_{group}.json',rr);counts=[r['admissible_count']for r in rr if r['admissible_count']is not None];rec=dict(group=group,total=len(rr),exact_counts=len(counts),unknown_counts=len(rr)-len(counts),count_range=[min(counts),max(counts)]if counts else None,bits_range=[math.log2(min(counts)),math.log2(max(counts))]if counts else None,receipt=pin(G/f'outputs/factored_{group}.json'));out.append(rec);dump('FACTOR_COUNTS_PROGRESS1225',dict(utc=utc(),rows=out));print('FACTORED',rec,flush=True)
    dump('FACTOR_COUNTS1225',dict(utc=utc(),rows=out,semantics='Exact finite assignment sets under free common glyph naming, symbolically factored at unobserved window/orbit coordinates. This refines countUNKNOWN without changing any sealed plant, fault or Eye verdict.'))
def resume():
    clock('factor_resume');assert read(R/'FACTOR_ORACLE1225.json')['status']=='PASS'
    dump('FACTOR_RESUME1225',dict(utc=utc(),code=pin(Path(__file__)),oracle=pin(R/'FACTOR_ORACLE1225.json'),old_helper_exit=130,old_helper_reaped=True,reason='Explicit tuple expansion exceeded its intended per-count duration. Exact factored cubes remove unobserved power coordinates without changing the model or any source recipe.',same_frozen_seeds=True,no_completed_input_overwrite=True,process_audit='An exact own-command pgrep selector failed because sysmond was unavailable; it returned no process list. The owned tool session was interrupted directly and reaped. No other process was inspected or signalled.'))
    progress=read(R/'VALIDATION_PROGRESS1225.json');assert len(progress['rows'])==6
    pil=read(G/'outputs/fresh_fault_TWO_CYCLE.json');detected={lang:sum(x['detected']for x in pil if x['language']==lang)for lang in ('EN','FI')};assert min(detected.values())>=18
    rows=[]
    for i in range(200):
        clock('factor_resume_case');lens=[1+i%41,82-i%41];lang=('EN','FI')[i%2];seed=1262576000+i;ip=G/f'inputs/fresh_TWO_CYCLE_{i}.json';ap=G/f'answers/fresh_TWO_CYCLE_{i}.json'
        if ip.exists():ct=read(ip)['ct'];a=read(ap);assert read(ip)['seed']==seed
        else:
            ct,a=plant(lang,seed,lens);write(ip,dict(ct=ct,maps=mapset(ct),language=lang,seed=seed));write(ap,a)
        mm=mapset(ct);p=G/f'outputs/factored_TWO_CYCLE_{i}.json';got=read(p)if p.exists()else None
        if got is None:
            try:got=bounded_factor(mm,lens)
            except (RuntimeError,TimeoutError):pass
        if got is not None:
            assert got['admissible_count']>0 and member(a['window_powers'],got)
            if not p.exists():write(p,got)
        inv={g:z for z,g in enumerate(a['names'])}
        for w,m in enumerate(mm):
            perm=permutation(lens,a['window_powers'][w]);assert all(perm[inv[g]]==inv[h]for g,h in m.items())
        rows.append(dict(i=i,language=lang,status='SURVIVES_EXACT_COUNT'if got else'SURVIVES_WITNESS_COUNT_UNKNOWN',admissible_count=got['admissible_count']if got else None,assignment_bits=got['assignment_bits']if got else None,packet=pin(ip),answer=pin(ap),counter=dict(method='Exact factored cubes'if got else'Stage2count time cap',receipt=pin(p)if got else None)))
    write(G/'outputs/fresh_TWO_CYCLE.json',rows);counts=[r['admissible_count']for r in rows if r['admissible_count']is not None]
    rec=dict(group='TWO_CYCLE',pilot=dict(detected=detected,status='PASS',receipt=pin(G/'outputs/fresh_fault_TWO_CYCLE.json')),plants=dict(total=200,survive=200,exact_counts=len(counts),unknown_counts=200-len(counts),count_range=[min(counts),max(counts)],bits_range=[math.log2(min(counts)),math.log2(max(counts))],receipt=pin(G/'outputs/fresh_TWO_CYCLE.json')))
    progress['rows'].append(rec);dump('VALIDATION1225',dict(utc=utc(),rows=progress['rows'],resume=pin(R/'FACTOR_RESUME1225.json'),same_frozen_inputs=True));print('RESUMED TWO_CYCLE',rec['plants'],flush=True)
    complete()
if __name__=='__main__':{'qa':qa,'complete':complete,'resume':resume}[sys.argv[1]]()
