"""Resume the owner's frozen numeric-seed menu; never mutate historical receipts.

Stages: init, compile, preflight, calibrate, batch, collect, manifest.
All native processes inhibit idle sleep and enforce this run's absolute UTC end.
"""
from __future__ import annotations
import argparse, collections, ctypes, hashlib, importlib.util, json, os, random
import subprocess, sys, time, re
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT / 'results/rng_seeded_decks_20261024'
OG = OLD / 'generated'
OUT = ROOT / 'results/rng_seeded_decks_resume_20261025'
GEN = OUT / 'generated'
START = datetime(2026, 10, 24, 23, 58, 3, tzinfo=timezone.utc)
DEADLINE = START + timedelta(hours=4)
RESEARCH_END = DEADLINE - timedelta(minutes=30)
EXE = GEN / 'resume.exe'

def utc(): return datetime.now(timezone.utc)
def read(p): return json.loads(p.read_bytes())
def save(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('x', encoding='utf8', newline='\n') as f:
        json.dump(obj, f, ensure_ascii=True, indent=2); f.write('\n')
        f.flush(); os.fsync(f.fileno())
def pin(p):
    b = p.read_bytes()
    return dict(path=p.relative_to(ROOT).as_posix(), bytes=len(b), sha256=hashlib.sha256(b).hexdigest())
def guard():
    if utc() >= DEADLINE: raise TimeoutError('absolute UTC deadline; no restart')
def old_module():
    s = importlib.util.spec_from_file_location('frozen_rng_run', ROOT/'scripts/rng_seeded_decks_20261024.py')
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def clock_sample():
    unbiased = ctypes.c_ulonglong()
    if not ctypes.windll.kernel32.QueryUnbiasedInterruptTime(ctypes.byref(unbiased)):
        raise OSError('QueryUnbiasedInterruptTime failed')
    return dict(utc=utc().isoformat(), perf=time.perf_counter(), awake=unbiased.value/1e7)
def clock_delta(a, b):
    wall = (datetime.fromisoformat(b['utc'])-datetime.fromisoformat(a['utc'])).total_seconds()
    perf = b['perf']-a['perf']; awake = b['awake']-a['awake']
    return dict(wall_seconds=wall, perf_seconds=perf, awake_seconds=awake,
                clock_jump_seconds=wall-perf, suspend_gap_seconds=perf-awake,
                unexpected=abs(wall-perf)>5 or perf-awake>5)
def event(obj):
    with (GEN/'events.jsonl').open('a', encoding='utf8') as f:
        f.write(json.dumps(dict(utc=utc().isoformat(), **obj))+'\n'); f.flush(); os.fsync(f.fileno())
def checkpoint(obj):
    p=GEN/'checkpoint.tmp'; p.write_text(json.dumps(obj, indent=2)+'\n', encoding='utf8')
    os.replace(p, GEN/'checkpoint.json')
def native(cmd, tag, timeout=690, env=None):
    guard(); before=clock_sample()
    previous=None
    if (GEN/'events.jsonl').exists():
        for line in (GEN/'events.jsonl').read_text(encoding='utf8').splitlines():
            e=json.loads(line)
            if e.get('type')=='packet_clock':previous=e['after']
    if previous:
        gap=clock_delta(previous,before)
        event(dict(type='between_packet_clock',tag=tag,before=previous,after=before,**gap))
        if gap['unexpected']:raise RuntimeError(f'unexpected clock/suspend gap between packets: {gap}')
    env=dict(os.environ, RNG_RESUME_DEADLINE_EPOCH_MS=str(int(DEADLINE.timestamp()*1000)), **(env or {}))
    result=subprocess.run(cmd,cwd=ROOT,env=env,capture_output=True,text=True,
                          timeout=min(timeout,max(.1,(DEADLINE-utc()).total_seconds())))
    after=clock_sample(); delta=clock_delta(before,after)
    event(dict(type='packet_clock',tag=tag,before=before,after=after,**delta,returncode=result.returncode))
    if result.returncode: raise RuntimeError(f'{tag}: {result.returncode}: {result.stdout} {result.stderr}')
    if after['utc'] >= DEADLINE.isoformat(): raise TimeoutError('packet returned after absolute deadline; no coverage credit')
    if delta['unexpected']: raise RuntimeError(f'unexpected UTC/suspend gap: {delta}')
    return result,dict(start=before['utc'],finish=after['utc'],clock=delta,command=cmd)

def job_key(j):
    return tuple(j.get(k,0) for k in ('k','v','fam','A','timing','partition','frame','x','y')) + (bool(j.get('extra')), j['lo'],j['hi'],j.get('seedset','common'))
def receipt_key(r):
    return tuple(r[k] for k in ('kind','variant','family','alphabet','timing','partition','frame','x','y')) + (bool(r['extra']),r['lo'],r['hi'],r.get('seedset','common'))
def args_from_receipt(r):
    return dict(k=r['kind'],v=r['variant'],fam=r['family'],A=r['alphabet'],timing=r['timing'],partition=r['partition'],frame=r['frame'],x=r['x'],y=r['y'],lo=r['lo'],hi=r['hi'],extra=r['extra'],seedset=r.get('seedset','common'),seconds=600)

def asset_check():
    rows=read(OLD/'INPUT.json')['packets'][:]
    for name,key in [('BANKS.json','binary'),('INDEX.json','file'),('LANGUAGE_MODELS.json','model')]:rows.append(read(OLD/name)[key])
    rows += [r for r in read(OLD/'SCOPE.json')['baseline'] if r['path'] not in ['AGENTS.md','notes/IDEAS.md','data/research-map.json']]
    for row in rows:assert pin(ROOT/row['path'])==row,row['path']
    result=dict(frozen_assets_and_source_dependencies_match_original_receipts=rows,private_inputs_read=False)
    if (OUT/'ASSET_CHECK.json').exists():assert read(OUT/'ASSET_CHECK.json')==result
    else:save(OUT/'ASSET_CHECK.json',result)
    print('Frozen assets/dependencies PASS',len(rows),flush=True)

def init():
    guard(); GEN.mkdir(parents=True,exist_ok=True)
    m=old_module(); rows,reviews=m.target_receipts(); reviewed={receipt_key(r):r for r in reviews}
    done={receipt_key(r) for r in rows if r['contiguous_coverage'] and not r['expired']}
    plan=read(OG/'FINAL_PLAN.json')['jobs']; missing=[j for j in plan if job_key(j) not in done]
    pending=[reviewed.get(receipt_key(r),r) for r in rows if reviewed.get(receipt_key(r),r)['opening_caps']]
    assert len(missing)==753 and len({job_key(j)[:9] for j in missing})==377
    assert sum(r['opening_caps'] for r in pending)==113
    assert sum(r['completed_seeds'] for r in rows)==21338163324
    oldfiles=[p for p in OLD.iterdir() if p.is_file()]+[ROOT/'scripts/rng_seeded_decks_20261024.py',ROOT/'scripts/rng_seeded_decks_20261024.cpp']
    assets=[OG/name for name in ['FINAL_PLAN.json','banks.bin','bank_arrays.json','triple_index.bin','packet_body16.txt','packet_carry1.txt','extra_1048576.txt','extra_16777216.txt','source_world_seed.txt','language_models.json']]
    save(OUT/'SCOPE.json',dict(start_utc=START.isoformat(),hard_deadline_utc=DEADLINE.isoformat(),research_stop_utc=RESEARCH_END.isoformat(),recorded_utc=utc().isoformat(),tier=1,base=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),owned=['scripts/rng_seeded_decks_resume_20261025.py','results/rng_seeded_decks_resume_20261025/**'],shared_edits=['notes/RNG_SEEDED_DECKS_20261024.md','notes/IDEAS.md','AGENTS.md','README.md','data/research-map.json','notes/RESEARCH_MAP.md'],read_allowlist=[p.relative_to(ROOT).as_posix() for p in oldfiles+assets]+['scripts/noita_native_rng.py','scripts/magician_procedures_20261024.py','scripts/tier1_game_autokey_language_inspection.py','scripts/check_artifact_budget.py','scripts/build_research_map.py','tests/test_research_map.cjs'],historical_baseline=[pin(p) for p in oldfiles+assets],workers='One worker; native threads only; no concurrent implementation or subagents.',privacy='No private fixture, historical answer, game process, Steam login, downloads, contact or external post.',authorization='Owner/orchestrator continuation prompt. Frozen definitions, ranges, filters and scorer; re-execute formerly excluded packet once; resolve five old capped packets without new coverage credit.',clock_setup='Normal shell setup failed repeatedly; read-only escalated execution restored access; start/deadline unchanged.'))
    save(OUT/'PLAN.json',dict(utc=utc().isoformat(),missing_cells=377,missing_packets=753,missing_seed_settings=sum((len((OG/f"extra_{j['hi']}.txt").read_text().split()) if j.get('extra') else j['hi']-j['lo']) for j in missing),jobs=missing,old_unresolved_cases=113,old_cap_jobs=[dict(original=r['tag'],caps=r['opening_caps'],job=args_from_receipt(r)) for r in pending],excluded_late_packet=read(OLD/'LATE_PACKETS.json'),protocol='Original 50-stream/2268-cell menu only; current frozen source includes partition4. Old 6056 primary receipts/46 cap replays preserved. The 753 packets include the late5104 seeds, re-executed under the new guard. Each receipt is fsynced immediately, then atomic checkpoint.'))
    event(dict(type='start',start=START.isoformat(),deadline=DEADLINE.isoformat()))
    print('INIT 753 missing packets /377 cells; 113 cases in5 cap packets',flush=True)

