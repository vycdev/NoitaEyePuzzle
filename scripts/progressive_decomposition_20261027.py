"""Synthetic-only progressive decomposition; no discovery or reading of Eye inputs."""
import ast
from collections import Counter, defaultdict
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
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'results/progressive_decomposition_20261027'
GEN = OUT/'generated'
LENGTHS = [98,102,117,101,136,123,118,119,113]
CRIBS = [24,24,24,5,9,5,20,20,20]
PREFIX = [24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
SEED = 20261027160124
sys.dont_write_bytecode = True
for d in ['tmp','pip-cache','native','inputs','truth','outputs','development']:
    (GEN/d).mkdir(parents=True,exist_ok=True)
os.environ.update(TEMP=str(GEN/'tmp'),TMP=str(GEN/'tmp'),PIP_CACHE_DIR=str(GEN/'pip-cache'),
                  PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')

def read(p): return json.loads(Path(p).read_bytes())
def put(p,v):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8',newline='\n') as f:
        json.dump(v,f,ensure_ascii=False,separators=(',',':'));f.write('\n')
def pin(p):
    p=Path(p);b=p.read_bytes()
    return dict(path=p.relative_to(ROOT).as_posix(),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def awake():
    x=ctypes.c_ulonglong();assert ctypes.windll.kernel32.QueryUnbiasedInterruptTime(ctypes.byref(x))
    return x.value/1e7
def clock(stage):
    first=json.loads((OUT/'CLOCK.jsonl').read_text().splitlines()[0]);a=awake();now=time.time()
    active=first['initial']+a-first['awake']
    v=dict(stage=stage,utc=datetime.now(timezone.utc).isoformat(),epoch=now,awake=a,
           active_seconds=active,remaining_seconds=14400-active,
           wall_minus_awake_seconds=max(0,now-first['epoch']-a+first['awake']))
    lock=GEN/'tmp/clock.write.lock'
    try:
        with lock.open('xb') as f:f.write(b'0')
    except FileExistsError:pass
    with lock.open('r+b') as guard:
        while True:
            try:
                msvcrt.locking(guard.fileno(),msvcrt.LK_NBLCK,1);break
            except OSError:
                if awake()-a>10:raise
                time.sleep(.005)
        try:
            with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(v)+'\n')
        finally:
            guard.seek(0);msvcrt.locking(guard.fileno(),msvcrt.LK_UNLCK,1)
    if active>=14400:raise TimeoutError('Four-hour measured awake limit')
    return v
def borrow(path,names):
    tree=ast.parse((ROOT/path).read_text(encoding='utf8'))
    nodes=[x for x in tree.body if isinstance(x,(ast.FunctionDef,ast.ClassDef)) and x.name in names]
    assert {x.name for x in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),path,'exec'),globals())
def functions():
    borrow('scripts/anomaly_scan_20261025.py',['lcp','natural_tree','source_packet'])
    borrow('scripts/near_class_recovery_gate_20261025.py',['legal','physical','source','pairs','null'])
    borrow('scripts/near_class_cycle_view_20261026.py',['cycle_lengths','single83'])
    borrow('scripts/lag83_and_progressive_form_20261027.py',['coordinates','write_packet'])
def corpus(lang):return read(ROOT/f'results/near_class_replication_20261025/generated/CORPUS_{lang}.json')

def setup():
    paths=['scripts/anomaly_scan_20261025.py','scripts/near_class_recovery_gate_20261025.py',
           'scripts/near_class_cycle_view_20261026.py','scripts/lag83_and_progressive_form_20261027.py',
           'scripts/near_class_cycle_screen_20261026.cpp',
           'notes/LAG83_AND_PROGRESSIVE_FORM_20261027.md','notes/NEAR_CLASS_CYCLE_VIEW_20261026.md']
    for lang in ['en','fi']:
        paths += [f'results/near_class_replication_20261025/generated/CORPUS_{lang}.json',
                  f'results/lag83_and_progressive_form_20261027/generated/native/lm_{lang}.f32']
    put(OUT/'SCOPE.json',dict(start='2026-10-27T15:59:00+00:00',cap_awake_seconds=14400,
        baseline=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        historical_pins=[pin(ROOT/p) for p in paths],
        owned_paths=['scripts/progressive_decomposition_20261027.py','scripts/progressive_decomposition_20261027.cpp',
            'scripts/progressive_decomposition_repair_20261027.cpp','scripts/progressive_decomposition_closeout_20261027.py',
            'results/progressive_decomposition_20261027/','notes/PROGRESSIVE_DECOMPOSITION_20261027.md',
            'notes/IDEAS.md','README.md','AGENTS.md','research-map.html'],
        model_input_allowlist=paths,
        inputs='Exact named public corpus, historical source/report and frozen language tables only. No historical plaintext/key or Eye input opened or hashed. New synthetic truth separated from explicit solver inputs.',
        geometry=dict(lengths=LENGTHS,opening_lengths=CRIBS,opening_tree=PREFIX),agents=1,subagents=0,
        restrictions='Repository-local writes/temp/cache; no install/download/game/saves/login/contact/external research post/other-process intervention/settings/power or event logs. Requested commit/push authorized.',
        gate_credit=0,clock=clock('Scope checkpoint before development')))

