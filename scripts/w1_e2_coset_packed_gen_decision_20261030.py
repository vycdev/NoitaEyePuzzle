"""Step 510: exact cycle packing, synthetic power/calibration, single sealed decision."""
import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[v]='1'
import sys
sys.dont_write_bytecode=True
import hashlib, importlib.util, itertools, json, math, random, subprocess, time
from datetime import datetime, timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/w1_e2_coset_packed_gen_decision_20261030'
GEN=OUT/'generated'
OLD=ROOT/'results/w1_e2_coset_global_completion_20261030'
START='2026-10-30T05:13:16+00:00'
K=(-5,1,2,8)
spec=importlib.util.spec_from_file_location('step483',ROOT/'scripts/w1_e2_coset_global_completion_20261030.py')
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(name,obj):
    (OUT/name).write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')
def read(name):return json.loads((OUT/name).read_text())
def clock(stage):
    now=datetime.now(timezone.utc);elapsed=(now-datetime.fromisoformat(START)).total_seconds()
    row={'stage':stage,'utc':now.isoformat(),'charged_awake_seconds':elapsed,'remaining_seconds':14400-elapsed}
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    assert elapsed<14400,'four-hour limit'
    return row
VERDICTS=[
 ['REFUTED_GEN','powered GEN proves UNSAT'],
 ['REFUTED_G83','G83 proves UNSAT and GEN is SAT or unpowered'],
 ['SURPRISING','powered SAT and add-one p <= .01'],
 ['WEAK','powered SAT and .01 < p <= .05'],
 ['UNINFORMATIVE','SAT with p > .05, or any unresolved UNKNOWN'],
 ['sensitivity','If arm verdicts differ, final verdict is WEAK at most; refutations are arm independent']]
def stage0():
    GEN.mkdir(parents=True,exist_ok=True);clock('stage0 start')
    save('SCOPE.json',{'step':510,'lane':1,'start_utc':START,'cap_seconds':14400,'stage0_cap_seconds':1200,
      'workers':1,'solve_cap_seconds':120,'synthetic_until_stage4':True,'target':'Only four previously sealed W1 to E2 maps; no body decode',
      'owned_paths':[str(OUT.relative_to(ROOT)),'scripts/w1_e2_coset_packed_gen_decision_20261030.py','scripts/w1_e2_coset_packed_generators_20261030.cjs','notes/W1_E2_COSET_PACKED_GEN_DECISION_20261030.md','notes/IDEAS.md','data/research-map.json','research-map.html'],
      'prohibited_running_steps':[496,504,501,502,503], 'pending_policy':'Fold all safe incoming rows; do not touch named running-step paths',
      'seeds':{'pilot_K0':510000000,'pilot_POS83':510010000,'pilot_POSGEN':510020000,'main_level3':510100000,'sensitivity_level2':510200000},
      'pilot_counts':{'K0':32,'POS83':32,'POSGEN':32},'main_counts':{'level3':256,'level2':64},
      'power':'G83 POS83>=31; GEN POS83>=31 and POSGEN>=31 and <=1 UNKNOWN/96. G83-only fallback allowed.',
      'geometry':[20,21,22,20],'TC':{'m':16,'level':3,'c':.015673386},'exponents':K,
      'verdict_table':VERDICTS,'p':'(1 + K0 joint SAT count)/(1 + arm size); joint = componentwise survival AND decider SAT',
      'unknown_null_policy':'Report UNKNOWN separately; p uses requested SAT count with conservative (SAT+UNKNOWN) bound alongside it. Any null UNKNOWN prevents a SURPRISING or WEAK significance claim.',
      'freeze':'SCOPE before all solves; solver pins before fresh pilot generation; FREEZE including null rates before target opening'})
    inherited=json.loads((OLD/'FREEZE.json').read_text());pins={}
    for path,want in inherited['source_sha256'].items():
        actual=sha(ROOT/path);assert actual==want,(path,'pin mismatch');pins[path]=actual
    geo=json.loads((OLD/'GEOMETRY.json').read_text());seal=json.loads((OLD/'ARROW_SEAL.json').read_text())
    assert sha(ROOT/seal['path'])==seal['sha256']
    assert (ROOT/seal['path']).stat().st_size==seal['bytes']
    for name in ('GEOMETRY.json','ARROW_SEAL.json','CONTROLS.json','INDEPENDENT_AUDIT.json'):
        pins[str((OLD/name).relative_to(ROOT))]=sha(OLD/name)
    assert json.loads((OLD/'CONTROLS.json').read_text())['passed']
    assert geo['pins']['reader']==pins['results/coset_finite_cycle_certificates_20261029/run210.py']
    save('PINS.json',{'passed':True,'inherited_source_sha256':pins,'arrow_seal':seal,
      'target_payload_decodes':0,'arrow_hash_only_stage0':True,'reader':'Unchanged step210 bounded reader output sealed by step483; use existing seal, do not reread MAPS'})
    save('GEOMETRY.json',geo);save('VERDICT_TABLE.json',{'ordered':VERDICTS,'frozen_before_new_solve':True})
    assert clock('stage0 checkpoint')['charged_awake_seconds']<=1200
    print(json.dumps({'stage0':'PASS','pins':len(pins),'seal_hash_matches':True}),flush=True)