NATIVE_GUARD = r'''
// Resume-only process guard. No RNG, key, frame, filter or scorer changes.
#include <windows.h>
bool resume_utc_ok() {
 const char* value=std::getenv("RNG_RESUME_DEADLINE_EPOCH_MS");
 if(!value)throw std::runtime_error("missing absolute UTC deadline");
 const auto now=std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::system_clock::now().time_since_epoch()).count();
 return now<std::stoll(value);
}
struct ResumeExecution {
 ResumeExecution(){if(!SetThreadExecutionState(ES_CONTINUOUS|ES_SYSTEM_REQUIRED))throw std::runtime_error("sleep inhibition failed");}
 ~ResumeExecution(){SetThreadExecutionState(ES_CONTINUOUS);}
};
'''
def patched_source():
    s=(ROOT/'scripts/rng_seeded_decks_20261024.cpp').read_text(encoding='utf8')
    s=s.replace('#include <vector>','#include <vector>\n'+NATIVE_GUARD)
    s=s.replace('int main(int argc,char**argv){try{','int main(int argc,char**argv){try{\n ResumeExecution execution; if(!resume_utc_ok())throw std::runtime_error("absolute UTC deadline");')
    s=s.replace('if(argc<2)return 2;std::string mode=argv[1];','if(argc<2)return 2;std::string mode=argv[1];if(mode=="guardcheck"){std::cout<<"UTC/sleep guard active\\n";return 0;}')
    s=s.replace('if(std::chrono::steady_clock::now()>=end){expired=true;break;}','if(!resume_utc_ok()||std::chrono::steady_clock::now()>=end){expired=true;break;}')
    return s
def compile_native():
    guard(); source=GEN/'resume.cpp'
    if source.exists():
        for p in [source,GEN/'compile.log']:
            if p.exists():
                version=GEN/(p.stem+'_'+pin(p)['sha256'][:12]+p.suffix)
                if not version.exists():version.write_bytes(p.read_bytes())
    source.write_text(patched_source(),encoding='utf8',newline='\n')
    vs=Path('C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/VC/Auxiliary/Build/vcvars64.bat')
    envtext=subprocess.check_output(f'cmd /d /s /c ""{vs}" >nul && set"',text=True,timeout=60)
    env=os.environ.copy()
    for line in envtext.splitlines():
        if '=' in line:
            k,v=line.split('=',1);env[k]=v
    cmd=['C:/Program Files/LLVM/bin/clang++.exe','-std=c++20','-O3','-march=native','-ffp-contract=off','-DNOMINMAX','-DRESOLVE_AMBIGUITY',str(source),'-o',str(EXE)]
    r=subprocess.run(cmd,env=env,capture_output=True,text=True,timeout=180)
    (GEN/'compile.log').write_text(r.stdout+r.stderr,encoding='utf8')
    r.check_returncode()
    r,meta=native([str(EXE),'selftest'],'selftest',60)
    save(OUT/'COMPILE.json',dict(utc=utc().isoformat(),compile_command=cmd,source=pin(source),executable=pin(EXE),frozen_source=pin(ROOT/'scripts/rng_seeded_decks_20261024.cpp'),guard_patch=NATIVE_GUARD,selftest=r.stdout,**meta))
    print('COMPILE /published-vector selftest PASS',flush=True)

def preflight():
    good,meta=native([str(EXE),'guardcheck'],'preflight_valid',10)
    env=dict(os.environ,RNG_RESUME_DEADLINE_EPOCH_MS=str(int((START-timedelta(seconds=1)).timestamp()*1000)))
    expired=subprocess.run([str(EXE),'guardcheck'],env=env,capture_output=True,text=True,timeout=10)
    assert expired.returncode==3 and 'absolute UTC deadline' in expired.stderr
    # Verify that only the documented process guard differs from the frozen C++.
    assert (GEN/'resume.cpp').read_text(encoding='utf8')==patched_source()
    save(OUT/'PREFLIGHT.json',dict(utc=utc().isoformat(),valid_stdout=good.stdout,expired_returncode=expired.returncode,expired_stderr=expired.stderr,absolute_utc_checked_at_native_start_and_each_128_seed_chunk=True,per_native_process_sleep_request='SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED), reset by RAII at exit; no power settings',per_packet_clock='UTC, performance counter and Windows sleep-excluding QueryUnbiasedInterruptTime before/after; stop on >5s jump/suspend difference',checkpoint='fsynced immutable packet receipt then atomic checkpoint',source_patch_exact=True,**meta))
    print('PREFLIGHT valid/expired absolute UTC guards PASS',flush=True)

def deadline_probe():
    guard()
    if (OUT/'DEADLINE_PROBE.json').exists():return
    # An independent public calibration packet, never target ciphertext.
    cmd=read(GEN/'cal_k0_r0_f0.receipt.json')['command'][:]
    cmd[cmd.index('--out')+1]=str(GEN/'deadline_probe')
    expires=utc()+timedelta(seconds=.25)
    env=dict(os.environ,RNG_RESUME_DEADLINE_EPOCH_MS=str(int(expires.timestamp()*1000)))
    before=clock_sample();r=subprocess.run(cmd,env=env,cwd=ROOT,capture_output=True,text=True,timeout=10);after=clock_sample()
    d=read(GEN/'deadline_probe.json')
    assert r.returncode==0 and d['expired'] and not d['contiguous_coverage'] and 0<d['completed_seeds']<d['requested_seeds']
    assert utc()<expires+timedelta(seconds=2)
    save(OUT/'DEADLINE_PROBE.json',dict(utc=utc().isoformat(),probe_deadline=expires.isoformat(),command=cmd,stdout=r.stdout,result=d,clock=clock_delta(before,after),verdict='PASS: an already-running native loop stopped at its absolute UTC expiry; interrupted calibration replay has zero Eye/control coverage credit.'))
    print('DEADLINE running-loop expiration PASS',flush=True)

def run_job(j,tag,packet=None,seeds=None,threads=16):
    rp=GEN/(tag+'.receipt.json')
    if rp.exists(): return read(rp)
    guard(); path=GEN/tag
    cmd=[str(EXE),'sweep']
    vals={'kind':j['k'],'variant':j['v'],'family':j['fam'],'alphabet':j['A'],'timing':j['timing'],'partition':j['partition'],'threads':threads,'lo':j['lo'],'hi':j['hi'],'seconds':600,'packet':packet or OG/f"packet_{j['frame']}.txt",'out':path,'x':j.get('x',0),'y':j.get('y',0)}
    for k,v in vals.items():cmd+=['--'+k,str(v)]
    if j['fam']==3:cmd+=['--banks',str(OG/'banks.bin'),'--index',str(OG/'triple_index.bin')]
    if seeds is not None:cmd+=['--seeds',str(seeds)]
    elif j.get('extra'):cmd+=['--seeds',str(OG/(f"extra_{j['hi']}.txt" if j.get('seedset','common')=='common' else 'source_world_seed.txt'))]
    result,meta=native(cmd,tag)
    r=read(path.with_suffix('.json'));r.update(meta,tag=tag,frame=j['frame'],extra=bool(j.get('extra')),seedset=j.get('seedset','common'),executable_sha256=pin(EXE)['sha256'])
    save(rp,r);checkpoint(dict(last_completed=tag,utc=utc().isoformat()))
    print(f"{tag}: {r['completed_seeds']} seeds; {r['opening_survivors']} hits; {r['opening_caps']} caps; {r['seconds']:.2f}s",flush=True)
    if not r['contiguous_coverage'] or r['expired'] or r['completed_seeds']!=r['requested_seeds']:raise TimeoutError('incomplete packet; preserve receipt, stop')
    return r

