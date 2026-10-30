"""Step 483: sealed geometry, exact coset completions, and synthetic calibration.

No raw Eye input, plaintext recovery, or target-derived tuning.
"""
import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
import ast, hashlib, itertools, json, random, sys, time
sys.dont_write_bytecode=True
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/w1_e2_coset_global_completion_20261030'
GEN=OUT/'generated'
K=(-5,1,2,8)
START='2026-10-30T04:24:49+00:00'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(name,obj):
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/name).write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')
def clock(stage):
    now=datetime.now(timezone.utc)
    elapsed=(now-datetime.fromisoformat(START)).total_seconds()
    row={'stage':stage,'utc':now.isoformat(),'charged_awake_seconds':elapsed,'remaining_seconds':10800-elapsed}
    with (OUT/'CLOCK.jsonl').open('a') as f: f.write(json.dumps(row)+'\n')
    assert elapsed<10800, 'task time limit'
    return row
def stage0():
    GEN.mkdir(exist_ok=True,parents=True)
    clock('stage0 before inputs')
    base=ROOT/'results/coset_finite_cycle_certificates_20261029'
    source=(base/'run210.py').read_text()
    # Execute only the original bounded reader, replacing its return so that the
    # geometry is retained. All pin, index, count and injection checks are intact.
    tree=ast.parse(source)
    fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='target_reader')
    assert ast.unparse(fn.body[-1])=='return ms'
    fn.body[-1]=ast.Return(value=ast.Name(id='objs',ctx=ast.Load()))
    ast.fix_missing_locations(fn)
    pins=ast.literal_eval(next(x.value for x in tree.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='PINS' for t in x.targets)))
    namespace={'Path':Path,'digest':sha,'PINS':pins,'json':json}
    exec(compile(ast.Module(body=[fn],type_ignores=[]),'<210 bounded reader, metadata return>','exec'),namespace)
    records=namespace['target_reader']()
    # Seal arrows and support sets; never print or use them until Stage 4.
    sealed=GEN/'ARROWS_SEALED.json'
    sealed.write_text(json.dumps([r['arrows'] for r in records],separators=(',',':'))+'\n')
    metadata=[{k:v for k,v in r.items() if k!='arrows'} for r in records]
    overlaps=[]
    for a,b in itertools.combinations(metadata,2):
        overlaps.append({'maps':[a['id'],b['id']],
          'W1':max(0,min(a['end'],b['end'])-max(a['start'],b['start'])),
          'E2':max(0,min(a['other_end'],b['other_end'])-max(a['other_start'],b['other_start']))})
    geometry={'indexing':'zero-based c1, original c index minus one; half-open intervals; detector cuts W1=24 E2=24',
      'passages':metadata,'overlaps':overlaps,'domain_sizes':[20,21,22,20],
      'range_sizes':[20,21,22,20], 'exponents':K,'N':83,
      'pins':{'MAPS.json':pins['MAPS.json'],'reader':sha(base/'run210.py'),'component_code':sha(base/'finite210.py'),
              'support_generator':sha(ROOT/'scripts/passage_map_group_structure_20261029.cjs')}}
    save('GEOMETRY.json',geometry)
    save('ARROW_SEAL.json',{'sha256':sha(sealed),'bytes':sealed.stat().st_size,'path':str(sealed.relative_to(ROOT)),
      'decoded_records':[1,2,3,4],'opened_after_stage0':False,
      'reader':'210 original bounded reader via AST; only final return changed from maps to records',
      'receipt_preview_limitation':'An initial 80-line preview of DETECTOR_REPLAY.json exposed six arrows of unrelated A (E4/W4), before this reader. No W1/E2 arrows printed. This is not an unexposed-target claim.'})
    save('SCOPE.json',{'start_utc':START,'cap_seconds':10800,'workers':1,'priority':'nice 10',
      'owned_paths':[str(OUT.relative_to(ROOT)),str(Path(__file__).relative_to(ROOT)), 'notes/W1_E2_COSET_GLOBAL_COMPLETION_20261030.md','notes/IDEAS.md','data/research-map.json','research-map.html'],
      'prohibited_running_step_paths':[482,475,469,471,473],
      'pending_policy':'Do not open pending rows for explicitly prohibited running steps; record this exception.'})
    clock('stage0 checkpoint')
    print(json.dumps(geometry,indent=2))