def components(ms,n):
    """Integer potentials in bipartite s(x),o(z)=h^-1(z) arrow graph."""
    adj={}
    for k,a in zip(K,ms):
        assert len(set(a.values()))==len(a)
        for x,z in a.items():
            assert 0<=x<n and 0<=z<n
            u=('s',x);v=('o',z)
            adj.setdefault(u,[]).append((v,k));adj.setdefault(v,[]).append((u,-k))
    todo=set(adj);out=[]
    while todo:
        root=min(todo);t={root:0};q=[root];todo.remove(root);d=0
        for u in q:
            for v,e in adj[u]:
                if v in t:d=math.gcd(d,abs(t[u]+e-t[v]))
                else:t[v]=t[u]+e;q.append(v);todo.remove(v)
        allowed={}
        for L in range(1,n+1):
            if d%L:continue
            sm=[v%L for (c,x),v in t.items() if c=='s'];om=[v%L for (c,x),v in t.items() if c=='o']
            if len(set(sm))!=len(sm) or len(set(om))!=len(om):continue
            allowed[L]=(sum(1<<v for v in sm),sum(1<<v for v in om))
        out.append({'potentials':t,'gcd':d,'allowed':allowed,'sites':sum(c=='s' for c,x in t),'outputs':sum(c=='o' for c,x in t)})
    return sorted(out,key=lambda c:(len(c['allowed']),-max(c['sites'],c['outputs']),-len(c['potentials'])))
def rotate(mask,s,L):
    if not s:return mask
    return ((mask<<s)|(mask>>(L-s)))&((1<<L)-1)
def packed_witness(ms,n,comps,bins,assign):
    lengths=[a[0] for a in bins];left=n-sum(lengths);lengths += [1]*left
    starts=[];acc=0
    for L in lengths:starts.append(acc);acc+=L
    sp={};op={}
    for c,(j,s) in zip(comps,assign):
        L=lengths[j]
        for (kind,x),v in c['potentials'].items():(sp if kind=='s' else op)[x]=starts[j]+(s+v)%L
    missing=[p for p in range(n) if p not in set(sp.values())]
    for x,p in zip((x for x in range(n) if x not in sp),missing):sp[x]=p
    at=[None]*n
    for x,p in sp.items():at[p]=x
    nxt=[None]*n
    for a,L in zip(starts,lengths):
        for r in range(L):nxt[a+r]=a+(r+1)%L
    g=[at[nxt[sp[x]]] for x in range(n)];h=[None]*n
    for z,p in op.items():h[at[p]]=z
    unused=[z for z in range(n) if z not in set(op)]
    for x,z in zip((x for x in range(n) if h[x] is None),unused):h[x]=z
    b.verify(ms,n,h,g)
    return h,g

