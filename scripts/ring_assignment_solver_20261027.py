"""Owner-directed Tier1 synthetic experiment. Exact paths only; no Eye input."""
import ast
from collections import Counter, defaultdict
import concurrent.futures
import ctypes
from datetime import datetime, timezone
import hashlib
import itertools
import json
import math
import msvcrt
import os
from pathlib import Path
import random
import struct
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/ring_assignment_solver_20261027'
GEN=OUT/'generated'
SEED=202610271831
LENGTHS=[98,102,117,101,136,123,118,119,113]
CRIBS=[24,24,24,5,9,5,20,20,20]
PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
for sub in ['tmp','pip-cache','native','inputs','truth','outputs']:(GEN/sub).mkdir(parents=True,exist_ok=True)
sys.dont_write_bytecode=True
os.environ.update(TEMP=str(GEN/'tmp'),TMP=str(GEN/'tmp'),PIP_CACHE_DIR=str(GEN/'pip-cache'),PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')

def read(p):return json.loads(Path(p).read_bytes())
def put(p,v):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,separators=(',',':'));f.write('\n')
def pin(p):
    p=Path(p);b=p.read_bytes();return dict(path=p.relative_to(ROOT).as_posix(),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def awake():
    v=ctypes.c_ulonglong();assert ctypes.windll.kernel32.QueryUnbiasedInterruptTime(ctypes.byref(v));return v.value/1e7
def clock(stage):
    path=OUT/'CLOCK.jsonl';now=time.time();a=awake()
    if not path.exists():
        start=datetime(2026,10,27,18,31,tzinfo=timezone.utc).timestamp();first=dict(epoch=now,awake=a,initial=now-start)
        with path.open('x') as f:f.write(json.dumps(first)+'\n')
    first=json.loads(path.read_text().splitlines()[0]);active=first['initial']+a-first['awake']
    v=dict(stage=stage,utc=datetime.now(timezone.utc).isoformat(),epoch=now,awake=a,active_seconds=active,remaining_seconds=14400-active,wall_minus_awake_seconds=max(0,now-first['epoch']-a+first['awake']))
    lock=GEN/'tmp/clock.lock'
    try:lock.write_bytes(b'0') if not lock.exists() else None
    except FileExistsError:pass
    with lock.open('r+b') as guard:
        msvcrt.locking(guard.fileno(),msvcrt.LK_LOCK,1)
        try:
            with path.open('a') as f:f.write(json.dumps(v)+'\n')
        finally:guard.seek(0);msvcrt.locking(guard.fileno(),msvcrt.LK_UNLCK,1)
    if active>=14400:raise TimeoutError('Four-hour awake cap')
    return v
def borrow(path,names):
    tree=ast.parse((ROOT/path).read_text(encoding='utf8'));nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names];assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),path,'exec'),globals())
borrow('scripts/ring_coverage_solver_20261027.py',['functions','corpus','ring_key','ring_legal','simulate','encrypt_ring','supplied','best_bank'])
functions()
borrow('scripts/progressive_decomposition_20261027.py',['exact'])

def lm_path(lang):return ROOT/f'results/lag83_and_progressive_form_20261027/generated/native/lm_{lang}.f32'
def run(cmd,log):
    with Path(log).open('x',encoding='utf8') as f:r=subprocess.run(list(map(str,cmd)),cwd=GEN/'tmp',stdout=f,stderr=subprocess.STDOUT)
    assert r.returncode==0,Path(log).read_text()