def generate(group,count=4):
    functions();clock('Before generating '+group)
    rng=random.Random(SEED+{'development':0,'pure':1000,'near':2000,'null':3000,'natural':4000}[group]);rows=[]
    for lang in ['en','fi']:
        c=corpus(lang);a=len(c['alphabet'])
        for j in range(count):
            stem=f'{group}_{lang}_{j}'
            if group=='null':
                ct=null(rng);truth=None
            else:
                pt=source_packet(c['text'],c['alphabet'],c['tree'],rng)['plaintext'] if group=='natural' else source(c,rng)
                k=single83(rng,a)
                if group in ['pure','development','natural']:k['transpositions']=[[-1,-1] for _ in range(a)]
                ct=physical(k,pt);phi,lam=coordinates(k)
                assert all(all(x!=y for x,y in zip(s,s[1:])) for s in ct)
                truth=dict(plaintext=pt,key=k,phi=phi,lambda_=lam)
                if group in ['pure','development','natural']:
                    assert all(lam[(phi[v]+t)%83]==pt[b][t] for b,s in enumerate(ct) for t,v in enumerate(s))
                put(GEN/'truth'/f'{stem}.json',truth)
            packet=dict(ciphertext=ct,a=a,language=lang,lengths=LENGTHS,cut=CRIBS)
            put(GEN/'inputs'/f'{stem}.json',packet)
            write_packet(GEN/'inputs'/f'{stem}.txt',ct)
            rows.append(dict(id=stem,language=lang,packet=pin(GEN/'inputs'/f'{stem}.json')))
    put(OUT/f'INPUTS_{group}.json',dict(seed=SEED+{'development':0,'pure':1000,'near':2000,'null':3000,'natural':4000}[group],rows=rows,
        clock=clock('Generation checkpoint '+group)))

def exact(packet,seconds,seed=1,hint=None,forbid=None):
    """Exact clean feasibility. No frequencies, language, plaintext or true coordinates."""
    sys.path.insert(0,str(ROOT/'results/near_class_crib_feasibility_20261025/generated/python-cp'))
    from ortools.sat.python import cp_model
    begin=awake();m=cp_model.CpModel();ct=packet['ciphertext'];a=packet['a'];n=83
    times=[set() for _ in range(n)]
    for s in ct:
        for t,c in enumerate(s):times[c].add(t%n)
    bank=[m.new_bool_var('x'+str(z)) for z in range(n)]
    m.add(sum(bank)==a)
    for z in range(n):m.add(bank[z]+bank[(z+1)%n]<=1)
    choice=[[m.new_bool_var(f'p{c}_{z}') for z in range(n)] for c in range(n)]
    for c in range(n):m.add_exactly_one(choice[c])
    for z in range(n):m.add_exactly_one(choice[c][z] for c in range(n))
    m.add(choice[0][0]==1)
    for c in range(n):
        for z in range(n):
            for t in times[c]:m.add_implication(choice[c][z],bank[(z+t)%n])
    if hint:
        for c,z in enumerate(hint['phi']):m.add_hint(choice[c][z],1)
        if 'bank' in hint:
            for z,v in enumerate(hint['bank']):m.add_hint(bank[z],v)
    if forbid is not None:m.add(sum(choice[c][z] for c,z in enumerate(forbid))<=n-1)
    s=cp_model.CpSolver();s.parameters.max_time_in_seconds=max(.001,seconds-(awake()-begin))
    s.parameters.num_search_workers=2;s.parameters.random_seed=seed;s.parameters.max_memory_in_mb=2048
    status=s.solve(m)
    out=dict(status=s.status_name(status),awake_seconds=awake()-begin,unique_label_times=sum(map(len,times)),
             statistics=s.response_stats(),method='Exact83x83one-hot phi bijection, phi(0)=0, exactly A independent ring-bank sites; each observed label/time implies occupied site. No LM or truth.')
    if status in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
        out.update(phi=[next(z for z in range(n) if s.value(choice[c][z])) for c in range(n)],bank=[s.value(x) for x in bank])
    return out