def general_packed(ms,n,cap=120,cycle=None):
    """Exact DFS over occupied cycles; unused points fill singleton cycles."""
    begin=time.monotonic();deadline=begin+cap;cs=components(ms,n);nodes=0;bins=[];assignment=[];solution=None
    def result(status,route):
        z={'status':status,'route':route,'seconds':time.monotonic()-begin,'nodes':nodes,'components':len(cs),
           'admissible_lengths':[sorted(c['allowed']) for c in cs],'constraint_gcds':[c['gcd'] for c in cs]}
        if status=='SAT':z['witness']=solution
        return z
    if any(not c['allowed'] for c in cs):return result('UNSAT','cycle-packed-local-obstruction')
    if cycle is not None and cycle['status']=='SAT':
        solution=cycle['witness'];b.verify(ms,n,*solution);return result('SAT','cycle-packed-reused-G83')
    # Equal-length cycle labels are interchangeable. Cycles are created in the
    # order of their first assigned component; that component's shift is zero.
    # Existing cycles with identical occupancy are visited only once.
    class Capped(Exception):pass
    def dfs(i,used):
        nonlocal nodes,solution
        nodes+=1
        if time.monotonic()>=deadline:raise Capped()
        if i==len(cs):
            solution=packed_witness(ms,n,cs,bins,assignment);return True
        c=cs[i];seen=set()
        for j,(L,sm,om) in enumerate(bins):
            if L not in c['allowed'] or (L,sm,om) in seen:continue
            seen.add((L,sm,om));a,z=c['allowed'][L]
            if sm.bit_count()+c['sites']>L or om.bit_count()+c['outputs']>L:continue
            for s in range(L):
                aa=rotate(a,s,L);zz=rotate(z,s,L)
                if sm&aa or om&zz:continue
                bins[j]=(L,sm|aa,om|zz);assignment.append((j,s))
                if dfs(i+1,used):return True
                assignment.pop();bins[j]=(L,sm,om)
        for L,(sm,om) in c['allowed'].items():
            if used+L>n:continue
            bins.append((L,sm,om));assignment.append((len(bins)-1,0))
            if dfs(i+1,used+L):return True
            assignment.pop();bins.pop()
        return False
    try:
        sat=dfs(0,0)
        return result('SAT' if sat else 'UNSAT','cycle-packed-exhaustive-search')
    except Capped:return result('UNKNOWN','cycle-packed-time-cap')

def finalizer(target,p,gen_powered=True):
    # The new ordered protocol takes priority over 483's earlier UNKNOWN and p rules.
    if gen_powered and target['GEN']=='UNSAT':return 'REFUTED_GEN'
    if target['G83']=='UNSAT' and (target['GEN']=='SAT' or not gen_powered):return 'REFUTED_G83'
    if target['G83']=='UNKNOWN' or (gen_powered and target['GEN']=='UNKNOWN'):return 'UNINFORMATIVE'
    active=['G83']+(['GEN'] if gen_powered else [])
    rates=[p[k] for k in active if target[k]=='SAT']
    if not rates:return 'UNINFORMATIVE'
    rate=min(rates)
    # Reuse 483's finalizer for the common fully definite SAT path, adapting
    # only the newly requested significance cutoffs.
    oldrate=0 if rate<=.01 else .051 if rate<=.05 else .2
    old=b.finalizer(target={'G83':'SAT','GEN':'SAT'},rate=oldrate)
    return old.removeprefix('EYE_COMPATIBLE_')