def setup():
    clock('Scope and stage1 start')
    paths=['scripts/ring_coverage_solver_20261027.py','scripts/ring_coverage_solver_20261027.cpp','scripts/ring_coverage_naming_20261027.cpp','scripts/ring_coverage_closeout_20261027.py','scripts/progressive_decomposition_20261027.cpp','scripts/progressive_decomposition_20261027.py','scripts/near_class_cycle_screen_20261026.cpp','scripts/anomaly_scan_20261025.py','scripts/near_class_recovery_gate_20261025.py','scripts/near_class_cycle_view_20261026.py','scripts/lag83_and_progressive_form_20261027.py','notes/RING_COVERAGE_SOLVER_20261027.md','data/research-map.json']
    for lang in ['en','fi']:paths += [str(lm_path(lang).relative_to(ROOT)),f'results/near_class_replication_20261025/generated/CORPUS_{lang}.json']
    if not (OUT/'SCOPE.json').exists():put(OUT/'SCOPE.json',dict(start_utc='2026-10-27T18:31:00+00:00',cap_awake_seconds=14400,stage1_cap_awake_seconds=3600,baseline=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),historical_pins=[pin(ROOT/p) for p in paths],model_input_allowlist=paths,owned_paths=['scripts/ring_assignment_solver_20261027.cpp','scripts/ring_assignment_solver_20261027.py','scripts/ring_assignment_closeout_20261027.py','results/ring_assignment_solver_20261027/','notes/RING_ASSIGNMENT_SOLVER_20261027.md','notes/IDEAS.md','README.md','AGENTS.md','research-map.html'],qa_inputs=['AGENTS.md','README.md','notes/IDEAS.md','scripts/build_research_map.py','scripts/check_artifact_budget.py','tests/test_research_map.cjs','web/research-map.template.html','web/research-map.css','web/research-map.js'],restrictions='Synthetic only. No historical answer/private fixture, Eye read/hash/fit, game/saves/login/install/download/contact/external post, other-process intervention/settings/power/event logs. All writes/cache/tmp repository-local. One agent; no subagents.',clock=clock('Scope checkpoint')))
    historical=(ROOT/'scripts/ring_coverage_solver_20261027.cpp').read_text()
    (GEN/'native/ring_coverage_definitions.inc').write_text(historical[:historical.index('int main(')])
    for name,src in [('ring','scripts/ring_coverage_solver_20261027.cpp'),('assignment','scripts/ring_assignment_solver_20261027.cpp')]:
        if (GEN/f'native/{name}.exe').exists():continue
        run(['clang++','-O3','-std=c++17','-Wall','-Wextra','-I',ROOT/'scripts','-I',GEN/'native',ROOT/src,'-o',GEN/f'native/{name}.exe'],GEN/f'native/{name}.build.retry.log')
    hist=(ROOT/'scripts/progressive_decomposition_20261027.cpp').read_text();combined=GEN/'native/naming_combined.cpp';combined.write_text(hist[:hist.index('int main(')]+(ROOT/'scripts/ring_coverage_naming_20261027.cpp').read_text())
    run(['clang++','-O3','-std=c++17','-I',ROOT/'scripts',combined,'-o',GEN/'native/naming.exe'],GEN/'native/naming.build.log')
    v=subprocess.run([str(GEN/'native/assignment.exe'),'selftest'],capture_output=True,text=True);assert v.returncode==0,v.stderr
    put(OUT/'FINITE_ORACLES.json',dict(**json.loads(v.stdout),clock=clock('Assignment/DP finite oracles checkpoint')))
    put(OUT/'PROTOCOL_STAGE1.json',dict(seed=SEED,model='Exact ring: emit, advance+1, then fixed site-attached swap. Independent bank size27/30 and T_r(r+1) outside bank.',source='4EN4FI fresh all-template char/.12 edited draws, exact nine lengths/all36 opening relationships, same frozen public books and fourgram tables; development source limitation.',rungs='a:phi+bank supplied, swaps unknown. b:phi supplied, bank exact weighted independent initialization, then bank/swaps unknown.',budgets=dict(coverage=300,naming=30,joint=180,workers=4,measure='Awake elapsed under shared load; all cap/initialization/build/analysis time charged globally. Stage1<=3600awake seconds.'),baseline='Unchanged historical greedy/exact all-pair coordinate ascent/16replica coverage solver, early stop100%.',joint='12replica exact ring replay;50%name transpositions, remaining swaps and in b legal bank moves. Objective50*covered+4gram logp; missing token contributes-12 and resets LM history, never filled/projected. T=.2*200^(i/11); exchange8sweeps; best reinjected512sweeps. Selected lexicographically maximum coverage then LM, fixed180s even at100%.',naming='Historical ordinary4gram substitution,30s complete baselines. Incomplete baseline uses seeded random bijection; joint still names only actual hits.',sealing='Both component rung cohorts sealed before truth. New truth under owned generated/truth; workers given ciphertext/components only; sharedOS user, not security isolation. No owner gate or Eye command.',pins=[pin(ROOT/'scripts/ring_assignment_solver_20261027.cpp'),pin(GEN/'native/assignment.exe'),pin(GEN/'native/ring.exe'),pin(GEN/'native/naming.exe')],clock=clock('Stage1 frozen before draws')))
    generate('plant')