def cp_run(stem,seconds=120,tag='exact'):
    clock('Before exact clean solver '+stem)
    v=exact(read(GEN/'inputs'/f'{stem}.json'),seconds,seed=241)
    p=GEN/'outputs'/f'{stem}.{tag}.json';put(p,v)
    put(OUT/'seals'/f'{stem}.{tag}.json',dict(output=pin(p),clock=clock('Exact solver checkpoint '+stem)))
    print(json.dumps(dict(id=stem,**{k:v[k] for k in ['status','awake_seconds','unique_label_times']})),flush=True)

def build():
    clock('Before native decomposition build')
    src=ROOT/'scripts/progressive_decomposition_20261027.cpp';dest=GEN/'native/decomposition.exe'
    cmd=['clang++','-O3','-std=c++17','-Wall','-Wextra',str(src),'-o',str(dest)]
    v=subprocess.run(cmd,cwd=GEN/'tmp',capture_output=True,text=True)
    (GEN/'native/build.log').write_text(v.stdout+v.stderr)
    assert v.returncode==0,v.stderr
    put(OUT/'BUILD.json',dict(command=cmd,source=pin(src),binary=pin(dest),clock=clock('Native build checkpoint')))

def native_run(stem,stage,seconds=60,coords_tag='exact',robust=0):
    clock(f'Before {stage} {stem}')
    packet=read(GEN/'inputs'/f'{stem}.json');a=packet['a'];lang=packet['language']
    out=GEN/'outputs'/f'{stem}.{stage}.json'
    cmd=[str(GEN/'native/decomposition.exe'),stage.split('_')[0],str(GEN/'inputs'/f'{stem}.txt'),str(a)]
    if stage.startswith('B'):
        v=read(GEN/'outputs'/f'{stem}.{coords_tag}.json')
        coords=GEN/'inputs'/f'{stem}.{coords_tag}.coords'
        if not coords.exists():
            coords.write_text(' '.join(map(str,v['phi']+v['bank'])))
        table=GEN/f'native/channel_{lang}.f32' if stage=='B_channel' else ROOT/f'results/lag83_and_progressive_form_20261027/generated/native/lm_{lang}.f32'
        cmd += [str(table),str(coords)]
    cmd += [str(seconds),str((SEED+sum(stem.encode())*1031)%(2**63)),str(out),str(robust)]
    assert not out.exists()
    with (GEN/'outputs'/f'{stem}.{stage}.log').open('x') as log:
        r=subprocess.run(cmd,cwd=GEN/'tmp',stdout=log,stderr=subprocess.STDOUT)
    assert r.returncode==0,(GEN/'outputs'/f'{stem}.{stage}.log').read_text()
    seal=dict(output=pin(out),command=cmd,clock=clock(f'{stage} seal checkpoint {stem}'))
    put(OUT/'seals'/f'{stem}.{stage}.json',seal)
    print(json.dumps(dict(event='sealed',id=stem,stage=stage)),flush=True)

def batch(group,stage,seconds=60,coords_tag='exact',robust=0):
    from concurrent.futures import ThreadPoolExecutor
    rows=read(OUT/f'INPUTS_{group}.json')['rows']
    clock(f'Before batch {group}/{stage}')
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures=[pool.submit(native_run,r['id'],stage,seconds,coords_tag,robust) for r in rows]
        for f in futures:f.result()
    put(OUT/f'SEALED_{group}_{stage}.json',dict(outputs=[pin(GEN/'outputs'/f'{r["id"]}.{stage}.json') for r in rows],
                                             clock=clock(f'All {group}/{stage} sealed before reveal')))