def stage1():
    clock('stage1 before controls');begin=time.monotonic();counts={};mismatches=[];direct_done=0
    def check(ms,n,label,truth):
        nonlocal direct_done
        a=b.cycle_packed(ms,n,10);c=b.cycle_direct(ms,n,10);d=b.general_direct(ms,n,10);g=general_packed(ms,n,10)
        want=['SAT' if v else 'UNSAT' for v in (truth[0],truth[0],truth[1],truth[1])]
        got=[z['status'] for z in (a,c,d,g)]
        # Direct UNKNOWN is preserved; compare all cases where it finishes.
        if d['status']!='UNKNOWN':direct_done+=1
        bad=any(got[i]!=want[i] for i in (0,1,3)) or (d['status']!='UNKNOWN' and got[2]!=want[2])
        for z,cyc in ((a,True),(c,True),(d,False),(g,False)):
            if z['status']=='SAT':b.verify(ms,n,*z['witness'],cyc)
        counts[label]=counts.get(label,0)+1
        if bad:
            mismatches.append({'label':label,'n':n,'want':want,'got':got})
            save('CONTROLS.json',{'counts':counts,'mismatches':mismatches,'passed':False,'verdict':'SOLVER_INVALID'})
            raise RuntimeError('SOLVER_INVALID')
    for n in (3,4):
        perms=list(itertools.permutations(range(n)));domains=[list(range(n)) if i%2==0 else list(range(n-1)) for i in range(4)]
        feasible=set();cyclic=set()
        for h in perms:
            for g in perms:
                ms=b.plant(h,g,domains);key=tuple(tuple(sorted(a.items())) for a in ms);feasible.add(key)
                if len({b.power(g,k)[0] for k in range(n)})==n:cyclic.add(key)
        for h in perms:
            for g in perms:
                ms=b.plant(h,g,domains);key=tuple(tuple(sorted(a.items())) for a in ms)
                check(ms,n,f'n{n}_all_hg_partial',(key in cyclic,key in feasible))
    perms=list(itertools.permutations(range(3)));feasible=set();cyclic=set()
    for h in perms:
        for g in perms:
            key=tuple(tuple(a.values()) for a in b.plant(h,g,[range(3)]*4));feasible.add(key)
            if len({b.power(g,k)[0] for k in range(3)})==3:cyclic.add(key)
    for tup in itertools.product(perms,repeat=4):check([dict(enumerate(p)) for p in tup],3,'n3_all1296_full',(tup in cyclic,tup in feasible))
    rng=random.Random(483000000)
    for case in range(200):
        n=5+case%2;domains=[rng.sample(range(n),rng.randrange(1,n+1)) for _ in range(4)]
        ms=b.plant(rng.sample(range(n),n),rng.sample(range(n),n),domains) if case%3 else [dict(zip(d,rng.sample(range(n),len(d)))) for d in domains]
        check(ms,n,'random_n5_n6',(b.oracle(ms,n,True),b.oracle(ms,n)))
    ms=[{},{0:0,1:1},{0:1,2:2},{}]
    assert not b.finite_module().checked(ms,3)['cycle_reject']
    check(ms,3,'n3_strict_improvement',(False,True))
    trials=[({'G83':'SAT','GEN':'UNSAT'},{'G83':1,'GEN':1},True,'REFUTED_GEN'),
      ({'G83':'UNKNOWN','GEN':'UNSAT'},{},True,'REFUTED_GEN'),
      ({'G83':'UNSAT','GEN':'SAT'},{'GEN':1},True,'REFUTED_G83'),
      ({'G83':'UNSAT','GEN':'UNRESOLVED'},{},False,'REFUTED_G83'),
      ({'G83':'SAT','GEN':'UNKNOWN'},{'G83':0},True,'UNINFORMATIVE'),
      ({'G83':'SAT','GEN':'UNRESOLVED'},{'G83':.005},False,'SURPRISING')]
    for p,w in ((.01,'SURPRISING'),(.01001,'WEAK'),(.05,'WEAK'),(.05001,'UNINFORMATIVE')):
        trials.append(({'G83':'SAT','GEN':'SAT'},{'G83':p,'GEN':p},True,w))
    for t,p,g,w in trials:assert finalizer(t,p,g)==w
    save('CONTROLS.json',{'counts':counts,'total':sum(counts.values()),'direct_GEN_finished':direct_done,
      'mismatches':mismatches,'mismatch_count':0,'passed':True,'all_SAT_witnesses_replayed':True,
      'finalizer_branches':len(trials),'seconds':time.monotonic()-begin})
    save('SOLVER_FREEZE.json',{'sha256':{str(Path(__file__).relative_to(ROOT)):sha(__file__),
      'scripts/w1_e2_coset_packed_generators_20261030.cjs':sha(ROOT/'scripts/w1_e2_coset_packed_generators_20261030.cjs')},
      'solver':'exact explicit component cycle/length/shift search; G83 shortcut; one worker; 120s/case; no target tuning',
      'before_fresh_pilot_generation':True,'scope_sha256':sha(OUT/'SCOPE.json')})
    clock('stage1 checkpoint');print(json.dumps(read('CONTROLS.json')),flush=True)