def generate(group):
    clock('Before generation '+group);rng=random.Random(SEED+dict(plant=1000,null=2000,generic=3000)[group]);rows=[]
    for lang in ['en','fi']:
        c=corpus(lang);a=len(c['alphabet'])
        for j in range(4):
            stem=f'{group}_{lang}_{j}';rk=None
            if group=='null':ct=null(rng)
            else:
                pt=source(c,rng);k=key(rng,a) if group=='generic' else single83(rng,a);ct=physical(k,pt)
                if group=='generic':assert max(cycle_lengths(k['S']).values())<83
                else:rk=ring_key(k)
                put(GEN/'truth'/f'{stem}.json',dict(plaintext=pt,key=k,ring=rk))
            assert pairs(ct)==PREFIX and list(map(len,ct))==LENGTHS and all(all(x!=y for x,y in zip(s,s[1:])) for s in ct)
            packet=dict(ciphertext=ct,a=a,language=lang,lengths=LENGTHS);put(GEN/'inputs'/f'{stem}.json',packet);write_packet(GEN/'inputs'/f'{stem}.txt',ct)
            if rk:
                supplied(GEN/'inputs'/f'{stem}.full',rk);supplied(GEN/'inputs'/f'{stem}.a',dict(rk,x=[-1]*83,y=[-1]*83))
                supplied(GEN/'inputs'/f'{stem}.b',dict(rk,bank=best_bank(rk['phi'],ct,a),x=[-1]*83,y=[-1]*83))
            rows.append(dict(id=stem,language=lang,packet=pin(GEN/'inputs'/f'{stem}.json')))
    put(OUT/f'INPUTS_{group}.json',dict(seed=SEED+dict(plant=1000,null=2000,generic=3000)[group],rows=rows,clock=clock('Generation checkpoint '+group)))

def coverage(stem,tag,mode,initial,seconds):
    q=read(GEN/'inputs'/f'{stem}.json');op=GEN/'outputs'/f'{stem}.{tag}.json'
    run([GEN/'native/ring.exe',mode,GEN/'inputs'/f'{stem}.txt',q['a'],initial,seconds,SEED+sum(stem.encode())*1031,op],GEN/'outputs'/f'{stem}.{tag}.log');return op
def names(stem,tag,op,seconds=30):
    q=read(GEN/'inputs'/f'{stem}.json');v=read(op);mp=GEN/'inputs'/f'{stem}.{tag}.mapping'
    if v['covered']==sum(LENGTHS):
        ip=GEN/'inputs'/f'{stem}.{tag}.tokens';write_packet(ip,v['tokens']);cp=GEN/'inputs'/f'{stem}.{tag}.coords';cp.write_text(' '.join(map(str,list(range(83))+v['bank'])))
        no=GEN/'outputs'/f'{stem}.{tag}.names.json';run([GEN/'native/naming.exe',ip,q['a'],lm_path(q['language']),cp,seconds,SEED+sum(stem.encode())*1049,no],GEN/'outputs'/f'{stem}.{tag}.names.log');mapping=read(no)['mapping']
    else:
        rng=random.Random(SEED+sum(stem.encode()));letters=list(range(q['a']));rng.shuffle(letters);it=iter(letters);mapping=[next(it) if b else -1 for b in v['bank']]
    mp.write_text(' '.join(map(str,mapping)));return mp