def calibrate():
    assert (OUT/'PREFLIGHT.json').exists()
    m=old_module();rng=random.Random(202610250003);bank=read(OG/'bank_arrays.json')[0];rows=[]
    for k in range(7):
        for rep in range(2):
            for fam in [0,1,2,3,4]:
                guard();hi=2**20 if fam in (0,4) else 2**24;plant=rng.randrange(hi)
                A=len(bank['chars']) if fam==3 else 30
                v=0 if rep==0 else 5
                x,y=(53296,16960) if k==5 and rep else (0,0)
                key=m.oracle_key(k,plant,v,fam,A,x,y,bank)
                pts=[[rng.randrange(A) for _ in range(n)] for n in [83,87,102,86,121,108,103,104,98]]
                for q in (1,2):pts[q][:9]=pts[0][:9]
                for q in (7,8):pts[q][:5]=pts[6][:5]
                wire=[m.oracle_encode(key,pt) for pt in pts];tag=f'cal_k{k}_r{rep}_f{fam}'
                packet=GEN/(tag+'.txt');packet.write_text('9\n'+'\n'.join(f"{len(w)} {24 if n in (0,1,2) else 20 if n in (6,7,8) else 0} "+' '.join(map(str,w)) for n,w in enumerate(wire))+'\n',encoding='ascii')
                j=dict(k=k,v=v,fam=fam,A=A,timing=0,partition=0,frame='control',x=x,y=y,lo=0,hi=hi)
                r=run_job(j,tag,packet=packet)
                hits=[json.loads(s) for s in (GEN/(tag+'.hits.jsonl')).read_text().splitlines()]
                true=[h for h in hits if h['seed']==plant and (fam!=3 or h['bank']==bank['id'])]
                assert len(true)==1,(tag,plant,len(true))
                exact=0
                for w,pt,d in zip(wire,pts,true[0]['outputs']):
                    assert not d['cap'] and d['matched']==len(w)
                    assert m.oracle_encode(key,d['text'])==w
                    exact+=d['text']==pt
                    if fam in (0,1):assert d['text']==pt
                rows.append(dict(kind=k,replicate=rep,family=fam,variant=v,x=x,y=y,seed=plant,range_hi=hi,seed_retained=True,full_physical_reencryptions=9,exact_plaintexts=exact,receipt=pin(GEN/(tag+'.receipt.json'))))
    save(OUT/'CALIBRATION.json',dict(utc=utc().isoformat(),rows=rows,plants=len(rows),full_physical_reencryptions=9*len(rows),standard='Two independent Python physical-deck planted seeds per RNG per recipe family; each scans its full frozen range; standard/removal shuffles, corrected83..121 body lengths and9/5 shared-prefix geometry. All-bank and carried/before-top controls remain preserved from the prior run. Retention and exact re-encryption, not uniqueness or unknown-key gate credit.'))
    print('CALIBRATION PASS70/70 plants;630 physical re-encryptions',flush=True)

def batch():
    guard();asset_check();deadline_probe();assert read(OUT/'CALIBRATION.json')['plants']==70
    p=read(OUT/'PLAN.json')
    for i,c in enumerate(p['old_cap_jobs']):
        if utc()>=RESEARCH_END:break
        r=run_job(c['job'],f'resolve_old_{i:03}')
        event(dict(type='old_cap_resolution',original=c['original'],old_caps=c['caps'],remaining_caps=r['opening_caps'],survivors=r['opening_survivors']))
    for i,j in enumerate(p['jobs']):
        guard()
        if utc()>=RESEARCH_END:break
        run_job(j,f'resume_{i:04}')
    print('BATCH stopped',utc().isoformat(),flush=True)