def check_frozen():
    for p,h in read('SOLVER_FREEZE.json')['sha256'].items():assert sha(ROOT/p)==h,(p,'frozen solver changed')
def generate(name,seed,count,level=3):
    dst=GEN/(name+'_K0.json');env={**os.environ,'UV_THREADPOOL_SIZE':'1','TMPDIR':str(GEN)}
    subprocess.run(['node','--v8-pool-size=1',str(ROOT/'scripts/w1_e2_coset_packed_generators_20261030.cjs'),str(seed),str(count),str(level),str(dst)],check=True,env=env)
    return json.loads(dst.read_text())
def summary(rows):
    ans={}
    for arm in sorted({r['arm'] for r in rows}):
        group=[r for r in rows if r['arm']==arm];a={}
        for k in ('componentwise','G83','GEN'):
            a[k]={s:sum(r[k]==s for r in group) for s in ('SAT','UNSAT','UNKNOWN','UNRESOLVED')}
            a[k]['n']=len(group);a[k]['rate']=a[k]['SAT']/len(group)
        a['seconds']={k:{'total':sum(r['seconds'][k] for r in group),'max':max(r['seconds'][k] for r in group)} for k in ('componentwise','G83','GEN')}
        ans[arm]=a
    return ans
def evaluate(packets,name,gen_powered=True):
    rows=[];bulk=GEN/(name+'_ROWS.jsonl');f=b.finite_module()
    with bulk.open('x') as stream:
        for i,p in enumerate(packets):
            clock(name+' before case '+str(i));ms=b.normalize_maps(p)
            begin=time.monotonic();local=f.checked(ms,83);ct=time.monotonic()-begin
            c=b.cycle_packed(ms,83,120)
            g=general_packed(ms,83,120,c) if gen_powered else {'status':'UNRESOLVED','seconds':0,'route':'unpowered'}
            for z,cyc in ((c,True),(g,False)):
                if z['status']=='SAT':b.verify(ms,83,*z['witness'],cyc)
            row={'arm':p['arm'],'seed':p['seed'],'language':p.get('language'),'componentwise':'UNSAT' if local['general_reject'] else 'SAT',
              'componentwise_cycle':'UNSAT' if local['cycle_reject'] else 'SAT','G83':c['status'],'GEN':g['status'],
              'seconds':{'componentwise':ct,'G83':c['seconds'],'GEN':g['seconds']},'all_SAT_witnesses_replayed':True,
              'routes':{'G83':c['route'],'GEN':g['route']},'GEN_nodes':g.get('nodes'),
              'map_sha256':hashlib.sha256(json.dumps(ms,sort_keys=True).encode()).hexdigest()}
            # Synthetic witnesses and structural details retained only in bulk.
            row['synthetic_witnesses']={k:z['witness'] for k,z in (('G83',c),('GEN',g)) if z['status']=='SAT'}
            stream.write(json.dumps(row)+'\n');stream.flush();rows.append(row)
            if (i+1)%8==0:print(json.dumps({'stage':name,'done':i+1,'total':len(packets)}),flush=True)
    return rows