def joint(stem,tag,mode,op,mp,seconds=180):
    q=read(GEN/'inputs'/f'{stem}.json');v=read(op);initial=GEN/'inputs'/f'{stem}.{tag}.joint';supplied(initial,v);out=GEN/'outputs'/f'{stem}.{tag}.joint.json'
    run([GEN/'native/assignment.exe','joint',GEN/'inputs'/f'{stem}.txt',q['a'],initial,mp,lm_path(q['language']),seconds,SEED+sum(stem.encode())*1061,mode,out],GEN/'outputs'/f'{stem}.{tag}.joint.log');return out
def stage1_one(stem,mode):
    clock('Before supplied rung '+stem+'/'+mode)
    op=coverage(stem,mode,mode,GEN/'inputs'/f'{stem}.{mode}',300);mp=names(stem,mode,op);jp=joint(stem,mode,mode,op,mp)
    v=dict(id=stem,mode=mode,baseline=pin(op),output=pin(jp),clock=clock('Supplied rung sealed '+stem+'/'+mode));put(OUT/'seals'/f'{stem}.{mode}.json',v);print(json.dumps(dict(id=stem,mode=mode,covered=read(jp)['covered'])),flush=True);return v
def stage1():
    clock('Before stage1 supplied cohorts');jobs=[(r['id'],m) for m in ['a','b'] for r in read(OUT/'INPUTS_plant.json')['rows']]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(lambda z:stage1_one(*z),jobs))
    put(OUT/'SEALED_STAGE1.json',dict(rows=rows,clock=clock('Both supplied cohorts sealed before reveal')))
    assert clock('Stage1 budget audit')['active_seconds']<=3600
    evaluate_stage1()

def equiv(tokens,pt):
    f={};rev={}
    for row,text in zip(tokens,pt):
        for z,b in zip(row,text):
            if z<0 or z in f and f[z]!=b or b in rev and rev[b]!=z:return False
            f[z]=b;rev[b]=z
    return True
def scoretext(text,lang,a):
    table=lm_path(lang).read_bytes();score=0
    for row in text:
        h=[a-1]*3
        for b in row:
            if b<0:score-=12;h=[a-1]*3
            else:score+=struct.unpack_from('<f',table,4*(((h[0]*a+h[1])*a+h[2])*a+b))[0];h=h[1:]+[b]
    return score
def verify(stem,v):
    q=read(GEN/'inputs'/f'{stem}.json');chk=simulate(v,q['ciphertext']);assert chk['covered']==v['covered'];assert 'tokens' not in v or chk['tokens']==v['tokens'];assert ring_legal(v)
    assert v['phi'][0]==0 and sum(v['bank'])==q['a']
    if v['covered']==sum(LENGTHS):assert encrypt_ring(v,chk['tokens'])==q['ciphertext']
    if 'mapping' in v:
        raw=[[v['mapping'][z] if z>=0 else -1 for z in row] for row in chk['tokens']];assert raw==v['raw'];assert abs(scoretext(raw,q['language'],q['a'])-v['language_score'])<1e-7
        assert sorted(v['mapping'][z] for z in range(83) if v['bank'][z])==list(range(q['a']))
    return chk
