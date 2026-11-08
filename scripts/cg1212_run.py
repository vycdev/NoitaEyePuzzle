"""Owner-directed CARRY puzzle gate; frozen scientific functions, new I/O only.

Use stage0, gate, eye, tail, close. No queue submission and no other-clone writes.
The inherited decoder, source law, native serializer, search, selector and gate
decision are imported unchanged. All writes are in this step's owned namespace.
"""
import sys
sys.dont_write_bytecode = True
import sk1208_gate as gate
import sk1208_run as run
from sk1208_run import (ROOT, OLD, PY, read, write, pin, utc, config, compact,
                        check, encode, draw, structural_null, native_text)
import datetime as dt
import hashlib, json, os, pathlib, shutil, subprocess, time

R = ROOT/'results/carrygate_1212_20261108'
G = ROOT/'generated/cg1212'
FROZEN = ROOT/'results/skelr3_1208_20261108'
START = dt.datetime.fromisoformat('2026-11-08T23:10:02+00:00')
DEADLINE = START + dt.timedelta(hours=4)
for p in [R, G, *[G/v for v in ('tmp','cache','inputs','answers','outputs','logs')]]:
    p.mkdir(parents=True, exist_ok=True)
for k in ('TMPDIR','TMP','TEMP'): os.environ[k] = str(G/'tmp')
os.environ['XDG_CACHE_HOME'] = str(G/'cache')

def remaining(): return (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()

def clock(stage, **kw):
    row = dict(stage=stage, utc=utc(), charged_seconds=14400-remaining(), remaining_seconds=remaining(), **kw)
    with (R/'CLOCK1212.jsonl').open('a') as f: f.write(json.dumps(row)+'\n')
    print(json.dumps(row), flush=True)
    assert remaining()>0, 'HARD_TIME_LIMIT'
    return row

def disk(where):
    free=shutil.disk_usage(ROOT).free
    clock('disk_guard', where=where, free_bytes=free)
    with (R/'DISK1212.jsonl').open('a') as f: f.write(json.dumps(dict(utc=utc(),where=where,free_bytes=free))+'\n')
    return free

def report():
    gate_result=read(R/'GATE1212.json') if (R/'GATE1212.json').exists() else {'status':'NOT_RUN'}
    eye=read(R/'EYE1212.json') if (R/'EYE1212.json').exists() else {'status':'NOT_RUN'}
    tail=read(R/'TAIL1212.json') if (R/'TAIL1212.json').exists() else {'status':'NOT_RUN'}
    readable=eye.get('readable',False)
    first=eye['exact_text'] if eye.get('exact_text') else 'No readable Eye text appeared. Synthetic practice recovery is reported separately below.'
    lines=[first,'', '# CARRYGATE — step 1212, lane 1','',
        f'Start {START.isoformat()}; deadline {DEADLINE.isoformat()}. UTC elapsed is charged as awake time on the owner-declared nonsleeping Mac. A 1,200-second closeout reserve is enforced before every full-cap call. No subagents, queue submissions, other-process intervention or other-clone writes. At most two single-thread native children, each monitored with a 6 GiB cap; disk checked before every child and every ten minutes, with a 5 GiB launch floor. All child scratch is deleted after sealing.', '',
        'The frozen 1208 source, model, skeleton, native binaries, serializer, search order, 1,800-second gate caps, selector, null law and owner decision rule are unchanged. This driver redirects only artifact locations, deadline/logging and checkpoints; it invokes the frozen generate/gate functions. The old GATE1208 NOT_RUN_TIME_LIMIT receipt is preserved. The copied freeze files retain their bytes. All eight raw gate outputs are sealed before opening answers; input/answer separation is procedural under one executor, not operating-system isolation. Language enters only the frozen selector after sealing.', '',
        f"Gate: **{gate_result['status']}**.", '', '|Plant|Language|Correct / 1027|Native seconds|Status|', '|---|---|---:|---:|---|']
    for i,g in enumerate(gate_result.get('grades',[])):
        lines.append(f"|{i}|{['EN','EN','FI','FI'][i]}|{g.get('correct')}|{g.get('seconds',0):.3f}|{g['status']}|")
    lines += ['', 'Gate nulls: '+json.dumps(gate_result.get('nulls',[]),sort_keys=True)+'.', '',
        f"Eye: **{eye['status']}**. "+eye.get('summary','No Eye bytes read before a passing gate and pushed FREEZE1212.'), '',
        'Parents: '+json.dumps(eye.get('parents',[]),sort_keys=True)+'.','',
        'Tail: '+json.dumps(tail,sort_keys=True)+'.','',
        'Prior exposure: all-nine public openings, rejoin mask, aligned isomorphisms and the S2 literal-copy hypothesis were already used. Previous AF/PROUHET13-host Eye calls and their parents were UNSAT. This is the first frozen CARRY+S2 actual-input test, conditional on owner-gate PASS; no held-out Eye claim. CARRY carries the previous plaintext letter between bodies, despite stale inherited model descriptive strings that say reset. The pinned executable and scalar replay implement carry=True. R here means no literal letter crib; the frozen Eye call retains S2 equality ties exactly as the 1208 gate script specifies.', '',
        'Caps fail plant recovery and remain UNKNOWN for model exclusion. Successful plants require at least 1,007/1,027 correct plus selected and planted legal keys re-encrypting all bodies; both witnesses certify every residual difference. Complete UNSAT exclusions apply only to the exact frozen host/menu/framing/skeleton. Depth is a visited chronological prefix, not recovered text or a certified maximum legal prefix. The frozen fd=0 call does not export a first-death cell; root rejection is identified only when the exported counters prove no chronological branch was reached.', '',
        'Housekeeping: lane 1 folds available pending rows byte for byte, updates the five-sentence daily summary and Tier 1 rows, and rebuilds/tests the research map. Historical receipts and AGENTS.md are preserved. No private fixture, historical Eye answer, game/save/login/contact, external research post, installation, system/power settings or power/event logs. Git delivery is the only network write. Compact receipts are in results/carrygate_1212_20261108; bulk/cache/temp are in generated/cg1212. Reproduction uses this script with the pinned 1208 dependencies; existing-output guards prevent repeating sealed calls.', '',
        'NEXT: '+('Investigate the independent host-core result before changing the frozen CARRY model.' if eye['status']=='UNSAT' else 'Complete the highest-priority full-cap synthetic diagnostic recorded in REQUEST_DRAFT_1212 or TAIL1212.'),'']
    (ROOT/'notes/CARRYGATE_20261108.md').write_text('\n'.join(lines))

def checkpoint(message):
    report()
    paths=[str(p.relative_to(ROOT))for p in (ROOT/'scripts').glob('cg1212_*.py')]+['results/carrygate_1212_20261108','notes/CARRYGATE_20261108.md','.gitignore']
    subprocess.run(['git','add','--',*paths],check=True)
    subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    if subprocess.run(['git','diff','--cached','--quiet']).returncode==0: return
    subprocess.run(['git','-c','pack.threads=1','commit','-m','CARRYGATE step1212: '+message],check=True)
    for _ in range(12):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode==0: return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True)
    raise RuntimeError('Push retries exhausted')