def stage2():
    assert read('CONTROLS.json')['passed'];check_frozen();clock('stage2 before fresh pilot generation')
    packets=generate('PILOT',510000000,32)
    for kind,seed in (('POS83',510010000),('POSGEN',510020000)):
        packets.extend(b.positive(seed+i,kind) for i in range(32))
    (GEN/'PILOT_INPUT.json').write_text(json.dumps(packets,separators=(',',':'))+'\n')
    clock('stage2 generation checkpoint');rows=evaluate(packets,'PILOT');s=summary(rows)
    g83=s['POS83']['G83']['SAT']>=31
    unknown=sum(z['GEN']['UNKNOWN'] for z in s.values())
    gen=g83 and s['POS83']['GEN']['SAT']>=31 and s['POSGEN']['GEN']['SAT']>=31 and unknown<=1
    save('PILOT.json',{'summary':s,'G83_powered':g83,'GEN_powered':gen,'GEN_unknown_total':unknown,
      'passed':g83,'mode':'BOTH' if gen else 'G83_ONLY' if g83 else 'POWER_FAIL',
      'input_sha256':sha(GEN/'PILOT_INPUT.json'),'rows_sha256':sha(GEN/'PILOT_ROWS.jsonl')})
    clock('stage2 checkpoint');print(json.dumps(read('PILOT.json')),flush=True)

def stage3():
    check_frozen();p=read('PILOT.json');assert p['passed'];clock('stage3 before fresh null generation')
    # Prospective seed/count freeze; final FREEZE will also contain all null rates.
    save('MAIN_PROTOCOL.json',{'main':{'seed':510100000,'count':256,'TC_level':3},'sensitivity':{'seed':510200000,'count':64,'TC_level':2},
      'languages':'alternating en,fi, exactly 50/50','cap_seconds':120,'workers':1,'mode':p['mode'],
      'solver_freeze_sha256':sha(OUT/'SOLVER_FREEZE.json'),'verdict_table_sha256':sha(OUT/'VERDICT_TABLE.json')})
    packets=generate('MAIN',510100000,256)+generate('SENSITIVITY',510200000,64,2)
    for q in packets:q['arm']='K0_L3' if q['TC_level']==3 else 'K0_L2'
    (GEN/'MAIN_INPUT.json').write_text(json.dumps(packets,separators=(',',':'))+'\n')
    clock('stage3 generation checkpoint');rows=evaluate(packets,'MAIN',p['GEN_powered']);s=summary(rows)
    save('MAIN.json',{'summary':s,'all_SAT_witnesses_replayed':True,'rows_sha256':sha(GEN/'MAIN_ROWS.jsonl'),
      'attempts':{a:sum(q['attempts'] for q in packets if q['arm']==a) for a in s}})
    save('FREEZE.json',{'utc':datetime.now(timezone.utc).isoformat(),'target_payload_decodes':0,'null_summary':s,
      'main_protocol':read('MAIN_PROTOCOL.json'),'source_sha256':read('PINS.json')['inherited_source_sha256'],
      'solver_freeze':read('SOLVER_FREEZE.json'),'pilot_sha256':sha(OUT/'PILOT.json'),'main_sha256':sha(OUT/'MAIN.json'),
      'input_sha256':sha(GEN/'MAIN_INPUT.json'),'frozen_before_target':True,'verdict_table':VERDICTS})
    clock('stage3 checkpoint');print(json.dumps(read('MAIN.json')),flush=True)