def power(g,k):
    if k<0:
        inv=[0]*len(g)
        for x,y in enumerate(g): inv[y]=x
        g=inv; k=-k
    p=list(range(len(g)))
    for _ in range(k): p=[g[x] for x in p]
    return p
def plant(h,g,domains):
    return [{x:h[power(g,k)[x]] for x in d} for k,d in zip(K,domains)]
def verify(ms,n,h,g,cycle=False):
    assert sorted(h)==sorted(g)==list(range(n))
    if cycle:
        x=0; seen=set()
        while x not in seen: seen.add(x); x=g[x]
        assert len(seen)==n and x==0
    assert all(h[power(g,k)[x]]==y for k,m in zip(K,ms) for x,y in m.items())
    return True
def cp_run(model,cap):
    from ortools.sat.python import cp_model
    solver=cp_model.CpSolver(); solver.parameters.num_search_workers=1
    solver.parameters.max_time_in_seconds=max(.001,cap)
    solver.parameters.random_seed=483
    status=solver.solve(model)
    return solver, ('SAT' if status in (cp_model.OPTIMAL,cp_model.FEASIBLE) else 'UNSAT' if status==cp_model.INFEASIBLE else 'UNKNOWN')
def cycle_witness(ms,n,sp,op):
    # Complete the unused coordinates and the unused images arbitrarily.
    sp=dict(sp); op=dict(op)
    for x,p in zip((x for x in range(n) if x not in sp), (p for p in range(n) if p not in set(sp.values()))): sp[x]=p
    at=[None]*n
    for x,p in sp.items(): at[p]=x
    g=[at[(sp[x]+1)%n] for x in range(n)]; h=[None]*n
    for z,p in op.items(): h[at[p]]=z
    for x,z in zip((x for x in range(n) if h[x] is None),(z for z in range(n) if z not in set(v for v in h if v is not None))): h[x]=z
    verify(ms,n,h,g,True)
    return h,g
def cycle_direct(ms,n,cap=120):
    """Independent full coordinate encoding: equations per original arrow."""
    from ortools.sat.python import cp_model
    begin=time.monotonic(); m=cp_model.CpModel()
    xs=sorted(set().union(*(set(a) for a in ms))); zs=sorted(set().union(*(set(a.values()) for a in ms)))
    p={x:m.new_int_var(0,n-1,f'p{x}') for x in xs}; q={z:m.new_int_var(0,n-1,f'q{z}') for z in zs}
    m.add_all_different(list(p.values())); m.add_all_different(list(q.values()))
    if xs:m.add(p[xs[0]]==0)
    for k,a in zip(K,ms):
        for x,z in a.items():
            t=m.new_int_var(-10,10,'quotient'); m.add(q[z]-p[x]==k+n*t)
    s,status=cp_run(m,cap); out={'status':status,'seconds':time.monotonic()-begin,'route':'direct-coordinate'}
    if status=='SAT': out['witness']=cycle_witness(ms,n,{x:s.value(v) for x,v in p.items()},{z:s.value(v) for z,v in q.items()})
    return out