# Frozen functions retain their original code and share only these I/O adapters.
for mod in (run,gate):
    mod.R=R; mod.G=G; mod.START=START; mod.DEADLINE=DEADLINE
    mod.clock=clock; mod.remaining=remaining; mod.checkpoint=checkpoint
run.disk=disk

def frozen():
    f=read(FROZEN/'DECODER_FREEZE1208.json')
    for p in f['pins']: assert pin(ROOT/p['path'])==p, ('FROZEN_INPUT_CHANGED',p['path'])
    for name in ('DECODER_FREEZE1208.json','GATE_FREEZE1208.json','REQUEST_DRAFT_1208.json'):
        p=FROZEN/name
        assert p.read_bytes()==subprocess.check_output(['git','show','824714066:'+str(p.relative_to(ROOT))]), ('FROZEN_INPUT_CHANGED',name)
    return f

def stage0():
    clock('stage0_before'); assert disk('stage0')>=5*1024**3
    f=frozen()
    for name in ('DECODER_FREEZE1208.json','GATE_FREEZE1208.json'):
        assert not (R/name).exists(); shutil.copyfile(FROZEN/name,R/name)
    # Explicit owner-directed concurrency; scientific settings remain frozen.
    write(R/'MATCHED1208.json',dict(next_workers=2,scheduling_only=True))
    clock('stage0_controls_before')
    assert run.controls('CARRY'), 'FAILED_CONTROL'
    assert 14400-remaining()<1500, 'STAGE0_TIME_LIMIT'
    write(R/'STAGE01212.json',dict(status='PASS',controls=pin(R/'CONTROLS_CARRY1208.json'),frozen_test='PASS; run once before adapter import',Eye_path_exists=pathlib.Path(f['Eye']['packet_source']).is_file(),Eye_bytes_read_or_hashed=False))
    checkpoint('stage0 frozen pins and CARRY controls PASS')