def evaluate_stage1():
    read(OUT/'SEALED_STAGE1.json');rows=[]
    for item in read(OUT/'INPUTS_plant.json')['rows']:
        stem=item['id'];tr=read(GEN/'truth'/f'{stem}.json');rk=tr['ring'];q=read(GEN/'inputs'/f'{stem}.json')
        true=simulate(rk,q['ciphertext']);assert true['tokens']==[[rk['phi'][tr['key']['read'][b]] for b in row] for row in tr['plaintext']]
        for mode in ['a','b']:
            base=read(GEN/'outputs'/f'{stem}.{mode}.json');final=read(GEN/'outputs'/f'{stem}.{mode}.joint.json');chk=verify(stem,final);bc=verify(stem,base)
            if mode=='a':assert final['bank']==rk['bank']
            assert final['phi']==rk['phi']
            diffs=[dict(body=j,time=t,planted=x,selected=y) for j,(p,s) in enumerate(zip(true['tokens'],bc['tokens'])) for t,(x,y) in enumerate(zip(p,s)) if x!=y]
            actiondiff=[r for r in range(83) if rk['bank'][r] and (base['x'][r],base['y'][r])!=(rk['x'][r],rk['y'][r])]
            row=dict(id=stem,language=item['language'],mode=mode,baseline_coverage=bc['coverage'],baseline_exact_tokens=equiv(bc['tokens'],tr['plaintext']),baseline_different_sites=len(diffs),baseline_changed_actions=len(actiondiff),baseline_differences=diffs,baseline_seconds=base['awake_seconds'],coverage=chk['coverage'],exact_output=equiv(chk['tokens'],tr['plaintext']),exact_plaintext=final['raw']==tr['plaintext'],correct=sum(x==y for p,s in zip(final['raw'],tr['plaintext']) for x,y in zip(p,s)),language_score=final['language_score'],planted_language_score=scoretext(tr['plaintext'],item['language'],q['a']),joint_seconds=final['awake_seconds'],final_site_differences=sum(x!=y for p,s in zip(true['tokens'],chk['tokens']) for x,y in zip(p,s)))
            np=GEN/'outputs'/f'{stem}.{mode}.names.json'
            if np.exists():nv=read(np);row.update(baseline_language_score=nv['score'],baseline_exact_plaintext=nv['raw']==tr['plaintext'],baseline_correct=sum(x==y for p,s in zip(nv['raw'],tr['plaintext']) for x,y in zip(p,s)))
            rows.append(row)
    put(OUT/'RESULTS_STAGE1.json',dict(rows=rows,clock=clock('Stage1 characterization and plaintext reveal checkpoint')))
    print(json.dumps([{k:r[k] for k in ['id','mode','baseline_coverage','baseline_different_sites','coverage','exact_output','exact_plaintext','correct']} for r in rows]),flush=True)

def clean_start(stem,tag):
    q=read(GEN/'inputs'/f'{stem}.json');begin=awake();steps=[];phi=bank=None
    for h in [24,16,12,8,4,2]:
        v=exact(dict(q,ciphertext=[r[:h] for r in q['ciphertext']]),min(10,max(.1,60-(awake()-begin))),seed=445);steps.append(dict(horizon=h,status=v['status'],awake_seconds=v['awake_seconds']))
        if 'phi' in v:phi=v['phi'];bank=v['bank'];break
        if awake()-begin>=60:break
    if phi is None:phi=list(range(83));bank=best_bank(phi,q['ciphertext'],q['a'])
    p=GEN/'inputs'/f'{stem}.{tag}.clean';supplied(p,dict(phi=phi,bank=bank,x=[-1]*83,y=[-1]*83));return p,dict(steps=steps,awake_seconds=awake()-begin)
def assignment_one(stem,tag,fixed=False,seconds=60):
    clock('Before assignment '+stem+'/'+tag);q=read(GEN/'inputs'/f'{stem}.json')
    if fixed:
        # Export bank alone: do not hand the assignment worker planted phi.
        bank=read_components(GEN/'inputs'/f'{stem}.a')['bank'];ip=GEN/'inputs'/f'{stem}.{tag}.bank_only'
        supplied(ip,dict(phi=list(range(83)),bank=bank,x=[-1]*83,y=[-1]*83));init=dict(method='True bank alone supplied; identity phi overwritten by exact Hungarian solution')
    else:ip,init=clean_start(stem,tag)
    op=GEN/'outputs'/f'{stem}.{tag}.assign.json'
    run([GEN/'native/assignment.exe','assign',GEN/'inputs'/f'{stem}.txt',q['a'],ip,int(fixed),seconds,SEED+sum(stem.encode())*1091,op],GEN/'outputs'/f'{stem}.{tag}.assign.log')
    v=read(op);cp=GEN/'inputs'/f'{stem}.{tag}.assign';supplied(cp,v)
    row=dict(id=stem,tag=tag,initialization=init,output=pin(op),clock=clock('Assignment sealed '+stem+'/'+tag));put(OUT/'seals'/f'{stem}.{tag}.assign.json',row);return row
def assignment_batch(group,tag,fixed=False):
    clock('Before assignment batch '+group+'/'+tag)
    # CP construction is sequential; native assignment restarts follow each CP.
    rows=[assignment_one(r['id'],tag,fixed) for r in read(OUT/f'INPUTS_{group}.json')['rows']]
    put(OUT/f'SEALED_ASSIGN_{group}_{tag}.json',dict(rows=rows,clock=clock('All assignment outputs sealed '+group+'/'+tag)))