def cycle_packed(ms,n,cap=120):
    """Exact bipartite modular components, then global two-colour packing."""
    from ortools.sat.python import cp_model
    begin=time.monotonic(); adj={}
    for k,a in zip(K,ms):
        for x,z in a.items():
            u=('s',x); v=('o',z)
            adj.setdefault(u,[]).append((v,k)); adj.setdefault(v,[]).append((u,-k))
    todo=set(adj); comps=[]
    while todo:
        root=min(todo); t={root:0}; queue=[root]; todo.remove(root)
        for u in queue:
            for v,e in adj[u]:
                value=(t[u]+e)%n
                if v in t:
                    if t[v]!=value:return {'status':'UNSAT','seconds':time.monotonic()-begin,'route':'packing-cycle-conflict'}
                else:t[v]=value; queue.append(v); todo.remove(v)
        for kind in ('s','o'):
            vals=[v for (c,x),v in t.items() if c==kind]
            if len(set(vals))!=len(vals):return {'status':'UNSAT','seconds':time.monotonic()-begin,'route':'packing-local-injectivity'}
        comps.append(t)
    m=cp_model.CpModel(); coords={}; shifts=[]
    for j,t in enumerate(comps):
        shift=m.new_int_var(0,n-1,f'shift{j}'); shifts.append(shift)
        for node,offset in t.items():
            v=m.new_int_var(0,n-1,f'{node}'); m.add_modulo_equality(v,shift+offset,n);coords[node]=v
    if shifts:m.add(shifts[0]==0)
    for kind in ('s','o'):m.add_all_different([v for (c,x),v in coords.items() if c==kind])
    s,status=cp_run(m,cap); out={'status':status,'seconds':time.monotonic()-begin,'route':'global-component-packing','components':len(comps)}
    if status=='SAT':out['witness']=cycle_witness(ms,n,{x:s.value(v) for (c,x),v in coords.items() if c=='s'},{x:s.value(v) for (c,x),v in coords.items() if c=='o'})
    return out
def general_direct(ms,n,cap=120):
    """Cycle-type-free permutation powers, with inverse fifth power."""
    from ortools.sat.python import cp_model
    begin=time.monotonic(); m=cp_model.CpModel()
    def perm(name):
        a=[m.new_int_var(0,n-1,f'{name}{x}') for x in range(n)];m.add_all_different(a);return a
    g=perm('g'); g2=perm('g2');g4=perm('g4');g8=perm('g8');g5=perm('g5');gm5=perm('gm5');h=perm('h')
    for x in range(n):
        m.add_element(g[x],g,g2[x]);m.add_element(g2[x],g2,g4[x]);m.add_element(g4[x],g4,g8[x]);m.add_element(g[x],g4,g5[x]);m.add_element(g5[x],gm5,x)
    for a,p in zip(ms,(gm5,g,g2,g8)):
        for x,z in a.items():m.add_element(p[x],h,z)
    s,status=cp_run(m,cap);out={'status':status,'seconds':time.monotonic()-begin,'route':'permutation-powers'}
    if status=='SAT':
        hh=[s.value(v) for v in h];gg=[s.value(v) for v in g];verify(ms,n,hh,gg);out['witness']=(hh,gg)
    return out
def finite_module():
    import importlib.util
    base=ROOT/'results/coset_finite_cycle_certificates_20261029'
    if str(base) not in sys.path:sys.path.insert(0,str(base))
    import finite210
    return finite210
def general(ms,n,cap=120,cycle=None):
    begin=time.monotonic(); local=finite_module().graph(ms,n)
    if local['general_reject']:return {'status':'UNSAT','seconds':time.monotonic()-begin,'route':'210-necessary-obstruction'}
    c=cycle if cycle is not None else cycle_packed(ms,n,cap)
    if c['status']=='SAT':return {'status':'SAT','seconds':time.monotonic()-begin,'route':'verified-single-cycle-witness','witness':c['witness']}
    z=general_direct(ms,n,max(.001,cap-(time.monotonic()-begin)));z['seconds']=time.monotonic()-begin;return z
def oracle(ms,n,only_cycle=False):
    # Exact elimination of h: for each g, partial h must be a bijection.
    for g in itertools.permutations(range(n)):
        if only_cycle:
            x=0;seen=set()
            while x not in seen:seen.add(x);x=g[x]
            if len(seen)!=n:continue
        h={}; inv={};bad=False
        for k,a in zip(K,ms):
            p=power(g,k)
            for x,z in a.items():
                u=p[x]
                if (u in h and h[u]!=z) or (z in inv and inv[z]!=u):bad=True;break
                h[u]=z;inv[z]=u
            if bad:break
        if not bad:return True
    return False