def collect():
    p=read(OUT/'PLAN.json');rows=[read(GEN/f'resume_{i:04}.receipt.json') for i in range(len(p['jobs'])) if (GEN/f'resume_{i:04}.receipt.json').exists()]
    reviews=[read(GEN/f'resolve_old_{i:03}.receipt.json') for i in range(len(p['old_cap_jobs'])) if (GEN/f'resolve_old_{i:03}.receipt.json').exists()]
    old=read(OLD/'SUMMARY.json');m=old_module();families={}
    for r in rows:
        i=int(r['tag'].split('_')[1]);assert receipt_key(r)==job_key(p['jobs'][i])
        assert r['contiguous_coverage'] and not r['expired'] and r['completed_seeds']==r['requested_seeds']
    for r in rows:
        f=families.setdefault(r['family'],dict(seeds=0,seed_bank_settings=0,packets=0,opening_survivors=0,caps=0))
        for k,v in [('seeds','completed_seeds'),('seed_bank_settings','seed_bank_trials'),('opening_survivors','opening_survivors'),('caps','opening_caps')]:f[k]+=r[v]
        f['packets']+=1
    completed={receipt_key(r) for r in rows if r['contiguous_coverage'] and not r['expired']}
    assert len(completed)==len(rows)
    missing=[j for j in p['jobs'] if job_key(j) not in completed]
    unresolved=sum(c['caps'] for i,c in enumerate(p['old_cap_jobs']) if i>=len(reviews))+sum(r['opening_caps'] for r in reviews)+sum(r['opening_caps'] for r in rows)
    summary=dict(utc=utc().isoformat(),start_utc=START.isoformat(),hard_deadline_utc=DEADLINE.isoformat(),completed_packets=len(rows),planned_packets=len(p['jobs']),completed_new_cells=377-len({job_key(j)[:9] for j in missing}),remaining_incomplete_cells=len({job_key(j)[:9] for j in missing}),remaining_packets=len(missing),new_seed_settings=sum(r['completed_seeds'] for r in rows),new_seed_bank_settings=sum(r['seed_bank_trials'] for r in rows),combined_seed_settings=old['seed_setting_executions']+sum(r['completed_seeds'] for r in rows),combined_seed_bank_settings=old['seed_bank_settings']+sum(r['seed_bank_trials'] for r in rows),combined_complete_cells=2268-len({job_key(j)[:9] for j in missing}),old_cap_packets_resolved=len(reviews),old_cap_reexecuted_seeds=sum(r['completed_seeds'] for r in reviews),remaining_unknown_cases=unresolved,opening_survivors=sum(r['opening_survivors'] for r in rows+reviews),all_nine_numeric_decoders=sum(r['all_message_decoders'] for r in rows+reviews),families=families,coverage_credit_for_cap_replays=0,late5104_packet_included=any(j.get('extra') and j['k']==4 and j['v']==5 and j['fam']==4 and j['A']==27 and j['timing']==1 and j['frame']=='body16' for j in p['jobs'][:len(rows)]))
    events=[json.loads(s) for s in (GEN/'events.jsonl').read_text().splitlines()]
    clocks=[e for e in events if e['type'] in ('packet_clock','between_packet_clock','interruption_clock')];summary['clock_gaps']=[e for e in clocks if e['unexpected']]
    summary['max_abs_clock_jump_seconds']=max(abs(e['clock_jump_seconds']) for e in clocks)
    summary['max_suspend_gap_seconds']=max(e['suspend_gap_seconds'] for e in clocks)
    summary['combined_families']={str(f):dict(seed_settings=old['families'][str(f)]['seed_setting_executions']+families.get(f,{}).get('seeds',0),seed_bank_settings=old['families'][str(f)]['seed_bank_settings']+families.get(f,{}).get('seed_bank_settings',0)) for f in range(5)}
    save(OUT/'SUMMARY.json',summary)
    save(OUT/'TIMING.json',dict(start_utc=START.isoformat(),deadline_utc=DEADLINE.isoformat(),research_release_cutoff=RESEARCH_END.isoformat(),last_research_finish=max(r['finish'] for r in rows+reviews),collection_utc=utc().isoformat(),within_four_hour_window=utc()<DEADLINE,native_packet_clock_records=sum(e['type']=='packet_clock' for e in clocks),between_packet_clock_records=sum(e['type']=='between_packet_clock' for e in clocks),unexpected_gaps=summary['clock_gaps'],max_abs_clock_jump_seconds=summary['max_abs_clock_jump_seconds'],max_suspend_gap_seconds=summary['max_suspend_gap_seconds'],detection_threshold_seconds=5,clock_log=pin(GEN/'events.jsonl'),deadline_probe=read(OUT/'DEADLINE_PROBE.json'),idle_sleep='Per-process requests in every controller and native solver; no persistent power setting changes.'))
    save(OUT/'ATTEMPTS.json',dict(pre_target=[dict(issue='Initial shell execution succeeded, followed by intermittent sandbox setup-refresh process creation failures.',resolution='Read-only require_escalated execution succeeded; normal execution later intermittently recovered. Fixed UTC start/deadline unchanged.'),dict(issue='First guard build declared resume_utc_ok after the templated sweep call site; compiler rejected it.',resolution='Move only guard declarations before templates; original source remains unchanged. Corrected binary passes original vector selftest before calibration.',preserved=[pin(q) for q in sorted(GEN.glob('resume_*.cpp'))]+[pin(q) for q in sorted(GEN.glob('compile_*.log'))]),dict(issue='vcvars64 printed a vswhere.exe-not-recognized diagnostic.',resolution='Compiler/header/library paths were available; the final build and original runtime vector selftest passed. No installation or download.')],cipher_definitions_changed=False,target_resumption_after_all70_plants=True))
    # Compact primary and cap receipts retain exact argv/ranges and hashes in generated/.
    import csv
    fields=['tag','kind','variant','family','alphabet','timing','partition','frame','x','y','extra','seedset','lo','hi','completed_seeds','seed_bank_trials','opening_survivors','opening_caps','seconds','start','finish']
    with (OUT/'TRIALS.csv').open('x',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows+reviews)
    oldrows,_=m.target_receipts();bycell=collections.defaultdict(list)
    for r in oldrows+rows:bycell[receipt_key(r)[:9]].append(r)
    cells=[]
    for key,rr in sorted(bycell.items()):
        hi=2**20 if key[2] in (0,4) else 2**24;pos=0;gap=False
        for r in sorted((r for r in rr if not r['extra']),key=lambda r:r['lo']):
            if r['lo']!=pos or r['completed_seeds']!=r['hi']-r['lo']:gap=True
            pos=r['hi']
        extras=[r for r in rr if r['extra']];extra=sum(r['completed_seeds'] for r in extras)
        expected_extra=len((OG/f'extra_{hi}.txt').read_text().split())+1
        full=not gap and pos==hi and extra==expected_extra and len(extras)==2
        cells.append(dict(zip(['kind','variant','family','alphabet','timing','partition','frame','x','y'],key))|dict(range_hi=hi,completed_hi=pos,extra_seeds=extra,complete=full,overlap_or_gap=gap))
    with (OUT/'CELLS.csv').open('x',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(cells[0]));w.writeheader();w.writerows(cells)
    assert len(cells)==2268 and sum(c['complete'] for c in cells)==summary['combined_complete_cells']
    preserved=[]
    for b in read(OUT/'SCOPE.json')['historical_baseline']:
        now=pin(ROOT/b['path']);assert now==b,b['path'];preserved.append(now)
    original_manifest=read(OLD/'MANIFEST.json');listing=original_manifest['listing']
    assert pin(ROOT/listing['path'])==listing
    oldhashes={r['path']:r for r in read(ROOT/listing['path'])}
    receipt_inputs=[pin(q) for q in sorted(OG.glob('*.receipt.json'))]
    for row in receipt_inputs:assert row==oldhashes[row['path']],row['path']
    for row in original_manifest['source_files']:assert pin(ROOT/row['path'])==row
    save(GEN/'HISTORICAL_RECEIPT_INPUTS.json',receipt_inputs)
    save(OUT/'SCOPE_ADDENDUM.json',dict(utc=utc().isoformat(),bounded_inherited_selector='results/rng_seeded_decks_20261024/generated/*.receipt.json (direct children only), used by the frozen target_receipts helper since initialization; this enumerates the exact read-only paths after the target batch, not a prospective amendment.',exact_paths_and_hashes=pin(GEN/'HISTORICAL_RECEIPT_INPUTS.json'),receipt_files=len(receipt_inputs),all_match_original_generated_manifest=True,original_manifest_listing=listing,inherited_original_read_allowlist=read(OLD/'SCOPE.json')['read_allowlist'],raw_messages_source_reopened=False,private_fixture_or_historical_answer_access=False))
    assert (GEN/'resume.cpp').read_text(encoding='utf8')==patched_source()
    expected=read(OLD/'VERIFICATION.json')
    if not missing:
        assert summary['combined_seed_settings']==expected['expected_seed_setting_executions']
        assert summary['combined_seed_bank_settings']==expected['expected_seed_bank_settings']
    save(OUT/'VERIFICATION.json',dict(utc=utc().isoformat(),historical_files_and_assets_preserved=preserved,historical_generated_receipts_verified_against_original_manifest=len(receipt_inputs),historical_manifest_sources_verified=True,source_guard_patch_exact=True,expected_seed_settings=expected['expected_seed_setting_executions'],expected_seed_bank_settings=expected['expected_seed_bank_settings'],full_plan_coverage=not missing,all_cells_rebuilt_from_exact_intervals=True,cell_count=len(cells),all_caps_resolved=unresolved==0,clock_records_checked=len(clocks),cap_resolutions=[dict(original=c['original'],old_caps=c['caps'],remaining_caps=r['opening_caps'],survivors=r['opening_survivors'],receipt=pin(GEN/(r['tag']+'.receipt.json'))) for c,r in zip(p['old_cap_jobs'],reviews)],original_key_gate_credit=0))
    # Rank and expose every opening survivor under the unchanged historical scorer.
    scorer=m.load_project('tier1_game_autokey_language_inspection');models=read(OG/'language_models.json');outputs=[]
    for r in rows+reviews:
        for s in (GEN/(r['tag']+'.hits.jsonl')).read_text().splitlines():
            h=json.loads(s);alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ ' if h['alphabet']==27 else 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 '
            texts=[''.join(alphabet[a] for a in d['text']) for d in h['outputs']]
            scores=[scorer.score_codes(scorer.codes_from_text(t),[models['FI'],models['EN']])[0] for t in texts]
            outputs.append(dict(case=r['tag'],seed=h['seed'],bank=h['bank'],texts=texts,scores=[sum(s[j] for s in scores)/9 for j in range(2)],outputs=h['outputs']))
    save(GEN/'SCORED_SURVIVORS.json',outputs)
    save(OUT/'SURVIVORS.json',dict(utc=utc().isoformat(),opening_survivors=len(outputs),full_decoder_invocations=9*len(outputs),manual_reading_items=0 if not outputs else 'PENDING',score_output=pin(GEN/'SCORED_SURVIVORS.json'),scorer='Unchanged frozen equal-message-mean FI/EN add-one bigram/trigram ranking. No target-fitted threshold.',assessment='No opening survivors; zero target full outputs or manual reading items.' if not outputs else 'REQUIRES MANUAL READING AND INDEPENDENT REENCRYPTION'))
    print(json.dumps(summary,indent=2),flush=True)
    if outputs:print(json.dumps(outputs,ensure_ascii=False),flush=True)

def checks():
    rows=[]
    suffix='_formatted' if (OUT/'CHECKS.json').exists() else ''
    commands=[[sys.executable,'-X','utf8','scripts/build_research_map.py'],['node','tests/test_research_map.cjs'],[sys.executable,'-m','py_compile','scripts/rng_seeded_decks_resume_20261025.py'],['git','diff','--check']]
    for i,cmd in enumerate(commands):
        begin=utc().isoformat();r=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True,timeout=60)
        p=GEN/f'check{suffix}_{i}.log';p.write_text(r.stdout+r.stderr,encoding='utf8')
        rows.append(dict(command=cmd,start=begin,finish=utc().isoformat(),exit_code=r.returncode,log=pin(p)))
        print('CHECK',cmd,r.returncode,flush=True)
        if r.returncode:raise RuntimeError(r.stdout+r.stderr)
    save(OUT/f'CHECKS{suffix}.json',dict(utc=utc().isoformat(),rows=rows,artifact_budget='Run against the final staged set before commit; result retained in the task tool transcript.',scope='Metadata/documentation/source-syntax checks only; no cipher search restart.'))