def stage1():
    clock('stage1_before'); f=frozen()
    assert read(R/'STAGE01212.json')['status']=='PASS'
    missing=sum(not (R/f'SEAL_gate_{i}{suffix}.json').exists()for i in range(4)for suffix in ('','_null'))
    assert remaining()>=((missing+1)//2)*1800+1200, 'Remaining full frozen gate calls do not fit'
    if not (R/'GATE_INPUT1208.json').exists():gate.generate(f)
    else:assert read(R/'GATE_INPUT1208.json')['freeze']==pin(R/'GATE_FREEZE1208.json')
    # A checkpoint-only interruption can resume by replaying immutable seals.
    # This adapter never reruns, changes or grades an already sealed search.
    def resumed_wave(jobs,workers=2):
        old=[(R/f'SEAL_{tag}.json').exists()for spec,cap,tag in jobs]
        if not any(old):return run.wave(jobs,workers=workers)
        assert all(old),'Partially sealed wave requires explicit individual resume'
        oo=[]
        for spec,cap,tag in jobs:
            seal=read(R/f'SEAL_{tag}.json')
            for name in ('input','output','monitor'):
                if seal[name]:assert pin(ROOT/seal[name]['path'])==seal[name]
            assert read(ROOT/seal['input']['path'])==spec|dict(seconds=max(.01,cap-5))
            m=read(ROOT/seal['monitor']['path']);assert m['reaped'] and m['cap_seconds']==cap
            o=read(ROOT/seal['output']['path'])if seal['output']and m['reason']=='EXIT'else dict(status='CAPPED',external_reason=m['reason'])
            o.setdefault('seconds',m['seconds']);oo.append(o|dict(tag=tag,output=seal['output'],monitor=seal['monitor']))
        clock('resume_sealed_wave_no_launch_no_answers',tags=[j[2]for j in jobs]);return oo
    gate.wave=resumed_wave
    passed=gate.gate(f)
    result=read(R/'GATE1208.json')
    result.update(frozen_outputs=pin(R/'GATE_OUTPUT_SEAL1208.json'),owner_gate_credit=passed,Eye_bytes_read_or_hashed=False)
    write(R/'GATE1212.json',result)
    checkpoint('stage1 frozen owner gate '+result['status'])

def location(o):
    d=dict(status=o['status'],seconds=o.get('seconds'),deepest_prefix=o.get('max_depth'),global_settings=o.get('global_settings'),relaxation_survivors=o.get('relaxation_survivors'),branches=o.get('branches'),first_dead_cell=o.get('first_death_cell'))
    d['rejection_location']='ROOT_BEFORE_CHRONOLOGICAL_SEARCH' if o['status']=='UNSAT' and o.get('branches')==0 else 'ROOT_PROPAGATION' if o['status']=='UNSAT' and o.get('max_depth')==0 else 'NOT_EXPORTED_FROZEN_FD0' if o['status']=='UNSAT' else 'NONE' if o['status']=='SAT' else 'UNKNOWN_CAPPED'
    return d

def independent_replay(c,k,sigma,pt,ct):
    """Literal scalar rank/chart replay, importing no encoder or site helper."""
    import math
    assert sorted(sigma)==list(range(83))
    for name,menu in [('period','periods'),('rank','ranks'),('multiplier','multipliers'),('power','powers'),('shift','shifts')]:assert k[name] in c[menu]
    assert len(k['tau'])==c['alphabet'] and all(x in range(c['r'])for x in k['tau'])
    assert len(k['offsets'])==9 and all(x in c['body_offsets'][b]for b,x in enumerate(k['offsets']))
    assert list(map(len,pt))==run.L and list(map(len,ct))==run.L
    prev=None;count=0
    for b,row in enumerate(pt):
        if not c['carry']:prev=None
        for t,a in enumerate(row):
            assert type(a)is int and a in range(c['alphabet'])
            base=t if t<49 else t-run.ALIGN[b]+k['offsets'][b]
            j=(base+(0 if prev is None else k['tau'][prev]))%k['period'];h=j+k['period']*k['rank']
            z=(k['multiplier']*pow(a+1,k['power'],83)+k['shift']+7*h+5)%83
            order=sorted(range(83),key=lambda v:(sum((v>>i)&1 for i in range(7))%(1+h%6),v))
            v=order.index(z)
            if t>=49 and b:
                exponent=2*b+1
                while math.gcd(exponent,82)>1:exponent+=1
                value=1
                for _ in range(exponent):value=value*((v+3*b)%83)%83
                v=(value+b*b)%83
            assert sigma[v]==ct[b][t],(b,t)
            prev=a;count+=1
    return count

def replay_gate():
    clock('gate_independent_replay_before')
    assert read(R/'GATE_OUTPUT_SEAL1208.json')['all8_sealed_before_answers']
    f=frozen();c=f['model'];rows=[]
    for i,p in enumerate(read(R/'GATE_INPUT1208.json')['packets']):
        ct=read(ROOT/p['plant']['path'])['ct'];a=read(ROOT/p['answer']['path'])
        n=independent_replay(c,a['key'],a['sigma'],a['plaintext'],ct)
        g=read(R/'GATE1212.json')['grades'][i];row=dict(plant=i,planted_cells=n,status=g['status'])
        if g['status']=='SAT':
            q=read(ROOT/g['selected']['path']);kk=q['key']|dict(tau=q['tau'][:c['alphabet']])
            row['selected_cells']=independent_replay(c,kk,q['sigma'],q['plaintext'],ct)
            row['residuals']=[[b,t]for b,(x,y)in enumerate(zip(a['plaintext'],q['plaintext']))for t,(v,w)in enumerate(zip(x,y))if v!=w]
            assert 1027-len(row['residuals'])==g['correct']
            row['all_residuals_certified_by_two_complete_legal_keys']=True
        rows.append(row)
    write(R/'INDEPENDENT_GATE_REPLAY1212.json',dict(status='PASS',rows=rows,encoder_helpers_imported=False))

def immediate_eye_alert():
    """Can run as soon as the owned Eye seal appears, while its parent runs."""
    assert (R/'FREEZE1212.json').exists() and (R/'SEAL_Eye.json').exists()
    assert read(R/'GATE1212.json')['status']=='PASS'
    o=read(G/'outputs/Eye.json')
    if o['status']!='SAT':return
    c=frozen()['model'];ct=read(G/'inputs/Eye_packet.json')['ct']
    sk=read(OLD/'SKELETON1205.json')['levels']['S2']
    gate.load_selector();q,sel=gate.select(o,c,ct,sk)
    independent_replay(c,q['key']|dict(tau=q['tau'][:c['alphabet']]),q['sigma'],q['plaintext'],ct)
    ft=run.readability(q['plaintext'],c['alphabet']);text='\n'.join(''.join(run.ABC[a]for a in row)for row in q['plaintext'])
    write(R/'EYE_LEGAL1212.json',dict(status='LEGAL_EYE_KEY',Tier2_candidate=True,solution_claim=False,selected=q,exact_text=text,features=ft,selector=sel,all1027_reencrypted=True))
    write(R/'EYE1212.json',location(o)|dict(parents=[],readable=bool(ft['accepted_v3']),exact_text=text,summary='Immediate complete legal-key alert; paired parent may still run.'))
    checkpoint('ALERT immediate legal Eye key physically reencrypted')


def stage2():
    clock('stage2_before');f=frozen();assert read(R/'GATE1212.json')['status']=='PASS'
    if remaining()<3600+1200:
        write(R/'EYE1212.json',dict(status='NOT_RUN_TIME',parents=[],summary='Full 3600s Eye call plus closeout reserve does not fit; no Eye access.'))
        draft([dict(tag='Eye',cap=3600)]+[dict(tag=f'parent{i}',cap=3600)for i in range(4)])
        checkpoint('stage2 deferred before Eye access');return
    assert not (R/'EYE_ACCESS1212.json').exists()
    freeze=dict(name='FREEZE1212',utc=utc(),gate=pin(R/'GATE1212.json'),gate_outputs=pin(R/'GATE_OUTPUT_SEAL1208.json'),decoder=pin(FROZEN/'DECODER_FREEZE1208.json'),gate_freeze=pin(FROZEN/'GATE_FREEZE1208.json'),Eye=f['Eye'],level='S2',literal_cribs=[],one_frozen_R_call=True,prior_exposure='Already published all-nine openings/mask/isomorphs and S2 literal-copy hypotheses; earlier AF host/parents UNSAT. No independent or held-out Eye claim.',Eye_bytes_read=False)
    write(R/'FREEZE1212.json',freeze);checkpoint('PASS push FREEZE1212 before any Eye byte')
    assert subprocess.check_output(['git','show','origin/main:results/carrygate_1212_20261108/FREEZE1212.json'])==(R/'FREEZE1212.json').read_bytes()
    clock('stage2_Eye_access_after_pushed_freeze')
    raw=pathlib.Path(f['Eye']['packet_source']).read_bytes();assert hashlib.sha256(raw).hexdigest()==f['Eye']['expected_sha256'],'FROZEN_INPUT_CHANGED'
    x=json.loads(raw);ct=x.get('ct',x.get('ciphertext'));assert list(map(len,ct))==run.L
    write(G/'inputs/Eye_packet.json',dict(ct=ct))
    write(R/'EYE_ACCESS1212.json',dict(utc=utc(),freeze_pushed=True,packet=pin(G/'inputs/Eye_packet.json'),source_sha256=f['Eye']['expected_sha256'],one_call=True))
    sk=read(OLD/'SKELETON1205.json')['levels']['S2'];c=f['model'];parents=[];jobs=[]
    for i,seed in enumerate(f['Eye']['null_seeds']):
        nu,cert=structural_null(ct,seed);parents.append(nu)
        write(G/f'inputs/parent_packet_{i}.json',dict(ct=nu,certificate=cert))
        write(R/f'PARENT_CERT1212_{i}.json',dict(seed=seed,certificate=cert,packet=pin(G/f'inputs/parent_packet_{i}.json')))
        jobs.append((dict(config=c,ct=nu,ties=sk),3600,f'parent{i}'))
    oo=run.wave([(dict(config=c,ct=ct,ties=sk),3600,'Eye'),jobs[0]],workers=2)
    o=oo[0];check(o,c,ct,sk)
    eye=location(o)|dict(parents=[],readable=False,output=compact(o))
    if o['status']=='SAT':
        gate.load_selector();q,sel=gate.select(o,c,ct,sk);check(q,c,ct,sk)
        independent_replay(c,q['key']|dict(tau=q['tau'][:c['alphabet']]),q['sigma'],q['plaintext'],ct)
        ft=run.readability(q['plaintext'],c['alphabet']);text='\n'.join(''.join(run.ABC[a]for a in row)for row in q['plaintext'])
        legal=dict(status='LEGAL_EYE_KEY',Tier2_candidate=True,solution_claim=False,selected=q,exact_text=text,features=ft,selector=sel,all1027_reencrypted=True)
        write(R/'EYE_LEGAL1212.json',legal);eye.update(readable=bool(ft['accepted_v3']),exact_text=text)
        write(R/'EYE1212.json',eye);checkpoint('ALERT legal Eye puzzle key physically replayed')
    for pos in (1,3):
        if remaining()<3600+1200:break
        oo.extend(run.wave(jobs[pos:pos+2],workers=2))
    write(R/'EYE_OUTPUT_SEAL1212.json',dict(outputs=[compact(v)for v in oo],before_null_readability=True))
    gate.load_selector()
    for i in range(4):
        match=[v for v in oo if v['tag']==f'parent{i}']
        if match:
            p=match[0];check(p,c,parents[i],sk)
            eye['parents'].append(location(p)|dict(tag=f'parent{i}',null_grade=gate.null_grade(p,c,parents[i],sk)))
        else:eye['parents'].append(dict(tag=f'parent{i}',status='NOT_RUN_TIME',full_cap=3600))
    eye['summary']='Frozen full-packet call completed. Root/branch telemetry is compared with all parents; exact first-death cells were not requested by frozen fd=0.'
    write(R/'EYE1212.json',eye)
    missing=[dict(tag=p['tag'],cap=3600)for p in eye['parents']if p['status']=='NOT_RUN_TIME']
    if o['status']=='CAPPED':missing.insert(0,dict(tag='Eye_long_cap',cap=14400,diagnostic_continuation=True))
    if missing:draft(missing)
    checkpoint('stage2 Eye '+o['status']+' and parent comparisons')

def draft(calls):
    req=dict(name='REQUEST_DRAFT_1212',status='DRAFT_NOT_SUBMITTED',calls=calls,no_job_submitted=True,decoder=pin(FROZEN/'DECODER_FREEZE1208.json'),reason='Full frozen calls must fit with 1200s closeout reserve; capped calls remain UNKNOWN.',test=dict(status='PASS',all_caps_positive=all(p['cap']>0 for p in calls),decoder_pins_verified=True),command='No command submitted; resume under a new owner-directed task with existing seals preserved.')
    assert req['test']['all_caps_positive'];write(R/'REQUEST_DRAFT_1212.json',req)

if __name__=='__main__':
    {'stage0':stage0,'gate':stage1,'eye':stage2,'replay':replay_gate,'alert':immediate_eye_alert}[sys.argv[1]]()