def finalizer(model_valid=True,power_pass=True,target=None,rate=0):
    if not model_valid:return 'MODEL_INVALID'
    if not power_pass:return 'POWER_FAIL'
    if target is None:return 'NOT_RUN'
    if any(target[k]=='UNKNOWN' for k in ('G83','GEN')):return 'EYE_UNKNOWN'
    if target['GEN']=='UNSAT':return 'EYE_REFUTED_GEN'
    if target['G83']=='UNSAT':return 'EYE_REFUTED_G83'
    if rate>=.2:return 'EYE_COMPATIBLE_UNINFORMATIVE'
    if rate>.05:return 'EYE_COMPATIBLE_WEAK'
    return 'EYE_COMPATIBLE_SURPRISING'
def stage1():
    clock('stage1 before exact model controls');begin=time.monotonic();counts={};mismatches=[]
    def check(ms,n,label,truth=None):
        truth=truth or (oracle(ms,n,True),oracle(ms,n))
        results=[cycle_packed(ms,n,10),cycle_direct(ms,n,10),general_direct(ms,n,10)]
        want=['SAT' if v else 'UNSAT' for v in (truth[0],truth[0],truth[1])]
        if [x['status'] for x in results]!=want:mismatches.append({'label':label,'n':n,'want':want,'actual':[x['status'] for x in results]})
        for row in results:
            if row['status']=='SAT':verify(ms,n,*row['witness'],row['route']!='permutation-powers')
        counts[label]=counts.get(label,0)+1
    for n in (3,4):
        perms=list(itertools.permutations(range(n)));domains=[list(range(n)) if i%2==0 else list(range(n-1)) for i in range(4)]
        # Exhaust all h,g pairs, deriving both complete finite truth sets first.
        feasible=set();cyclic=set()
        for h in perms:
            for g in perms:
                ms=plant(h,g,domains); key=tuple(tuple(sorted(a.items())) for a in ms);feasible.add(key)
                if len({power(g,k)[0] for k in range(n)})==n:cyclic.add(key)
        for h in perms:
            for g in perms:
                ms=plant(h,g,domains);key=tuple(tuple(sorted(a.items())) for a in ms)
                check(ms,n,f'n{n}_all_hg_partial',(key in cyclic,key in feasible))
    perms=list(itertools.permutations(range(3)))
    feasible=set();cyclic=set()
    for h in perms:
        for g in perms:
            key=tuple(tuple(a.values()) for a in plant(h,g,[range(3)]*4));feasible.add(key)
            if len({power(g,k)[0] for k in range(3)})==3:cyclic.add(key)
    for tup in itertools.product(perms,repeat=4):check([dict(enumerate(p)) for p in tup],3,'n3_all1296_full',(tup in cyclic,tup in feasible))
    rng=random.Random(483000000)
    for case in range(200):
        n=5+case%2;domains=[rng.sample(range(n),rng.randrange(1,n+1)) for _ in range(4)]
        ms=plant(rng.sample(range(n),n),rng.sample(range(n),n),domains) if case%3 else [dict(zip(d,rng.sample(range(n),len(d)))) for d in domains]
        check(ms,n,'random_n5_n6')
    rehearsals=[(dict(model_valid=False),'MODEL_INVALID'),(dict(power_pass=False),'POWER_FAIL'),
      (dict(target={'G83':'UNKNOWN','GEN':'SAT'}),'EYE_UNKNOWN'),(dict(target={'G83':'UNSAT','GEN':'UNSAT'}),'EYE_REFUTED_GEN'),
      (dict(target={'G83':'UNSAT','GEN':'SAT'}),'EYE_REFUTED_G83')]
    for rate,label in ((.2,'UNINFORMATIVE'),(.051,'WEAK'),(.05,'SURPRISING')):
        rehearsals.append((dict(target={'G83':'SAT','GEN':'SAT'},rate=rate),'EYE_COMPATIBLE_'+label))
    for args,expected in rehearsals:assert finalizer(**args)==expected
    save('CONTROLS.json',{'counts':counts,'mismatches':mismatches,'mismatch_count':len(mismatches),'seconds':time.monotonic()-begin,
      'all_sat_witnesses_verified':True,'rehearsed_finalizer':[expected for _,expected in rehearsals],
      'passed':not mismatches})
    clock('stage1 checkpoint');print(json.dumps({'counts':counts,'mismatches':len(mismatches),'seconds':time.monotonic()-begin}),flush=True)