def format_docs():
    def prose(text):
        chunks=re.split(r'(`[^`]*`|\]\([^)]*\))',text)
        for i in range(0,len(chunks),2):
            chunks[i]=re.sub(r'(?<=[A-Za-z])(?=\d)|(?<=\d)(?=[A-Za-z])',' ',chunks[i])
            chunks[i]=chunks[i].replace('7 h 12 m 52.100 s','7 hours 12 minutes 52.100 seconds').replace('7 h 12 m 52 s','7 hours 12 minutes 52 seconds')
        return ''.join(chunks)
    note=ROOT/'notes/RNG_SEEDED_DECKS_20261024.md';b=note.read_bytes();n=read(OUT/'DOCUMENTATION.json')['original_report_bytes']
    note.write_bytes(b[:n]+prose(b[n:].decode('utf8')).encode('utf8'))
    for name,marker in [('AGENTS.md','\n# Closed partial: RNG-seeded decks, October 24, 2026.'),('notes/IDEAS.md','\nOn October 24, 2026, we searched small numeric seeds'),('README.md','\n## Earlier October24 developer save passphrases')]:
        p=ROOT/name;t=p.read_text(encoding='utf8');i=t.index(marker);p.write_text(prose(t[:i])+t[i:],encoding='utf8',newline='\n')
    save(OUT/'DOCUMENTATION_FORMATTING.json',dict(utc=utc().isoformat(),change='Add normal spaces around dates/counts in only the new prose; preserve code/link targets and historical report prefix.',original_report_prefix_unchanged=hashlib.sha256(note.read_bytes()[:n]).hexdigest()==read(OUT/'DOCUMENTATION.json')['original_report_sha256'],final_files=[pin(ROOT/p) for p in ['AGENTS.md','README.md','notes/IDEAS.md','notes/RNG_SEEDED_DECKS_20261024.md']]))

def manifest():
    rows=[pin(p) for p in sorted(GEN.iterdir()) if p.is_file() and p.name!='MANIFEST.json']
    save(GEN/'MANIFEST.json',dict(files=rows))
    save(OUT/'MANIFEST.json',dict(utc=utc().isoformat(),files=len(rows),bytes=sum(r['bytes'] for r in rows),listing=pin(GEN/'MANIFEST.json'),controller=pin(Path(__file__).resolve()),regenerate='python -X utf8 scripts/rng_seeded_decks_resume_20261025.py STAGE. Research stages init,compile,preflight,calibrate,batch require new owner direction and fresh output/start/deadline constants; this expired run cannot release them. Completed expired-window metadata stages: collect,partial_docs,format_docs,checks,manifest. Interruption/OS receipts are contemporaneous bounded local clock/log observations, not reproducible by a future cipher replay. Never overwrite these receipts.',dependencies='Same retained Python3.12/Clang21/MSVC/Windows/local frozen assets as the original run; no installs/downloads. Native generated source is original C++ plus documented UTC/sleep guards, compiled with original flags and RESOLVE_AMBIGUITY.'))