def freeze(group):
    clock('Before freeze '+group)
    protocol=dict(group=group,framing='83card single cycle, nine exact body lengths, output-before-update, t=0 reset each body, D absorbed; phi(0)=0 gauge.',
        source=('Exact unedited natural corpus windows, same opening tree; separate diagnostic of rare-name failure from random source edits.' if group=='natural' else 'Two already public development books; historical exact opening tree/all-template char.12 Poisson edits. New random draws. Same-book LM is a limitation.'),
        input_counts='4 English +4 Finnish plants' if group!='null' else '4 English-alphabet +4 Finnish-alphabet independently random no-double exact-opening-tree packets',
        solver_A='16-replica concentration tempering, coverage+.001 sum weighted h^2;75%phi transpositions/25%legal independent-bank moves;T .3*100^(i/15); hottest reset4096sweeps. No LM or known plaintext. 60awake elapsed seconds/case, four own processes per batch.',
        exact_fallback='Clean one-hot phi/bank CP-SAT exact constraints,120awake seconds including build,2own solver threads; no LM. No answer or hint supplied. Also forbid selected phi and check uniqueness at30s.',
        robust_maxsat='Near/null only: separately recorded integer robust max-coverage CP model, annealer ciphertext-only hint and at least its weighted coverage;240awake seconds/case, two cases/twoCPthreads each. Unknown/timeout earns no exclusion. B_maxsat separately60s, no regrading of A/B.',
        solver_B='Independent simple-substitution anneal on occupied coordinates; 120000proposals/restart,T=max(.08,10*(1-step/120000)^2); full fourgram score for pure, capped at-5 for near/null. No crib or source-window matching;60awake elapsed seconds/case,four own workers.',
        robust_A='Near/null weights1+4exp(-t/25), pure weights1; raw missing always incorrect; final greedy LM fills missing coordinates only and is reported as projection, not physical decryption.',
        diagnostics='Exact phi up to common rotation, best aligned coordinate fraction, position fraction in true X; full exact plaintext, overall/pre-divergence/post-divergence/first40post, t bins0:20:40:60:80:100:end and since-divergence bins. No approximate accuracy earns gate credit.',
        order='All8A outputs sealed before coordinate truth evaluation; all8B before plaintext evaluation. Exact fallback all8sealed first. Solver explicit packet paths only; sharedOS user, not security isolation.',
        stage_gate='Proceed near only once pure failure is understood via exact model or successful clean recovery. Repair only with meaningful approximate coordinates; otherwise supplied-coordinate ceilings diagnose disturbance. Nulls same frozen A/B scoring and budgets as near.',
        gate='This is synthetic feasibility, not owner gate. No actual-input access under any result. Later protocol only if near or repair high accuracy. Owner exact plaintext>=3/4fresh + nonreadable matched nulls remains unchanged.',
        pins=[pin(ROOT/'scripts/progressive_decomposition_20261027.cpp'),pin(GEN/'native/decomposition.exe')],
        exact_function_sha256=hashlib.sha256(ast.get_source_segment(Path(__file__).read_text(),next(n for n in ast.parse(Path(__file__).read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='exact')).encode()).hexdigest(),
        seed=SEED+{'pure':1000,'near':2000,'null':3000,'natural':4000}[group],clock=clock('Frozen before fresh draws '+group))
    put(OUT/f'PROTOCOL_{group}.json',protocol)

def stats(ct,phi,bank):
    h=Counter((phi[v]+t)%83 for s in ct for t,v in enumerate(s));n=sum(h.values())
    return dict(coverage=sum(h[z] for z in range(83) if bank[z])/n,
        entropy=-sum(v/n*math.log(v/n) for v in h.values()),ic=sum(v*(v-1) for v in h.values())/(n*(n-1)),
        support=len(h),max_frequency=max(h.values())/n)

def coord_evaluate(group,tag):
    rows=[]
    for r in read(OUT/f'INPUTS_{group}.json')['rows']:
        stem=r['id'];q=read(GEN/'inputs'/f'{stem}.json');v=read(GEN/'outputs'/f'{stem}.{tag}.json')
        row=dict(id=stem,language=r['language'],status=v.get('status','HEURISTIC'),awake_seconds=v['awake_seconds'])
        if 'phi' in v:
            row.update(stats(q['ciphertext'],v['phi'],v['bank']))
            if group!='null':
                truth=read(GEN/'truth'/f'{stem}.json');p=truth['phi'];lam=truth['lambda_']
                rotation=max(range(83),key=lambda k:sum((x-k)%83==y for x,y in zip(v['phi'],p)))
                aligned=[(x-rotation)%83 for x in v['phi']]
                row.update(rotation=rotation,exact_phi=aligned==p,correct_coordinates=sum(x==y for x,y in zip(aligned,p)),
                    position_in_true_X=sum(lam[(aligned[c]+t)%83]>=0 for s in q['ciphertext'] for t,c in enumerate(s))/sum(LENGTHS),
                    true_stats=stats(q['ciphertext'],p,[int(x>=0) for x in lam]))
        rows.append(row)
    put(OUT/f'COORDINATES_{group}_{tag}.json',dict(rows=rows,clock=clock(f'Coordinate reveal after {group}/{tag} sealed')))
    print(json.dumps(rows),flush=True)

def accuracy(pt,out):
    masks=dict(overall=[(b,t) for b,n in enumerate(LENGTHS) for t in range(n)],
        before_divergence=[(b,t) for b,n in enumerate(CRIBS) for t in range(n)],
        after_divergence=[(b,t) for b,n in enumerate(LENGTHS) for t in range(CRIBS[b],n)],
        first40_after=[(b,t) for b,n in enumerate(LENGTHS) for t in range(CRIBS[b],min(n,CRIBS[b]+40))])
    for lo,hi in [(0,20),(20,40),(40,60),(60,80),(80,100),(100,136)]:
        masks[f'reset_{lo}_{hi}']=[(b,t) for b,n in enumerate(LENGTHS) for t in range(lo,min(hi,n))]
        masks[f'post_{lo}_{hi}']=[(b,t) for b,n in enumerate(LENGTHS) for t in range(CRIBS[b]+lo,min(CRIBS[b]+hi,n))]
    return dict(exact=pt==out,counts={k:[sum(pt[b][t]==out[b][t] for b,t in ix),len(ix)] for k,ix in masks.items()})

def text_evaluate(group,tag='B'):
    rows=[]
    for r in read(OUT/f'INPUTS_{group}.json')['rows']:
        stem=r['id'];v=read(GEN/'outputs'/f'{stem}.{tag}.json')
        row=dict(id=stem,language=r['language'],score=v['score'],projected_logp=v['projected_logp'],
                 projected_cross_entropy=-v['projected_logp']/sum(LENGTHS),missing=v['missing'],
                 awake_seconds=v['awake_seconds'],max_cache_error=v['max_cache_error'])
        if group!='null':
            truth=read(GEN/'truth'/f'{stem}.json');row.update(raw=accuracy(truth['plaintext'],v['raw']),projected=accuracy(truth['plaintext'],v['projected']))
        rows.append(row)
    put(OUT/f'PLAINTEXT_{group}_{tag}.json',dict(rows=rows,clock=clock(f'Text reveal after all {group}/{tag} sealed')))
    print(json.dumps(rows),flush=True)

def maxsat(packet,seconds=240,hint=None,seed=243):
    """Robust read coverage; misses are shared by identical (label, t mod83)."""
    sys.path.insert(0,str(ROOT/'results/near_class_crib_feasibility_20261025/generated/python-cp'))
    from ortools.sat.python import cp_model
    begin=awake();m=cp_model.CpModel();n=83;a=packet['a'];events=Counter()
    for body in packet['ciphertext']:
        for t,c in enumerate(body):events[c,t%n]+=round(1000*(1+4*math.exp(-t/25)))
    bank=[m.new_bool_var('x'+str(z)) for z in range(n)]
    m.add(sum(bank)==a)
    for z in range(n):m.add(bank[z]+bank[(z+1)%n]<=1)
    choice=[[m.new_bool_var(f'p{c}_{z}') for z in range(n)] for c in range(n)]
    for c in range(n):m.add_exactly_one(choice[c])
    for z in range(n):m.add_exactly_one(choice[c][z] for c in range(n))
    m.add(choice[0][0]==1);miss={}
    for (c,t),weight in events.items():
        v=m.new_bool_var(f'm{c}_{t}');miss[c,t]=v
        for z in range(n):m.add_bool_or([choice[c][z].Not(),bank[(z+t)%n],v])
    m.minimize(sum(events[k]*v for k,v in miss.items()))
    if hint:
        for c,z in enumerate(hint['phi']):
            for j in range(n):m.add_hint(choice[c][j],int(j==z))
        for z,v in enumerate(hint['bank']):m.add_hint(bank[z],v)
        for (c,t),v in miss.items():m.add_hint(v,1-hint['bank'][(hint['phi'][c]+t)%n])
        m.add(sum(events[k]*v for k,v in miss.items())<=sum(w*(1-hint['bank'][(hint['phi'][c]+t)%n]) for (c,t),w in events.items()))
    s=cp_model.CpSolver();s.parameters.max_time_in_seconds=max(.001,seconds-(awake()-begin))
    s.parameters.num_search_workers=2;s.parameters.random_seed=seed;s.parameters.max_memory_in_mb=2048
    status=s.solve(m);out=dict(status=s.status_name(status),awake_seconds=awake()-begin,
        unique_label_times=len(events),statistics=s.response_stats(),method='Exact model for max robust coverage, not promised optimal in budget; integer weights round1000*(1+4exp(-t/25)). No language or truth.')
    if status in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
        out.update(phi=[next(z for z in range(n) if s.value(choice[c][z])) for c in range(n)],bank=[s.value(x) for x in bank],
                   weighted_misses=s.objective_value,bound=s.best_objective_bound)
    elif hint:
        out.update(phi=hint['phi'],bank=hint['bank'],fallback='Unchanged ciphertext-only annealer incumbent; no CP incumbent')
    return out

def maxsat_batch(group,seconds=240):
    from concurrent.futures import ThreadPoolExecutor
    rows=read(OUT/f'INPUTS_{group}.json')['rows'];clock('Before robust MaxSAT batch '+group)
    def run(r):
        stem=r['id'];v=maxsat(read(GEN/'inputs'/f'{stem}.json'),seconds,read(GEN/'outputs'/f'{stem}.A.json'))
        p=GEN/'outputs'/f'{stem}.maxsat.json';put(p,v)
        put(OUT/'seals'/f'{stem}.maxsat.json',dict(output=pin(p),clock=clock('MaxSAT seal '+stem)))
        print(json.dumps(dict(id=stem,status=v['status'],awake_seconds=v['awake_seconds'])),flush=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        for f in [pool.submit(run,r) for r in rows]:f.result()
    put(OUT/f'SEALED_{group}_maxsat.json',dict(outputs=[pin(GEN/'outputs'/f'{r["id"]}.maxsat.json') for r in rows],clock=clock('MaxSAT all sealed '+group)))

def repair_prepare():
    functions();clock('Before global repeated-action repair build/controls')
    src=ROOT/'scripts/progressive_decomposition_repair_20261027.cpp';dest=GEN/'native/repair.exe'
    cmd=['clang++','-O3','-std=c++17','-Wall','-Wextra',str(src),'-o',str(dest)]
    v=subprocess.run(cmd,cwd=GEN/'tmp',capture_output=True,text=True)
    (GEN/'native/repair_build.log').write_text(v.stdout+v.stderr)
    assert v.returncode==0,v.stderr
    rows=[]
    for r in read(OUT/'INPUTS_near.json')['rows']:
        stem=r['id'];q=read(GEN/'inputs'/f'{stem}.json');truth=read(GEN/'truth'/f'{stem}.json');phi=truth['phi'];lam=truth['lambda_']
        initial=GEN/'development'/f'{stem}.oracle.coords';initial.write_text(' '.join(map(str,phi+lam)))
        swaps=GEN/'development'/f'{stem}.oracle.swaps'
        pairs=[sorted([phi[x],phi[y]]) if x>=0 else [-1,-1] for x,y in truth['key']['transpositions']]
        swaps.write_text(' '.join(str(z) for pair in pairs for z in pair))
        out=GEN/'development'/f'{stem}.oracle.repair.json'
        cmd=[str(dest),str(GEN/'inputs'/f'{stem}.txt'),str(q['a']),str(ROOT/f'results/lag83_and_progressive_form_20261027/generated/native/lm_{r["language"]}.f32'),str(initial),'0','29',str(out),str(swaps)]
        v=subprocess.run(cmd,cwd=GEN/'tmp',capture_output=True,text=True);assert v.returncode==0,v.stderr
        outv=read(out);assert outv['missing']==0 and outv['plaintext']==truth['plaintext']
        assert physical(truth['key'],outv['plaintext'])==q['ciphertext']
        rows.append(dict(id=stem,characters=sum(LENGTHS),missing=0,exact=True))
    put(OUT/'REPAIR_CONTROLS.json',dict(source=pin(src),binary=pin(dest),rows=rows,
        method='Independent physical deck versus progressive-frame O(1) update; full supplied key only, all globally repeated actions. No recovery credit.',clock=clock('Repair controls checkpoint')))
    put(OUT/'PROTOCOL_repair.json',dict(
        inputs='Same8near packets; ciphertext-only frozen A/B incumbents. Previously evaluated plants, exploratory feasibility, no fresh gate credit.',
        law='Same83cycle legal nonadjacent bank and identity/single swap for each letter. Every action proposal is replayed at every occurrence across all9reset bodies. Q/read/letter coordinate repairs admitted; no completeness claim.',
        score='Physical inverse decoder, valid read fixes letter; invalid read uses conditional LM mode, counted missing and penalized8; every output contributes max(-5,logP4). Return best score; any nonzero missing forbids physical-witness claim. No plaintext edits counted as exact without independent full reencryption.',
        proposals='16tempered chains,T .5*100^(i/15),65%swap-row changes (including identity),15%letter swaps,15%phi transpositions including anchor+global regauge,5%read moves; all key legality checked; hottest reset4096sweeps.',
        budget='240awake elapsed seconds/case, four own native workers per batch; all8outputs sealed before repair accuracy reveal. Supplied-key controls separate.',
        pins=[pin(src),pin(dest)],clock=clock('Repair frozen before approximate repair executions')))

def repair_batch(seconds=240,tag='repair',coord_tag='A',letter_tag='B'):
    from concurrent.futures import ThreadPoolExecutor
    read(OUT/'REPAIR_CONTROLS.json');read(OUT/f'PROTOCOL_{tag}.json')
    rows=read(OUT/'INPUTS_near.json')['rows'];clock('Before Stage3 physical repair')
    def run(r):
        stem=r['id'];q=read(GEN/'inputs'/f'{stem}.json');a=read(GEN/'outputs'/f'{stem}.{coord_tag}.json');b=read(GEN/'outputs'/f'{stem}.{letter_tag}.json')
        initial=GEN/'inputs'/f'{stem}.{tag}.coords';initial.write_text(' '.join(map(str,a['phi']+b['mapping'])))
        out=GEN/'outputs'/f'{stem}.{tag}.json'
        cmd=[str(GEN/'native/repair.exe'),str(GEN/'inputs'/f'{stem}.txt'),str(q['a']),str(ROOT/f'results/lag83_and_progressive_form_20261027/generated/native/lm_{r["language"]}.f32'),str(initial),str(seconds),str(SEED+sum(stem.encode())*31),str(out),'-']
        assert not out.exists()
        with (GEN/'outputs'/f'{stem}.{tag}.log').open('x') as log:v=subprocess.run(cmd,cwd=GEN/'tmp',stdout=log,stderr=subprocess.STDOUT)
        assert v.returncode==0,(GEN/'outputs'/f'{stem}.{tag}.log').read_text()
        put(OUT/'seals'/f'{stem}.{tag}.json',dict(output=pin(out),command=cmd,clock=clock(f'{tag} seal '+stem)))
        print(json.dumps(dict(event='sealed',id=stem,stage=tag)),flush=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        for f in [pool.submit(run,r) for r in rows]:f.result()
    put(OUT/f'SEALED_near_{tag}.json',dict(outputs=[pin(GEN/'outputs'/f'{r["id"]}.{tag}.json') for r in rows],clock=clock(f'All8{tag} outputs sealed before repair reveal')))

def repair_evaluate(tag='repair'):
    functions();read(OUT/f'SEALED_near_{tag}.json');rows=[]
    for r in read(OUT/'INPUTS_near.json')['rows']:
        stem=r['id'];q=read(GEN/'inputs'/f'{stem}.json');truth=read(GEN/'truth'/f'{stem}.json');v=read(GEN/'outputs'/f'{stem}.{tag}.json');phi=v['phi'];inv=[phi.index(z) for z in range(83)]
        k=dict(S=[inv[(phi[c]+82)%83] for c in range(83)],read=[inv[v['lambda'].index(b)] for b in range(q['a'])],
               transpositions=[sorted([inv[x],inv[y]]) if x>=0 else [-1,-1] for x,y in v['transpositions']])
        assert legal(k);encoded=physical(k,v['plaintext']);mismatches=sum(x!=y for p,c in zip(encoded,q['ciphertext']) for x,y in zip(p,c));reencrypt=mismatches==0;assert mismatches==v['missing']
        rows.append(dict(id=stem,language=r['language'],accuracy=accuracy(truth['plaintext'],v['plaintext']),score=v['score'],
            missing=v['missing'],initial_missing=v['initial_missing'],reencryption=reencrypt,awake_seconds=v['awake_seconds'],proposals=v['proposals']))
    put(OUT/('REPAIR_RESULTS.json' if tag=='repair' else f'REPAIR_RESULTS_{tag}.json'),dict(rows=rows,clock=clock(f'Stage3{tag} evaluation checkpoint')))
    print(json.dumps([(r['id'],r['accuracy']['counts']['overall'],r['missing']) for r in rows]),flush=True)

def channel_prepare():
    clock('Before noisy-context substitution diagnostic freeze')
    sys.path.insert(0,str(ROOT/'results/anomaly_scan_20261025/generated/python'))
    import numpy as np
    rows=[]
    for lang in ['en','fi']:
        c=corpus(lang);a=len(c['alphabet']);ids=np.array([c['alphabet'].index(x) for x in c['text']],dtype=np.int32)
        gram=ids[:-3].copy()
        for j in range(1,4):gram=gram*a+ids[j:len(ids)-3+j]
        table=np.bincount(gram,minlength=a**4).astype(np.float64).reshape((a,)*4)
        uni=np.bincount(ids,minlength=a)+.5;uni=uni/uni.sum()
        prior=np.einsum('i,j,k,l->ijkl',uni,uni,uni,uni)
        table+=1000*prior;table/=table.sum()
        for axis in range(4):table=.5*table+.5*table.sum(axis=axis,keepdims=True)/a
        table=table/table.sum(axis=3,keepdims=True)
        path=GEN/f'native/channel_{lang}.f32';assert not path.exists();np.log(table).astype('<f4').tofile(path)
        rows.append(dict(language=lang,table=pin(path),corpus=pin(ROOT/f'results/near_class_replication_20261025/generated/CORPUS_{lang}.json')))
    put(OUT/'PROTOCOL_channel.json',dict(rows=rows,q=.5,method='Fourgram joint empirical count +1000iid-unigram prior; independent50%uniform-replacement convolution on all4axes, then conditional last-letter normalization. B_channel uses unchanged native simple-substitution annealer,60s/case,no cap. Missing contexts retain historicalSPACE masking, a limitation.',
        inputs='Same sealed8near A coordinates; exploratory diagnostic after baseline text reveal, no regrading or gate credit. Same table/search applied later to nulls.',clock=clock('Noisy-context table/settings frozen before B_channel runs')))

if __name__=='__main__':
    action=sys.argv[1]
    if action=='setup':setup()
    elif action=='generate':generate(sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 4)
    elif action=='cp':cp_run(sys.argv[2],float(sys.argv[3]) if len(sys.argv)>3 else 120)
    elif action=='build':build()
    elif action=='native':native_run(sys.argv[2],sys.argv[3],float(sys.argv[4]),sys.argv[5] if len(sys.argv)>5 else 'exact',int(sys.argv[6]) if len(sys.argv)>6 else 0)
    elif action=='batch':batch(sys.argv[2],sys.argv[3],float(sys.argv[4]),sys.argv[5] if len(sys.argv)>5 else 'exact',int(sys.argv[6]) if len(sys.argv)>6 else 0)
    elif action=='freeze':freeze(sys.argv[2])
    elif action=='coords':coord_evaluate(sys.argv[2],sys.argv[3])
    elif action=='text':text_evaluate(sys.argv[2],sys.argv[3] if len(sys.argv)>3 else 'B')
    elif action=='maxsat':maxsat_batch(sys.argv[2],float(sys.argv[3]) if len(sys.argv)>3 else 240)
    elif action=='repair_prepare':repair_prepare()
    elif action=='repair':repair_batch(float(sys.argv[2]) if len(sys.argv)>2 else 240,*(sys.argv[3:]))
    elif action=='repair_evaluate':repair_evaluate(sys.argv[2] if len(sys.argv)>2 else 'repair')
    elif action=='channel_prepare':channel_prepare()
    else:raise ValueError(action)