def positive(seed,kind):
    rng=random.Random(seed);n=83;h=rng.sample(range(n),n)
    if kind=='POS83':
        order=rng.sample(range(n),n);g=[None]*n
        for x,y in zip(order,order[1:]+order[:1]):g[x]=y
    else:g=rng.sample(range(n),n)
    g6=power(g,6); hg=[h[g[x]] for x in range(n)];hg8=[h[x] for x in power(g,8)]
    for attempt in range(100000):
        core=[rng.randrange(n) for _ in range(25)];pre3=[rng.randrange(n) for _ in range(3)];pre2=[rng.randrange(n) for _ in range(2)]
        if (len(set(core)),len(set(pre3+core)),len(set(pre2+core)))!=(20,21,22):continue
        # Physical deck charts are I,g^6 on W1 and h*g,h*g^8 on E2.
        # They give exactly h*g^(-5), h*g, h*g^2, h*g^8 at the four passages.
        W=[rng.randrange(n) for _ in range(102)];E=[rng.randrange(n) for _ in range(117)]
        W[28:56]=pre3+core;W[59:86]=[g6[x] for x in pre2+core]
        E[33:61]=[hg[x] for x in pre3+core];E[69:96]=[hg8[x] for x in pre2+core]
        if any(a==b for s in (W,E) for a,b in zip(s,s[1:])):continue
        ms=[]
        for p in json.loads((OUT/'GEOMETRY.json').read_text())['passages']:
            m=dict(zip(W[p['start']:p['end']],E[p['other_start']:p['other_end']]))
            if any(m[x]!=z for x,z in zip(W[p['start']:p['end']],E[p['other_start']:p['other_end']])):raise AssertionError('positive isomorph')
            ms.append(m)
        assert tuple(map(len,ms))==(20,21,22,20);verify(ms,n,h,g,kind=='POS83')
        return {'maps':ms,'arm':kind,'seed':seed,'attempts':attempt+1,'geometry_exact':True,'planted_witness_verified':True}
    raise RuntimeError('positive generator cap')
def normalize_maps(row):
    return [{int(x):int(y) for x,y in (a.items() if isinstance(a,dict) else a)} for a in row['maps']]
def cp_interval(p,n,one_sided=False):
    from scipy.stats import beta
    alpha=.05 if one_sided else .025
    return [0 if p==0 else float(beta.ppf(alpha,p,n-p+1)),1 if p==n else float(beta.ppf(1-alpha,p+1,n-p))]
def summarize(rows):
    ans={}
    for arm in sorted({r['arm'] for r in rows}):
        group=[r for r in rows if r['arm']==arm];out={}
        for test in ('componentwise','G83','GEN','joint'):
            p=sum(r[test]=='SAT' for r in group);u=sum(r[test]=='UNKNOWN' for r in group)
            out[test]={'pass':p,'n':len(group),'unknown':u,'rate':p/len(group),'CP95':cp_interval(p,len(group))}
        out['seconds']={test:sum(r['seconds'][test] for r in group) for test in ('componentwise','G83','GEN')}
        ans[arm]=out
    return ans