def pipeline_one(stem,tag,mode):
    clock('Before assignment-to-physical pipeline '+stem+'/'+tag);op=coverage(stem,tag,mode,GEN/'inputs'/f'{stem}.{tag}.assign',300);mp=names(stem,tag,op);jp=joint(stem,tag,mode,op,mp)
    row=dict(id=stem,tag=tag,baseline=pin(op),output=pin(jp),clock=clock('Pipeline sealed '+stem+'/'+tag));put(OUT/'seals'/f'{stem}.{tag}.pipeline.json',row);print(json.dumps(dict(id=stem,tag=tag,covered=read(jp)['covered'])),flush=True);return row
def pipeline_batch(group,tag,mode):
    rows=read(OUT/f'INPUTS_{group}.json')['rows'];clock('Before physical batch '+group+'/'+tag)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:seals=list(pool.map(lambda r:pipeline_one(r['id'],tag,mode),rows))
    put(OUT/f'SEALED_PIPELINE_{group}_{tag}.json',dict(rows=seals,clock=clock('All physical outputs sealed '+group+'/'+tag)))
def freeze2():
    put(OUT/'PROTOCOL_STAGE2.json',dict(seed=SEED,weights='w(t)=exp(-t/25), full time since body reset. No baseline floor. All observed copies counted, including shared openings; conditional geometry fixed.',assignment='For fixed X, exact maximum-weight83x83Hungarian label-to-coordinate assignment with phi(0)=0. For fixed phi, exact size-A independent cycle DP. Alternate max40iterations until no improvement; random phi restarts with DP bank. Pure-progressive CP solution supplies first start.60awake seconds/case; fixed bank one exact assignment, no pointless restarts.',clean_start='First feasible horizons24/16/12/8/4/2,10s each/max60s;2CPthreads sequential. Seed445. Identity/exact weighted independent bank fallback.',rungs='x:X supplied, recover phi, then swaps+names with phi/bank frozen. u:nothing supplied, then phi/bank/swaps/names mutable in physical pipeline.',physical='Same300s historical coverage +30s naming if complete +180s joint as step1.4own workers. Incomplete baseline seeded random naming; no projected missing tokens.',nulls='8no-double random exact-opening-tree packets +8generic multi-cycle half-active near-class plants. Same clean start,60s assignment,300s coverage,30s complete naming,180s joint, seeds/framing and4workers as u. Separate per-language distributions; no threshold selected before seeing outcomes.',gate='Draft only if nothing supplied selected plaintext>=3/4EN and>=3/4FI with clean null separation. Never run owner gate or actual input in this task.',pins=[pin(ROOT/'scripts/ring_assignment_solver_20261027.cpp'),pin(GEN/'native/assignment.exe')],clock=clock('Stage2 method frozen before assignment/null draws')))
def stage2():
    freeze2();assignment_batch('plant','x',True);assignment_batch('plant','u');pipeline_batch('plant','x','a');pipeline_batch('plant','u','c')
    put(OUT/'STAGE2_CHECKPOINT.json',dict(clock=clock('Stage2 sealed checkpoint')))
def controls():
    clock('Before matched controls')
    for group in ['null','generic']:
        generate(group);assignment_batch(group,'u');pipeline_batch(group,'u','c')
    put(OUT/'CONTROLS_CHECKPOINT.json',dict(clock=clock('Both matched cohorts sealed before reveal')))