def stage4():
    check_frozen();freeze=read('FREEZE.json');pilot=read('PILOT.json');assert pilot['passed'] and freeze['frozen_before_target']
    assert not (OUT/'TARGET.json').exists();assert not (OUT/'TARGET_OPEN.json').exists()
    assert sha(OUT/'MAIN.json')==freeze['main_sha256'];clock('stage4 before single target opening')
    seal=read('PINS.json')['arrow_seal']
    # Exclusive marker makes accidental reruns fail before any payload read.
    with (OUT/'TARGET_OPEN.json').open('x') as f:json.dump({'utc':datetime.now(timezone.utc).isoformat(),'payload_decodes_authorized':1},f)
    raw=(ROOT/seal['path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==seal['sha256']
    ms=[{int(x):int(y) for x,y in a} for a in json.loads(raw)];del raw
    assert tuple(map(len,ms))==(20,21,22,20)
    begin=time.monotonic();local=b.finite_module().checked(ms,83);ct=time.monotonic()-begin
    c=b.cycle_packed(ms,83,120);g=general_packed(ms,83,120,c) if pilot['GEN_powered'] else {'status':'UNRESOLVED','seconds':0,'route':'unpowered'}
    witnesses={}
    for key,z,cyc in (('G83',c,True),('GEN',g,False)):
        if z['status']=='SAT':
            b.verify(ms,83,*z['witness'],cyc);witnesses[key]=z['witness']
    # Completions are sealed receipts, never used to decode bodies or printed.
    wpath=GEN/'TARGET_WITNESSES.json';wpath.write_text(json.dumps(witnesses,separators=(',',':'))+'\n')
    statuses={'componentwise':'UNSAT' if local['general_reject'] else 'SAT','G83':c['status'],'GEN':g['status']}
    ps={};bounds={};joint={}
    for arm,s in freeze['null_summary'].items():
        N=s['G83']['n'];ps[arm]={};bounds[arm]={};joint[arm]={}
        for k in ('componentwise','G83','GEN'):
            if statuses[k]!='SAT':continue
            # A global SAT implies necessary componentwise survival; assert this
            # on every synthetic row rather than silently multiply two rates.
            bulk=[json.loads(l) for l in (GEN/'MAIN_ROWS.jsonl').read_text().splitlines()]
            group=[r for r in bulk if r['arm']==arm]
            count=sum(r['componentwise']=='SAT' and r[k]=='SAT' for r in group)
            u=sum(r[k]=='UNKNOWN' for r in group)
            ps[arm][k]=(1+count)/(N+1);bounds[arm][k]=(1+count+u)/(N+1);joint[arm][k]=count
    # Componentwise is a necessary-survival screen, not a global completion decider;
    # its p is descriptive and does not select the primary verdict.
    verdicts={a:finalizer(statuses,p,pilot['GEN_powered']) for a,p in ps.items()}
    for a in verdicts:
        active=['G83']+(['GEN'] if pilot['GEN_powered'] else [])
        if any(freeze['null_summary'][a][k]['UNKNOWN'] for k in active) and verdicts[a] in ('SURPRISING','WEAK'):verdicts[a]='UNINFORMATIVE'
    verdict=verdicts['K0_L3']
    if verdicts['K0_L2']!=verdict and verdict not in ('REFUTED_GEN','REFUTED_G83'):
        verdict='WEAK' if verdict in ('SURPRISING','WEAK') else 'UNINFORMATIVE'
    save('TARGET.json',{'statuses':statuses,'p_add_one':ps,'p_including_null_unknown_upper':bounds,'null_joint_SAT':joint,
      'arm_verdicts':verdicts,'verdict':verdict,'GEN_powered':pilot['GEN_powered'],'payload_decodes':1,
      'arrow_values_printed':False,'bodies_decoded':0,'all_SAT_witnesses_replayed':True,
      'witness_receipt':{'path':str(wpath.relative_to(ROOT)),'sha256':sha(wpath),'bytes':wpath.stat().st_size},
      'seconds':{'componentwise':ct,'G83':c['seconds'],'GEN':g['seconds']},'routes':{'G83':c['route'],'GEN':g['route']},
      'componentwise_is_necessary_screen_only':True})
    clock('stage4 checkpoint');print(json.dumps(read('TARGET.json')),flush=True)

if __name__=='__main__':globals()[sys.argv[1]]()