def evaluate(packets,name):
    rows=[]; bulk=GEN/(name+'_ROWS.jsonl'); f=finite_module()
    with bulk.open('x') as stream:
        for idx,packet in enumerate(packets):
            clock(name+' before case '+str(idx));ms=normalize_maps(packet)
            begin=time.monotonic();local=f.checked(ms,83);ct=time.monotonic()-begin
            c=cycle_packed(ms,83,120);g=general(ms,83,120,c)
            for result,cyc in ((c,True),(g,False)):
                if result['status']=='SAT':verify(ms,83,*result['witness'],cyc)
            joint='SAT' if not local['general_reject'] and c['status']=='SAT' else 'UNKNOWN' if c['status']=='UNKNOWN' and not local['general_reject'] else 'UNSAT'
            row={'arm':packet['arm'],'seed':packet['seed'],'componentwise':'UNSAT' if local['general_reject'] else 'SAT',
              'componentwise_cycle':'UNSAT' if local['cycle_reject'] else 'SAT','G83':c['status'],'GEN':g['status'],'joint':joint,
              'seconds':{'componentwise':ct,'G83':c['seconds'],'GEN':g['seconds']},'solver_routes':[c['route'],g['route']],
              'sat_verified':True,'map_sha256':hashlib.sha256(json.dumps(ms,sort_keys=True).encode()).hexdigest()}
            stream.write(json.dumps(row)+'\n');stream.flush();rows.append(row)
            if (idx+1)%8==0:print(json.dumps({'stage':name,'done':idx+1,'total':len(packets)}),flush=True)
    return rows,{'path':str(bulk.relative_to(ROOT)),'sha256':sha(bulk),'bytes':bulk.stat().st_size}
def stage2generate():
    assert json.loads((OUT/'CONTROLS.json').read_text())['passed'];clock('stage2 before generators')
    import subprocess
    env={**os.environ,'UV_THREADPOOL_SIZE':'1','TMPDIR':str(GEN)}
    subprocess.run(['node','--v8-pool-size=1',str(ROOT/'scripts/w1_e2_coset_global_generators_20261030.cjs'),'both','483000100','32',str(GEN/'PILOT_K0_SUPPORT.json')],check=True,env=env)
    packets=json.loads((GEN/'PILOT_K0_SUPPORT.json').read_text())
    for kind,seed in (('POS83',483010000),('POSGEN',483020000)):
        packets.extend(positive(seed+i,kind) for i in range(32))
    (GEN/'PILOT_INPUT.json').write_text(json.dumps(packets,separators=(',',':'))+'\n')
    save('GENERATOR_CHECKS.json',{'K0':{'cases':32,'languages':{'en':16,'fi':16},'exact_geometry':True,'verified_characters':32*219,
       'attempts_total':sum(p['attempts'] for p in packets if p['arm']=='K0')},'positive':{'POS83':32,'POSGEN':32,'all_planted_witnesses_verified':True},
       'support':'Frozen fixed-support pairing kernel on fresh geometry-matched K0 prototypes; every domain/range/cross-support intersection retained. No target support labels used.',
       'input_sha256':sha(GEN/'PILOT_INPUT.json')})
    clock('stage2 generation checkpoint')
def stage2():
    clock('stage2 before power pilot');packets=json.loads((GEN/'PILOT_INPUT.json').read_text())
    rows,bulk=evaluate(packets,'PILOT');s=summarize(rows)
    k=s['K0']['joint'];upper=cp_interval(k['pass'],k['n'],True)[1]
    positive_pass=s['POS83']['G83']['pass']>=31 and s['POS83']['GEN']['pass']>=31 and s['POSGEN']['GEN']['pass']>=31
    finished=sum(r[test]!='UNKNOWN' for r in rows for test in ('G83','GEN'))/(2*len(rows))
    passed=positive_pass and upper<.5 and finished>=.9
    save('PILOT.json',{'summary':s,'K0_joint_one_sided_upper95':upper,'positive_gate':positive_pass,'finished_fraction':finished,'passed':passed,'bulk':bulk,
        'positive_rule':'POS83 G83 and GEN >=31/32; POSGEN GEN >=31/32; arbitrary-permutation positives are not required to have a single-cycle completion'})
    clock('stage2 checkpoint');print(json.dumps({'passed':passed,'summary':s,'upper95':upper,'finished':finished}),flush=True)

if __name__=='__main__':
    globals()[sys.argv[1]]()