NEXT='Compare the save passphrases and their call sites in the already-local October 2020 executables to establish pre-puzzle provenance.'
PARTIAL_NEXT='Audit the recurring Windows suspend trigger using bounded local power/event logs before another timed RNG run.'
def partial_docs():
    # Metadata-only expired-window closeout. This stage cannot call native().
    s=read(OUT/'SUMMARY.json');interruption=read(OUT/'INTERRUPTION.json');fmt=lambda n:f'{n:,}'
    assert utc()>DEADLINE and s['completed_packets']==267 and s['remaining_packets']==486
    assert s['remaining_unknown_cases']==s['opening_survivors']==0
    link='../results/rng_seeded_decks_resume_20261025/'
    osrows=read(GEN/'OS_GAP_EVENTS.json')
    save(OUT/'TIMING_OS_EVENTS.json',dict(observed_utc=utc().isoformat(),events=osrows,sleep_start_utc='2026-10-25T00:27:10.0158052Z',wake_utc='2026-10-25T07:40:02.1158224Z',sleep_seconds=25972.1000172,sleep_reason='Not established: bounded Kernel-Power42/107 queries returned no matching event.',requesting_process='UNKNOWN',wake_source='Device - AMD USB3.10 eXtensible Host Controller',persistent_power_settings_changed=False,scope='Bounded System-log power/troubleshooter queries only. The ApplicationAPI reason from the previous run is not asserted for this interruption.'))
    save(OUT/'LATE_PACKETS.json',dict(credit_rule='No packet lacking an in-window immutable finish receipt receives credit.',excluded=[dict(tag='resume_0267',requested_seeds=1048576,raw_result=pin(GEN/'resume_0267.json'),result=interruption['unreceipted_result'],reason='Parent waiting call resumed after the deadline and raised TimeoutExpired. Native JSON reports1.44011 computation seconds and a full range, but no in-window finish receipt exists; exact completion timing is not authenticated.')],original5104_seed_packet='Re-executed as resume_0000 under the new window and credited once. Original late receipt stays excluded from the old window.'))
    names={0:'Distinct-site XGAK',4:'Independent-permutation XGAK',1:'Shared-class, fixed/seeded assignments',2:'In-faro cut-conjugate',3:'All2,359 magician banks'}
    import csv
    cells=list(csv.DictReader((OUT/'CELLS.csv').open(encoding='utf8')))
    table='| Family | Complete cells now | New seed executions | Combined seed/bank settings |\n| --- | ---: | ---: | ---: |\n'
    for f in [0,4,1,2,3]:
        complete=sum(int(c['family'])==f and c['complete']=='True' for c in cells);total=sum(int(c['family'])==f for c in cells)
        table+=f"| {names[f]} | {complete}/{total} | {fmt(s['families'][str(f)]['seeds'])} | {fmt(s['combined_families'][str(f)]['seed_bank_settings'])} |\n"
    report=f'''

## October 25, 2026 continuation: partial after another system sleep

**No readable Finnish or English appeared. All113 old capped cases are resolved, but243 settings remain incomplete. The four-hour wall limit was missed during a recorded system sleep. No research restarted on resume.**

The owner/orchestrator authorized this Tier1 continuation at **2026-10-24 23:58:03 UTC**, with fixed deadline **2026-10-25 03:58:03 UTC**. One worker used the initially clean `b44c388` checkout, sixteen native threads and no subagents/concurrent implementation. The frozen50-stream/2,268-cell menu, seed ranges, banks, RNGs, shuffle conventions, alphabets, framing, six opening windows and scoring/calibration standards remain unchanged. [Scope]({link}SCOPE.json), [bounded receipt-input addendum]({link}SCOPE_ADDENDUM.json), [missing menu]({link}PLAN.json), [asset check]({link}ASSET_CHECK.json).

Before target resumption, **70/70 independent Python physical-deck plants** pass **630/630 full-message re-encryptions**: two full-range seeds per RNG per recipe family, standard/removal shuffles and corrected83..121 body lengths with9/5 shared-prefix geometry. The second Noita replicate uses `(53296,16960)`. Original all-bank, before-top, carried-header, coordinate and seeded-class controls stay preserved. This is retention/re-encryption, not unique original-key recovery or gate credit. [Calibration]({link}CALIBRATION.json).

### Completed and remaining work

In-window immutable receipts finish **267/753 packets**, completing **134/377 previously incomplete cells**. New coverage is **{fmt(s['new_seed_settings'])} seed executions / {fmt(s['new_seed_bank_settings'])} declared seed/bank settings**. Combined coverage is **{fmt(s['combined_seed_settings'])} / {fmt(s['combined_seed_bank_settings'])}**, with **2,025/2,268 complete cells**. **243 cells /486 packets /2,678,051,520 seed-setting executions remain uncredited**, including the unreceipted1,048,576-seed packet below. Each complete XGAK/cheap cell still contains exactly1,053,681/16,781,001 numeric seeds; no range expansion occurred.

{table}
All **113 old capped cases** resolve negatively in five full-packet exact-state replays, with **83,886,080 re-executed seeds and zero new coverage credit**. The frozen4,096-node opening filter and2-second/100,000-state/2,000,000-node state-merging fallback are unchanged. Credited resumed packets also have **zero remaining caps**. The previously excluded **5,104-seed packet is re-executed as `resume_0000`** and credited within this new window; its original receipt remains excluded from the historical cutoff. [Rows]({link}TRIALS.csv), [all-cell interval accounting]({link}CELLS.csv), [summary]({link}SUMMARY.json), [cap dispositions and preservation checks]({link}VERIFICATION.json).

There are **zero confirmed all-six opening survivors**, so **zero saved full target outputs, scoring candidates or manual plaintext reading items**. No target candidate exists to read; synthetic control hits are excluded. The unchanged fixed FI/EN add-one bigram/trigram scorer is not reached by any credited puzzle case. [Reading/scoring scope]({link}SURVIVORS.json).

### Sleep, deadline and checkpoint outcome

Every long-running Python controller and native solver requests `SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED)` at startup and resets with `ES_CONTINUOUS` at exit. No persistent power setting changes occur. Native startup and every128-seed chunk check absolute UTC. Expired startup is rejected; an active synthetic replay given a250-millisecond deadline stops early and marks its range incomplete. That probe has zero coverage credit. [Compile/selftest]({link}COMPILE.json), [startup preflight]({link}PREFLIGHT.json), [live deadline probe]({link}DEADLINE_PROBE.json).

Each completed packet receives a synced immutable receipt and atomic checkpoint. The last checkpoint is **`resume_0266` at00:27:12.855832 UTC**. Windows Power-Troubleshooter records sleep **00:27:10.0158052..07:40:02.1158224 UTC**, **25,972.100 seconds (7h12m52.100s)**. The wake device is an AMD USB host controller; the sleep reason/requesting process are **UNKNOWN** because the bounded kernel-event queries return no matching42/107 record. The previous run's ApplicationAPI reason is not inherited. UTC/performance/awake measurements independently expose a large suspend gap; the entire observation span includes about110 seconds awake and a roughly25,966-second performance/awake difference. [OS event]({link}TIMING_OS_EVENTS.json), [clock/interruption audit]({link}INTERRUPTION.json), [timing]({link}TIMING.json).

On resume, the waiting controller raises `subprocess.TimeoutExpired` and exits; **no further packet is released and no search restarts**. `resume_0267` has an unreceipted native JSON reporting a full1,048,576-seed computation in1.44011 seconds, zero survivors/caps. Its finish timing lacks an in-window immutable receipt, so it is conservatively quarantined and receives **zero credit**. At most that single packet's credit is lost. Both owned solver/controller are stopped. **The four-hour wall-clock requirement was missed; no deadline extension is claimed.** Only metadata/documentation/checks/commit/push follows. [Quarantined packet]({link}LATE_PACKETS.json).

Original research sources, compact receipts, frozen assets and every old generated receipt match their retained hashes. This original report is preserved as an exact prefix with the dated appendage. The initial guard-function declaration-order compile failure and intermittent shell setup failures are retained; they precede target resumption. New native source/binary, synthetic packets, displays and bulk clock data remain ignored with hashes. [Attempts]({link}ATTEMPTS.json), [manifest/regeneration]({link}MANIFEST.json).

This is a finite partial negative, not a family exclusion. No unconstrained key fit, original-key gate credit/change, private fixture, historical answer, game process, Steam login, download, contact or external post occurred. No Tier2 promotion or new map node is added. Sparse width-one remains retired.

Single proposed next agent-only task: **{PARTIAL_NEXT}** It is not started here. A remaining-menu restart requires new owner/orchestrator direction; this expired run performs closeout only.
'''
    note=ROOT/'notes/RNG_SEEDED_DECKS_20261024.md';original=note.read_bytes()
    assert b'## October 25, 2026 continuation' not in original
    with note.open('ab') as f:f.write(report.encode('utf8'))
    assert note.read_bytes().startswith(original)
    daily=f'''On October25, 2026, we resumed the frozen random-seed deck menu and completed134 of377 unfinished settings.
We added1,461,239,424 seed executions, including the old5,104-seed late packet, and resolved all113 capped cases.
No opening survivor or readable text appeared;243 settings in486 packets remain incomplete.
Windows slept for7h12m52s despite process sleep-prevention requests, missing the four-hour wall limit; work stopped on resume and one unreceipted packet is excluded.
The next proposed task audits the recurring Windows suspend trigger before another timed search.

## RNG-seeded decks - October25 partial continuation

Owner/orchestrator-authorized Tier1; UTC start **October24 23:58:03**, deadline **October25 03:58:03**. **Wall limit missed; incomplete menu remains UNKNOWN.** [Dated report](RNG_SEEDED_DECKS_20261024.md#october-25-2026-continuation-partial-after-another-system-sleep), [summary]({link}SUMMARY.json), [rows]({link}TRIALS.csv), [cells]({link}CELLS.csv), [sleep event]({link}TIMING_OS_EVENTS.json), [verification]({link}VERIFICATION.json). One worker; no unknown-key fit or gate credit/change.

| Tier1 hypothesis | Expected observation/test | Result and numerical line |
| --- | --- | --- |
'''
    for fs,label in [([0,4],'Numeric seeds build XGAK letter permutations.'),([1],'Three seeded class shuffles encode letters.'),([2],'Seeded in-faro cuts select letters.'),([3],'Magician procedures use seeded initial decks.')]:
        n=sum(s['families'][str(f)]['seeds'] for f in fs);nb=sum(s['families'][str(f)]['seed_bank_settings'] for f in fs)
        daily+=f'| {label} | Resume only frozen missing ranges; require readable Finnish/English across messages with exact re-encryption. | **NOTHING executed /UNCLEAR unvisited:** {fmt(n)} new seed executions /{fmt(nb)} new seed/bank settings;0 openings. |\n'
    daily+=f'''| Capped opening cases hide a survivor. | Replay five original packets with the unchanged exact-state fallback. | **NOTHING:**113/113 negatively resolved;83,886,080 replayed seeds;0 new coverage credit. |
| The resumed pipeline retains its plants and respects deadlines. | Two full-range seeds per RNG/family, physical replays, expired startup/live expiry probes. | **Capability PASS /wall-limit FAIL:**70/70 plants,630 re-encryptions; one7h12m52s recorded sleep; no search restart. |

Numerical line: **267/753 packets;134/377 resumed cells complete;1,461,239,424 new seed executions /476,296,415,424 new declared seed/bank settings;113/113 old caps resolved;0 survivors/full target outputs/readings;243 cells/486 packets remain incomplete;0 fits/gate credit/change**. Combined: **22,799,402,748 seed executions /7,066,188,318,348 declared seed/bank settings;2,025/2,268 complete cells**.

The excluded old5,104-seed packet is re-executed under new authorization; one new unreceipted1,048,576-seed result stays quarantined. Per-process idle-sleep inhibition cannot stop an externally forced system suspend. Native absolute UTC guards, before/after clocks and synced checkpoints are active; no packet restarts after expiry. Sleep reason/requester remain UNKNOWN. All historical receipts/sources are unchanged, the report is appended, and bulk remains ignored with hashes. No private fixture, historical answer, game process, Steam login, download, contact or external post occurred. Sparse width-one stays retired.

Single proposed next agent-only task: **{PARTIAL_NEXT}** It is not started here. The expired run performs documentation/map checks, artifact budget, commit/push only.

## Previous daily summary: October24 partial RNG-seeded run

'''
    ideas=ROOT/'notes/IDEAS.md';ideas.write_text(daily+ideas.read_text(encoding='utf8'),encoding='utf8',newline='\n')
    agents=ROOT/'AGENTS.md';agents.write_text(f'''# Closed partial: RNG-seeded continuation, October25, 2026.

Owner/orchestrator-authorized four-hour Tier1. UTC start October24 23:58:03;
hard deadline October25 03:58:03. Windows records system sleep00:27:10..07:40:02
(7h12m52s); sleep reason/requester UNKNOWN. The wall limit was missed despite
per-process SetThreadExecutionState requests. On resume the waiting controller
exits; no search restarts. Metadata/documentation/checks/commit/push only follows.
In-window267/753 packets complete134/377 unfinished cells, adding1,461,239,424
seed executions /476,296,415,424 seed/bank settings. The old late5,104 seeds are
re-executed and credited. All113 old caps resolve negatively;0 caps remain.
243 cells/486 packets/2,678,051,520 seed executions remain uncredited. One new
unreceipted1,048,576-seed raw result is quarantined. Combined coverage is
22,799,402,748 seed executions /7,066,188,318,348 declared seed/bank settings;
2,025/2,268 complete cells;0 opening survivors/full target outputs/readable text.
All70 independent full-range plants pass630 physical re-encryptions before target.
Exact frozen definitions, clock/source audits and limits are in the dated appendage
to notes/RNG_SEEDED_DECKS_20261024.md. Historical source/receipts remain unchanged;
new native/bulk artifacts stay ignored with hashes. No unknown-key fit, gate credit/
change, private fixture, historical answer, game process, Steam login, download,
contact or external post occurred. Contact and sparse width-one remain ruled out.
Single proposed next agent-only task: {PARTIAL_NEXT}
It requires new direction; do not restart unfinished research in this expired run.

'''+agents.read_text(encoding='utf8'),encoding='utf8',newline='\n')
    readme=ROOT/'README.md';text=readme.read_text(encoding='utf8');end=text.index('\n## Earlier October24 developer save passphrases')
    readme.write_text(f'''# Noita Eye Messages

**Unsolved; the frozen RNG-seeded continuation is still partial.** The [October25 appendage](notes/RNG_SEEDED_DECKS_20261024.md#october-25-2026-continuation-partial-after-another-system-sleep) adds1,461,239,424 seed executions, completing134/377 unfinished settings and resolving all113 old capped cases. The old late5,104-seed packet is re-executed and included. Combined coverage reaches22,799,402,748 seed executions /7,066,188,318,348 declared seed/bank settings, with2,025/2,268 complete cells and zero opening survivors/readable text. Windows slept7h12m52s despite process sleep-prevention requests; the four-hour wall limit was missed, one new unreceipted packet is excluded, and no search restarts. Seventy independent full-range plants pass630 re-encryptions. The original-key gate is unchanged. Next proposed agent-only task: audit the recurring Windows suspend trigger before another timed RNG run.
'''+text[end:],encoding='utf8',newline='\n')
    save(OUT/'DOCUMENTATION.json',dict(utc=utc().isoformat(),original_report_bytes=len(original),original_report_sha256=hashlib.sha256(original).hexdigest(),original_report_exact_prefix_preserved=True,files=[pin(q) for q in [note,ideas,agents,readme]],next_agent_only_task=PARTIAL_NEXT,wall_clock_limit_met=False,search_restarted=False,tier2_promotion=False))
    print('Partial dated report, Tier1/five-line summary, AGENTS and README updated; no search restart',flush=True)