def evaluate_pipeline(group,tag):
    read(OUT/f'SEALED_PIPELINE_{group}_{tag}.json');read(OUT/f'SEALED_ASSIGN_{group}_{tag}.json');rows=[]
    for item in read(OUT/f'INPUTS_{group}.json')['rows']:
        stem=item['id'];q=read(GEN/'inputs'/f'{stem}.json');v=read(GEN/'outputs'/f'{stem}.{tag}.joint.json');chk=verify(stem,v);a=read(GEN/'outputs'/f'{stem}.{tag}.assign.json');ac=simulate(a,q['ciphertext']);assert ac['covered']==a['covered']
        bins={}
        for hi in [8,16,20,24,40,83,136]:
            hits=sum(a['bank'][(a['phi'][c]+t)%83] for row in q['ciphertext'] for t,c in enumerate(row[:hi]));n=sum(min(hi,len(row)) for row in q['ciphertext']);bins[str(hi)]=[hits,n]
        row=dict(id=stem,language=item['language'],tag=tag,assignment_seconds=a['awake_seconds'],assignment_restarts=a['restarts'],assignment_iterations=a['iterations'],lap_seconds=a['lap_seconds'],weighted_coverage=a['weighted_coverage'],assignment_coverage=ac['coverage'],early_coverage=bins,coverage=chk['coverage'],covered=chk['covered'],language_score=v['language_score'],language_per_character=v['language_score']/sum(LENGTHS),physical_complete=chk['covered']==sum(LENGTHS),exact_output=False,exact_plaintext=False)
        if group!='null':
            tr=read(GEN/'truth'/f'{stem}.json');row.update(exact_plaintext=v['raw']==tr['plaintext'],correct=sum(x==y for p,s in zip(v['raw'],tr['plaintext']) for x,y in zip(p,s)))
            if tr['ring']:
                rk=tr['ring'];rot=max(range(83),key=lambda k:sum((x-k)%83==y for x,y in zip(a['phi'],rk['phi'])));aligned=[(x-rot)%83 for x in a['phi']];frot=max(range(83),key=lambda k:sum((x-k)%83==y for x,y in zip(v['phi'],rk['phi'])));faligned=[(x-frot)%83 for x in v['phi']];row.update(exact_phi=aligned==rk['phi'],correct_phi=sum(x==y for x,y in zip(aligned,rk['phi'])),rotation=rot,final_exact_phi=faligned==rk['phi'],final_correct_phi=sum(x==y for x,y in zip(faligned,rk['phi'])),exact_output=equiv(chk['tokens'],tr['plaintext']),true_assignment_weighted=sum(math.exp(-t/25)*rk['bank'][(rk['phi'][c]+t)%83] for r in q['ciphertext'] for t,c in enumerate(r))/sum(math.exp(-t/25) for r in q['ciphertext'] for t in range(len(r))),planted_language_score=scoretext(tr['plaintext'],item['language'],q['a']))
        rows.append(row)
    put(OUT/f'RESULTS_{group}_{tag}.json',dict(rows=rows,clock=clock('Pipeline evaluation checkpoint '+group+'/'+tag)));return rows
def evaluate_all():
    read(OUT/'CONTROLS_CHECKPOINT.json');rows={}
    for group,tag in [('plant','x'),('plant','u'),('null','u'),('generic','u')]:rows[group+'_'+tag]=evaluate_pipeline(group,tag)
    ready=all(sum(r['exact_plaintext'] for r in rows['plant_u'] if r['language']==lang)>=3 for lang in ['en','fi'])
    put(OUT/'SUMMARY.json',dict(rows=rows,gate_plaintext_prerequisite=ready,gate_ready=False,gate_protocol_written=False,clock=clock('All stages evaluation checkpoint')));print(json.dumps(dict(ready=ready,plants=[{k:r.get(k) for k in ['id','tag','exact_phi','correct_phi','coverage','exact_output','exact_plaintext']} for tag in ['x','u'] for r in rows['plant_'+tag]])),flush=True)

def read_components(path):
    v=list(map(int,Path(path).read_text().split()));assert len(v)==332
    return {name:v[i*83:(i+1)*83] for i,name in enumerate(['phi','bank','x','y'])}

def continuation():
    clock('Continuation waiting for own stage1 result checkpoint')
    while not (OUT/'RESULTS_STAGE1.json').exists():
        time.sleep(30);clock('Awaiting own stage1 sealed evaluation')
    stage2();controls();evaluate_all()

if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd in ['setup','stage1','stage2','controls','evaluate_all','evaluate_stage1','continuation']:globals()[cmd]()
    elif cmd=='clock':print(json.dumps(clock(' '.join(sys.argv[2:]))))
    else:raise ValueError(cmd)