def docs():
    guard();s=read(OUT/'SUMMARY.json');v=read(OUT/'VERIFICATION.json')
    assert s['remaining_packets']==s['remaining_unknown_cases']==s['opening_survivors']==0
    assert s['combined_complete_cells']==2268 and not s['clock_gaps']
    fmt=lambda n:f'{n:,}';link='../results/rng_seeded_decks_resume_20261025/'
    oldcells=read(OLD/'CELLS.json')['cells'];newcells=list(__import__('csv').DictReader((OUT/'CELLS.csv').open(encoding='utf8')))
    names={0:'Distinct-site XGAK',4:'Independent-permutation XGAK',1:'Shared-class, fixed/seeded assignments',2:'In-faro cut-conjugate',3:'All 2,359 magician banks'}
    table='| Family | Previously complete cells | Complete now | New seed executions | Combined seed/bank settings |\n| --- | ---: | ---: | ---: | ---: |\n'
    for f in [0,4,1,2,3]:
        before=sum(c['complete'] and c['cell'][2]==f for c in oldcells);total=sum(int(c['family'])==f for c in newcells)
        table+=f"| {names[f]} | {before}/{total} | {total}/{total} | {fmt(s['families'][str(f)]['seeds'])} | {fmt(s['combined_families'][str(f)]['seed_bank_settings'])} |\n"
    report=f'''

## October 25, 2026 continuation: frozen menu completed

**No readable Finnish or English appeared. The frozen menu is now complete, with zero opening survivors and zero remaining capped cases.** The original October 24 report and receipts above retain their historical partial/overrun status; this newly authorized continuation supplies the missing coverage without changing those bytes.

The owner/orchestrator authorized this four-hour Tier 1 continuation at **2026-10-24 23:58:03 UTC**, with absolute hard deadline **2026-10-25 03:58:03 UTC**. Research release stops thirty minutes earlier. One worker used the initially clean `b44c388` checkout; native computation uses sixteen threads, with no subagents or concurrent implementation. [Scope]({link}SCOPE.json), [frozen missing-packet plan]({link}PLAN.json), [asset/source hashes]({link}ASSET_CHECK.json).

### Deadline and calibration preflight

Every long-running Python controller and native solver calls `SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED)` at startup and resets with `ES_CONTINUOUS` at exit. Persistent power settings are unchanged. The native process checks absolute UTC at startup and before each 128-seed chunk, and the controller checks before release and after return. A live synthetic replay, given a 250-millisecond absolute deadline, stops early and marks its coverage incomplete; a separately expired startup is rejected. This probe earns zero Eye/control coverage credit. [Startup checks]({link}PREFLIGHT.json), [running-loop deadline check]({link}DEADLINE_PROBE.json).

Before target resumption, **70/70 independent Python physical-deck plants** are retained and **630/630 full-message re-encryptions** pass: two full-range seeds per RNG for each of the five recipe families, using standard/removal shuffles, the corrected body lengths and 9/5 shared-prefix geometry. The second Noita replicate uses `(53296,16960)`. The historical all-bank, before-top/carried-header, coordinate and seeded-class controls remain preserved. These checks establish retention/re-encryption, not unique original-key recovery or new gate credit. [Calibration]({link}CALIBRATION.json).

### Coverage and capped cases

All **377 previously incomplete cells / 753 packets** finish their exact frozen ranges. The former late **5,104-seed packet is re-executed within this new window**, rather than retroactively changing the original cutoff. New coverage is **{fmt(s['new_seed_settings'])} seed-setting executions / {fmt(s['new_seed_bank_settings'])} seed/bank settings**. Combined coverage is **{fmt(s['combined_seed_settings'])} / {fmt(s['combined_seed_bank_settings'])}**, across **2,268/2,268 complete cells**. Each full XGAK/cheap cell still has exactly **1,053,681/16,781,001 numeric seeds**; no range or seed constructor is expanded.

{table}
Five separate exact-state replays resolve all **113 old capped cases negatively**, with **{fmt(s['old_cap_reexecuted_seeds'])} replayed seeds and zero new coverage credit**. The original 4,096-node filter and its frozen state-merging fallback (2 seconds, 100,000 states, 2,000,000 nodes) are unchanged. The resumed primary packets also finish without remaining caps. No RNG, shuffle, alphabet, bank, framing, six-opening window, scoring rule or calibration verdict standard changes. [Exact execution rows]({link}TRIALS.csv), [all-cell interval accounting]({link}CELLS.csv), [summary]({link}SUMMARY.json), [independent accounting/source checks]({link}VERIFICATION.json).

There are **zero all-six opening survivors**, hence **zero full target outputs, scoring candidates or manual plaintext reading items**. No target output exists to read. The unchanged Finnish/English add-one bigram/trigram scorer remains available, but no puzzle candidate reaches it. Synthetic calibration hits are excluded. [Reading/scoring receipt]({link}SURVIVORS.json).

### Timing, preservation and limits

Receipts are flushed and synced after every packet, followed by an atomic checkpoint. Before/after UTC, performance-counter and Windows sleep-excluding awake-clock measurements are recorded for every packet; between-packet checks are active for the target batch. **No unexpected UTC/suspend gaps are recorded** (five-second detection threshold). Maximum absolute UTC/performance-counter difference is **{s['max_abs_clock_jump_seconds']:.6f} seconds**; maximum performance/awake difference is **{s['max_suspend_gap_seconds']:.6f} seconds**. Normal sandbox shell setup intermittently failed; fallback execution restored access without changing the deadline. The first native compile failed because the guard function was declared after its template call site; the preserved correction moves only that guard before the templates. No target work preceded calibration. [Timing]({link}TIMING.json), [attempts]({link}ATTEMPTS.json), [manifest/regeneration]({link}MANIFEST.json).

Every original receipt, research source and frozen asset still matches its recorded bytes. The original report is preserved as an exact prefix with this dated appendage. New native sources, binaries, packets, hit displays and clock logs stay ignored and hashed. This remains a finite negative: other RNGs, seeds, key constructions or message framings are not excluded. No unconstrained key fit, original-key gate credit/change, private fixture, historical answer access, game process, Steam login, download, contact or external post occurred. No Tier 2 promotion or map node is added.

The single proposed next agent-only task is: **{NEXT}** It is not started in this run. Finish documentation/map checks, staged artifact budget, commit and push.
'''
    note=ROOT/'notes/RNG_SEEDED_DECKS_20261024.md';original=note.read_bytes()
    assert b'## October 25, 2026 continuation' not in original
    with note.open('ab') as f:f.write(report.encode('utf8'))
    assert note.read_bytes().startswith(original)
    numerical=f"{fmt(s['new_seed_settings'])} new seed executions; {fmt(s['new_seed_bank_settings'])} new seed/bank settings; 377/377 resumed cells; 753/753 packets; 113/113 old caps resolved; 0 survivors/full outputs/readings/clock gaps; 0 fits/gate credit/change"
    daily=f'''On October 25, 2026, we completed all 377 unfinished settings in the frozen random-seed deck search.
The continuation added {fmt(s['new_seed_settings'])} seed and recipe executions, including the formerly late 5,104-seed packet.
All 113 old capped cases were resolved, and all 2,268 cells now have complete declared ranges.
No opening survivor or readable text appeared; all seventy planted controls passed, and no unexpected clock or sleep gaps were recorded.
The next proposed task checks save-passphrase provenance in the already-local October 2020 executables.

## RNG-seeded decks - October 25 frozen-menu completion

Owner/orchestrator-authorized Tier 1; UTC start **October 24 23:58:03**, hard deadline **October 25 03:58:03**. [Dated report](RNG_SEEDED_DECKS_20261024.md#october-25-2026-continuation-frozen-menu-completed), [summary]({link}SUMMARY.json), [exact rows]({link}TRIALS.csv), [all cells]({link}CELLS.csv), [verification]({link}VERIFICATION.json). One worker; native threads; no unknown-key fit or gate credit/change.

| Tier 1 hypothesis | Expected observation/test | Result and numerical line |
| --- | --- | --- |
'''
    for fs,label in [([0,4],'Numeric seeds build XGAK letter permutations.'),([1],'Three seeded class shuffles encode letters.'),([2],'Seeded in-faro cuts select letters.'),([3],'Magician procedures use a seeded initial deck.')]:
        n=sum(s['families'][str(f)]['seeds'] for f in fs);nb=sum(s['families'][str(f)]['seed_bank_settings'] for f in fs)
        daily+=f"| {label} | Finish only frozen missing ranges, then require readable Finnish/English across messages with exact re-encryption. | **NOTHING:** {fmt(n)} new seed executions / {fmt(nb)} new seed/bank settings; 0 opening survivors. |\n"
    daily+=f'''| The capped opening cases hide a survivor. | Replay five original packets with the frozen exact-state fallback. | **NOTHING:** 113/113 negatively resolved; {fmt(s['old_cap_reexecuted_seeds'])} replayed seeds; zero new coverage credit. |
| The resumed pipeline retains its declared plants and respects UTC deadlines. | Two full-range seeds per RNG/family; independent physical replay; expired startup and running-loop probes. | **Capability PASS:** 70/70 plants, 630 re-encryptions; 0 unexpected clock gaps. No Eye signal/gate credit. |

Numerical line: **{numerical}**. Combined: **{fmt(s['combined_seed_settings'])} seed executions / {fmt(s['combined_seed_bank_settings'])} declared seed/bank settings; 2,268/2,268 complete cells**.

Per-process system-sleep inhibition, absolute UTC guards and per-packet checkpoints are active. The excluded 5,104-seed packet is re-executed under the new authorization; its original receipt remains excluded from the old window. No target output exists to score/read. All prior source/receipt bytes remain unchanged, the dated report is appended, and new bulk stays ignored with hashes. No private fixture, historical answer, game process, Steam login, download, contact or external post occurred. Sparse width-one remains retired.

Single proposed next agent-only task: **{NEXT}** It is not started here. Finish documentation/map checks, staged artifact budget, commit/push and stop.

## Previous daily summary: October 24 partial RNG-seeded run

'''
    ideas=ROOT/'notes/IDEAS.md';ideas.write_text(daily+ideas.read_text(encoding='utf8'),encoding='utf8',newline='\n')
    agents=ROOT/'AGENTS.md'
    block=f'''# Completed: frozen RNG-seeded menu continuation, October 25, 2026.

Owner/orchestrator-authorized four-hour Tier 1. UTC start October24 23:58:03;
hard deadline October25 03:58:03. All377 incomplete cells /753 packets finish:
{fmt(s['new_seed_settings'])} new seed executions /{fmt(s['new_seed_bank_settings'])} new seed/bank settings.
The formerly excluded5,104-seed packet is re-executed within this window.
All113 old capped cases resolve negatively; no caps or incomplete cells remain.
Combined: {fmt(s['combined_seed_settings'])} seed executions /{fmt(s['combined_seed_bank_settings'])} declared seed/bank settings;
2,268/2,268 complete cells;0 opening survivors, full target outputs or readable text.
All70 independent full-range plants pass630 physical re-encryptions before target.
Per-process SetThreadExecutionState requests/reset, native absolute UTC startup/chunk
checks and per-packet synced checkpoints are active;0 unexpected clock/suspend gaps.
The dated appendage in notes/RNG_SEEDED_DECKS_20261024.md records exact scope and limits.
Historical sources/receipts stay unchanged; new native/bulk artifacts remain ignored
with hashes. No unknown-key fit, original-key gate credit/change, private fixture,
historical answer, game process, Steam login, download, contact or external post occurred.
Finish documentation/map checks, staged artifact budget, commit and push.
Single proposed next agent-only task: {NEXT}
Do not start it in this run. Contact remains ruled out; sparse width-one remains retired.

'''
    agents.write_text(block+agents.read_text(encoding='utf8'),encoding='utf8',newline='\n')
    readme=ROOT/'README.md';text=readme.read_text(encoding='utf8');end=text.index('\n## Earlier October24 developer save passphrases')
    brief=f'''# Noita Eye Messages

**Unsolved; the frozen RNG-seeded deck menu is complete.** The [October 25 continuation](notes/RNG_SEEDED_DECKS_20261024.md#october-25-2026-continuation-frozen-menu-completed) finishes all 377 incomplete cells and resolves all 113 capped cases. It adds {fmt(s['new_seed_settings'])} seed executions, including a re-execution of the formerly late 5,104-seed packet. Combined coverage is {fmt(s['combined_seed_settings'])} seed executions / {fmt(s['combined_seed_bank_settings'])} declared seed/bank settings across 2,268 complete cells, with zero opening survivors or readable text. Seventy new full-range planted controls pass 630 re-encryptions; no clock/suspend gaps are recorded. The finite negative does not exclude other seed/key/framing choices, and the original-key gate is unchanged. Next proposed agent-only task: compare save-passphrase/call-site provenance in the already-local October 2020 executables.
'''
    readme.write_text(brief+text[end:],encoding='utf8',newline='\n')
    save(OUT/'DOCUMENTATION.json',dict(utc=utc().isoformat(),original_report_bytes=len(original),original_report_sha256=hashlib.sha256(original).hexdigest(),original_report_exact_prefix_preserved=True,files=[pin(p) for p in [note,ideas,agents,readme]],next_agent_only_task=NEXT,tier2_promotion=False))
    print('Dated report appendage, Tier1 rows/five-line summary, AGENTS and README updated',flush=True)

def main():
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['init','compile','preflight','deadline_probe','asset_check','calibrate','batch','collect','docs','partial_docs','format_docs','checks','manifest']);a=p.parse_args()
    api=ctypes.windll.kernel32.SetThreadExecutionState;api.argtypes=[ctypes.c_ulong];api.restype=ctypes.c_ulong
    if not api(0x80000001):raise OSError('process sleep prevention failed')
    try:globals()[{'compile':'compile_native'}.get(a.stage,a.stage)]()
    finally:api(0x80000000)

if __name__=='__main__':main()
