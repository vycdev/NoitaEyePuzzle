"""Finish only the 486 frozen RNG packets under a four-hour awake-time budget.

No power/event log access. Historical scripts and receipts are read-only.
"""
from __future__ import annotations
import argparse, collections, csv, ctypes, hashlib, importlib.util, json, os
import subprocess, sys, time
from datetime import datetime, timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PREV=ROOT/'results/rng_seeded_decks_resume_20261025'
OUT=ROOT/'results/rng_seeded_decks_finish_20261025'
GEN=OUT/'generated'
spec=importlib.util.spec_from_file_location('prior_resume',ROOT/'scripts/rng_seeded_decks_resume_20261025.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
read=m.read;save=m.save;pin=m.pin;utc=m.utc
m.OUT=OUT;m.GEN=GEN;m.EXE=GEN/'finish.exe'

def sample():
    val=ctypes.c_ulonglong()
    if not ctypes.windll.kernel32.QueryUnbiasedInterruptTime(ctypes.byref(val)):raise OSError('awake clock failed')
    return dict(utc=utc().isoformat(),perf=time.perf_counter(),awake=val.value/1e7)
def elapsed():return sample()['awake']-read(OUT/'SCOPE.json')['start_clock']['awake']
def guard():
    if elapsed()>=14400:raise TimeoutError('four-hour active-compute budget exhausted')
def event(obj):
    with (GEN/'events.jsonl').open('a',encoding='utf8') as f:
        f.write(json.dumps(dict(utc=utc().isoformat(),**obj))+'\n');f.flush();os.fsync(f.fileno())
def checkpoint(obj):
    q=GEN/'checkpoint.tmp'
    with q.open('w',encoding='utf8') as f:json.dump(obj,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
    os.replace(q,GEN/'checkpoint.json')
def delta(a,b):
    wall=(datetime.fromisoformat(b['utc'])-datetime.fromisoformat(a['utc'])).total_seconds()
    return dict(wall_seconds=wall,awake_seconds=b['awake']-a['awake'],perf_seconds=b['perf']-a['perf'],clock_jump_seconds=wall-(b['perf']-a['perf']),sleep_gap_seconds=max(0.,b['perf']-a['perf']-(b['awake']-a['awake'])))
def native(cmd,tag,timeout=690,env=None):
    guard();before=sample()
    prior=None
    if (GEN/'last_clock.json').exists():prior=read(GEN/'last_clock.json')
    if prior:event(dict(type='between_packet_clock',tag=tag,before=prior,after=before,**delta(prior,before)))
    deadline=read(OUT/'SCOPE.json')['start_clock']['awake']+14400
    penv=dict(os.environ,RNG_FINISH_AWAKE_DEADLINE_100NS=str(int(deadline*1e7)),**(env or {}))
    proc=subprocess.Popen(cmd,cwd=ROOT,env=penv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    # Poll by Windows awake time; a suspend does not expire a waiting packet.
    while proc.poll() is None:
        if sample()['awake']-before['awake']>timeout or elapsed()>=14400:
            proc.kill();stdout,stderr=proc.communicate();raise TimeoutError(f'{tag}: active timeout; raw partial output preserved')
        time.sleep(.05)
    stdout,stderr=proc.communicate();after=sample();d=delta(before,after)
    event(dict(type='packet_clock',tag=tag,before=before,after=after,**d,returncode=proc.returncode))
    q=GEN/'last_clock.tmp';q.write_text(json.dumps(after),encoding='utf8');os.replace(q,GEN/'last_clock.json')
    if proc.returncode:raise RuntimeError(f'{tag}: {proc.returncode}: {stdout} {stderr}')
    return subprocess.CompletedProcess(cmd,proc.returncode,stdout,stderr),dict(start=before['utc'],finish=after['utc'],clock=d,command=cmd)

GUARD=r'''
#include <windows.h>
// Only execution timing differs from the frozen search implementation.
struct AwakeClock {
 using rep=long long;using period=std::ratio<1,10000000>;
 using duration=std::chrono::duration<rep,period>;
 using time_point=std::chrono::time_point<AwakeClock>;
 static constexpr bool is_steady=true;
 static time_point now(){ULONGLONG v;if(!QueryUnbiasedInterruptTime(&v))throw std::runtime_error("awake clock failed");return time_point(duration(v));}
};
bool finish_awake_ok(){const char*v=std::getenv("RNG_FINISH_AWAKE_DEADLINE_100NS");if(!v)throw std::runtime_error("missing active deadline");return AwakeClock::now().time_since_epoch().count()<std::stoll(v);}
struct FinishExecution {
 FinishExecution(){if(!SetThreadExecutionState(ES_CONTINUOUS|ES_SYSTEM_REQUIRED))throw std::runtime_error("sleep request failed");}
 ~FinishExecution(){SetThreadExecutionState(ES_CONTINUOUS);}
};
'''
def patched_source():
    s=(ROOT/'scripts/rng_seeded_decks_20261024.cpp').read_text(encoding='utf8')
    assert s.count('#include <vector>')==1
    s=s.replace('std::chrono::steady_clock','AwakeClock')
    s=s.replace('#include <vector>','#include <vector>\n'+GUARD)
    s=s.replace('int main(int argc,char**argv){try{','int main(int argc,char**argv){try{\n FinishExecution execution;if(!finish_awake_ok())throw std::runtime_error("active deadline");')
    s=s.replace('if(argc<2)return 2;std::string mode=argv[1];','if(argc<2)return 2;std::string mode=argv[1];if(mode=="guardcheck"){std::cout<<"awake/sleep guard active\\n";return 0;}')
    s=s.replace('if(AwakeClock::now()>=end){expired=true;break;}','if(!finish_awake_ok()||AwakeClock::now()>=end){expired=true;break;}')
    return s
m.guard=guard;m.native=native;m.event=event;m.checkpoint=checkpoint;m.patched_source=patched_source;m.NATIVE_GUARD=GUARD

def init():
    GEN.mkdir(parents=True,exist_ok=True);start=sample()
    # Conservatively include five minutes of repository inspection before this clock.
    start['awake']-=300;start['perf']-=300
    from datetime import timedelta
    start['utc']=(datetime.fromisoformat(start['utc'])-timedelta(seconds=300)).isoformat()
    tracked=subprocess.check_output(['git','ls-files','results/rng_seeded_decks_20261024','results/rng_seeded_decks_resume_20261025','scripts/rng_seeded_decks_20261024.py','scripts/rng_seeded_decks_20261024.cpp','scripts/rng_seeded_decks_resume_20261025.py'],cwd=ROOT,text=True).splitlines()
    baseline=[pin(ROOT/p) for p in tracked]
    reports=[pin(ROOT/p) for p in ['AGENTS.md','notes/IDEAS.md','notes/RNG_SEEDED_DECKS_20261024.md','README.md']]
    old=read(PREV/'PLAN.json');completed={m.receipt_key(read(PREV/'generated'/f'resume_{i:04}.receipt.json')) for i in range(267)}
    missing=[dict(j,prior_index=i) for i,j in enumerate(old['jobs']) if m.job_key(j) not in completed]
    assert len(missing)==486 and len({m.job_key(j)[:9] for j in missing})==243
    n=sum(len((m.OG/f"extra_{j['hi']}.txt").read_text().split()) if j.get('extra') else j['hi']-j['lo'] for j in missing)
    assert n==2678051520 and missing[0]['prior_index']==267
    save(OUT/'SCOPE.json',dict(recorded_utc=utc().isoformat(),start_clock=start,budget_seconds=14400,research_release_cutoff_seconds=12600,preparation_allowance_seconds=300,tier=1,base=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),owned=['scripts/rng_seeded_decks_finish_20261025.py','results/rng_seeded_decks_finish_20261025/**'],shared_edits=[r['path'] for r in reports]+['data/research-map.json','notes/RESEARCH_MAP.md'],historical_baseline=baseline,report_baseline=reports,read_allowlist=[r['path'] for r in baseline]+['results/rng_seeded_decks_20261024/generated/FINAL_PLAN.json','results/rng_seeded_decks_20261024/generated/banks.bin','results/rng_seeded_decks_20261024/generated/bank_arrays.json','results/rng_seeded_decks_20261024/generated/triple_index.bin','results/rng_seeded_decks_20261024/generated/packet_body16.txt','results/rng_seeded_decks_20261024/generated/packet_carry1.txt','results/rng_seeded_decks_20261024/generated/extra_1048576.txt','results/rng_seeded_decks_20261024/generated/extra_16777216.txt','results/rng_seeded_decks_20261024/generated/source_world_seed.txt','results/rng_seeded_decks_20261024/generated/language_models.json','results/rng_seeded_decks_20261024/generated/MANIFEST.json','results/rng_seeded_decks_20261024/generated/*.receipt.json (direct children only)','results/rng_seeded_decks_resume_20261025/generated/MANIFEST.json','results/rng_seeded_decks_resume_20261025/generated/resume_NNNN.receipt.json for N=0..266','scripts/noita_native_rng.py','scripts/magician_procedures_20261024.py','scripts/tier1_game_autokey_language_inspection.py','scripts/check_artifact_budget.py','scripts/build_research_map.py','tests/test_research_map.cjs'],workers='One worker, sixteen native threads, no subagents.',authorization='Latest owner/orchestrator prompt supersedes expired wall deadlines. Four hours of sleep-excluding active elapsed compute time; retain per-process sleep request; no power settings or power/event logs. Exactly frozen remaining packets only; quarantined packet re-executed, not added twice.',privacy='No private fixture, historical answer, game process, Steam login, downloads, contact or external post.'))
    save(OUT/'PLAN.json',dict(utc=utc().isoformat(),packets=486,cells=243,seed_executions=n,jobs=missing,quarantined_packet='Prior resume_0267 is the first of the486 remaining packets, not a487th unique packet. Re-execute its1048576 seeds; original raw result remains excluded.'))
    m.asset_check();event(dict(type='start',clock=start));print('INIT PASS486 packets /243 cells /2678051520 seeds',flush=True)
def compile_native():m.compile_native()
def preflight():
    ok,meta=native([str(m.EXE),'guardcheck'],'guard_valid',10)
    env=dict(os.environ,RNG_FINISH_AWAKE_DEADLINE_100NS='0')
    bad=subprocess.run([str(m.EXE),'guardcheck'],env=env,capture_output=True,text=True,timeout=10)
    assert bad.returncode==3 and 'active deadline' in bad.stderr
    assert (GEN/'resume.cpp').read_text(encoding='utf8')==patched_source()
    save(OUT/'PREFLIGHT.json',dict(utc=utc().isoformat(),valid_stdout=ok.stdout,expired_returncode=bad.returncode,expired_stderr=bad.stderr,source_patch_exact=True,clock_description='UTC plus performance and sleep-excluding QueryUnbiasedInterruptTime; count all awake elapsed time including orchestration, not sum of16 thread CPU time; native chunk,600s packet and2s fallback clocks exclude sleep.',sleep='Per-process SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED), reset at exit. No settings or power/event logs. Continue packet on wake; resume last immutable checkpoint if controller restarts.',**meta))
    print('PREFLIGHT PASS active deadline and exact timing-only patch',flush=True)
def calibrate():m.calibrate()
def live_probe():
    if (OUT/'DEADLINE_PROBE.json').exists():return
    cmd=read(GEN/'cal_k0_r0_f0.receipt.json')['command'][:];cmd[cmd.index('--out')+1]=str(GEN/'deadline_probe')
    env=dict(os.environ,RNG_FINISH_AWAKE_DEADLINE_100NS=str(int((sample()['awake']+.25)*1e7)))
    a=sample();r=subprocess.run(cmd,cwd=ROOT,env=env,capture_output=True,text=True,timeout=10);b=sample();d=read(GEN/'deadline_probe.json')
    assert not r.returncode and d['expired'] and not d['contiguous_coverage'] and 0<d['completed_seeds']<d['requested_seeds']
    save(OUT/'DEADLINE_PROBE.json',dict(utc=utc().isoformat(),result=d,clock=delta(a,b),verdict='PASS: live active-deadline stop; synthetic replay has zero coverage credit.'))
    print('LIVE DEADLINE PASS',flush=True)
def batch():
    assert read(OUT/'CALIBRATION.json')['plants']==70;live_probe();m.asset_check()
    for i,j in enumerate(read(OUT/'PLAN.json')['jobs']):
        guard()
        if elapsed()>=12600:break
        r=m.run_job(j,f'finish_{i:04}')
        if r['opening_survivors']:raise RuntimeError('Opening survivor saved; pause batch for full scoring, physical re-encryption and human reading')
    print('BATCH COMPLETE active_seconds',elapsed(),flush=True)

def main():
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['init','compile','preflight','calibrate','batch','run','collect','manifest']);a=p.parse_args()
    api=ctypes.windll.kernel32.SetThreadExecutionState;api.argtypes=[ctypes.c_ulong];api.restype=ctypes.c_ulong
    if not api(0x80000001):raise OSError('process sleep request failed')
    try:
        if a.stage=='run':
            for name,f in [('COMPILE',compile_native),('PREFLIGHT',preflight),('CALIBRATION',calibrate)]:
                if not (OUT/(name+'.json')).exists():f()
            batch()
        else:globals()[{'compile':'compile_native'}.get(a.stage,a.stage)]()
    finally:api(0x80000000)


def collect():
    plan=read(OUT/'PLAN.json')['jobs'];rows=[]
    for i,j in enumerate(plan):
        p=GEN/f'finish_{i:04}.receipt.json'
        if not p.exists():continue
        r=read(p);assert m.receipt_key(r)==m.job_key(j)
        assert r['contiguous_coverage'] and not r['expired'] and r['completed_seeds']==r['requested_seeds']
        rows.append(r)
    completed={m.receipt_key(r) for r in rows};missing=[j for j in plan if m.job_key(j) not in completed]
    families={}
    for r in rows:
        f=families.setdefault(str(r['family']),dict(seeds=0,seed_bank_settings=0,packets=0,caps=0,survivors=0))
        for k,v in [('seeds','completed_seeds'),('seed_bank_settings','seed_bank_trials'),('caps','opening_caps'),('survivors','opening_survivors')]:f[k]+=r[v]
        f['packets']+=1
    old=read(PREV/'SUMMARY.json');now=sample();events=[json.loads(l) for l in (GEN/'events.jsonl').read_text().splitlines()]
    # Include clock observations during controller preparation and final accounting.
    last=read(GEN/'last_clock.json') if (GEN/'last_clock.json').exists() else read(OUT/'SCOPE.json')['start_clock']
    finish_event=dict(type='collection_clock',before=last,after=now,**delta(last,now));events.append(finish_event)
    clocks=[e for e in events if 'sleep_gap_seconds' in e];gaps=[e for e in clocks if e['sleep_gap_seconds']>5]
    s=dict(utc=utc().isoformat(),planned_packets=486,completed_packets=len(rows),completed_cells=243-len({m.job_key(j)[:9] for j in missing}),remaining_packets=len(missing),remaining_cells=len({m.job_key(j)[:9] for j in missing}),new_seed_executions=sum(r['completed_seeds'] for r in rows),new_seed_bank_settings=sum(r['seed_bank_trials'] for r in rows),combined_seed_executions=old['combined_seed_settings']+sum(r['completed_seeds'] for r in rows),combined_seed_bank_settings=old['combined_seed_bank_settings']+sum(r['seed_bank_trials'] for r in rows),combined_complete_cells=2268-len({m.job_key(j)[:9] for j in missing}),opening_survivors=sum(r['opening_survivors'] for r in rows),remaining_caps=sum(r['opening_caps'] for r in rows),all_nine_numeric_decoders=sum(r['all_message_decoders'] for r in rows),families=families,quarantined1048576_packet_reexecuted=any(r['tag']=='finish_0000' for r in rows),duplicate_coverage_credit=0,clock_gaps=gaps,active_elapsed_seconds=now['awake']-read(OUT/'SCOPE.json')['start_clock']['awake'],calibration_plants=read(OUT/'CALIBRATION.json')['plants'] if (OUT/'CALIBRATION.json').exists() else 0)
    expected=read(m.OLD/'VERIFICATION.json')
    if not missing:
        assert s['combined_seed_executions']==expected['expected_seed_setting_executions']
        assert s['combined_seed_bank_settings']==expected['expected_seed_bank_settings']
    save(OUT/'SUMMARY.json',s)
    fields=['tag','kind','variant','family','alphabet','timing','partition','frame','x','y','extra','seedset','lo','hi','completed_seeds','seed_bank_trials','opening_survivors','opening_caps','seconds','start','finish']
    with (OUT/'TRIALS.csv').open('x',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
    historical=[]
    for b in read(OUT/'SCOPE.json')['historical_baseline']:
        assert pin(ROOT/b['path'])==b,b['path'];historical.append(b)
    # Verify only bounded, named historical manifest members; no recursive data scan.
    preserved_generated=[]
    for directory in [m.OLD,PREV]:
        man=read(directory/'MANIFEST.json');listing=ROOT/man['listing']['path'];assert pin(listing)==man['listing']
        pins=read(listing);pinned={v['path']:v for v in pins}
        if directory==m.OLD:
            pp=list(m.OG.glob('*.receipt.json'))+[m.OG/n for n in ['FINAL_PLAN.json','banks.bin','bank_arrays.json','triple_index.bin','packet_body16.txt','packet_carry1.txt','extra_1048576.txt','extra_16777216.txt','source_world_seed.txt','language_models.json']]
        else:pp=[PREV/'generated'/f'resume_{i:04}.receipt.json' for i in range(267)]
        for p in pp:
            q=pin(p);assert q==pinned[q['path']],q['path'];preserved_generated.append(q)
    save(GEN/'PRESERVED_GENERATED.json',preserved_generated)
    # Rebuild all cell intervals from the original and first continuation receipts.
    original=m.old_module();origrows,_=original.target_receipts()
    priorrows=[read(PREV/'generated'/f'resume_{i:04}.receipt.json') for i in range(267)]
    bycell=collections.defaultdict(list)
    for r in origrows+priorrows+rows:bycell[m.receipt_key(r)[:9]].append(r)
    cells=[]
    for key,rr in sorted(bycell.items()):
        hi=2**20 if key[2] in (0,4) else 2**24;pos=0;gap=False
        for r in sorted((r for r in rr if not r['extra']),key=lambda r:r['lo']):
            if r['lo']!=pos or r['completed_seeds']!=r['hi']-r['lo']:gap=True
            pos=r['hi']
        extras=[r for r in rr if r['extra']];nextra=sum(r['completed_seeds'] for r in extras)
        want=len((m.OG/f'extra_{hi}.txt').read_text().split())+1
        cells.append(dict(zip(['kind','variant','family','alphabet','timing','partition','frame','x','y'],key))|dict(range_hi=hi,completed_hi=pos,extra_seeds=nextra,complete=not gap and pos==hi and nextra==want and len(extras)==2,overlap_or_gap=gap))
    assert len(cells)==2268 and sum(c['complete'] for c in cells)==s['combined_complete_cells']
    with (OUT/'CELLS.csv').open('x',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(cells[0]));w.writeheader();w.writerows(cells)
    scorer=original.load_project('tier1_game_autokey_language_inspection');models=read(m.OG/'language_models.json');hits=[]
    for r in rows:
        for line in (GEN/(r['tag']+'.hits.jsonl')).read_text().splitlines():
            h=json.loads(line);alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ ' if h['alphabet']==27 else 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 '
            texts=[''.join(alphabet[a] for a in d['text']) for d in h['outputs']]
            scores=[scorer.score_codes(scorer.codes_from_text(t),[models['FI'],models['EN']])[0] for t in texts]
            hits.append(dict(case=r['tag'],seed=h['seed'],bank=h['bank'],texts=texts,scores=[sum(t[j] for t in scores)/9 for j in range(2)],outputs=h['outputs']))
    save(GEN/'SCORED_SURVIVORS.json',hits)
    save(OUT/'SURVIVORS.json',dict(utc=utc().isoformat(),opening_survivors=len(hits),full_decoder_invocations=9*len(hits),manual_reading_items=0 if not hits else 'PENDING',score_output=pin(GEN/'SCORED_SURVIVORS.json'),scorer='Frozen equal-message-mean Finnish/English add-one bigram/trigram scoring; no target-fitted threshold.',assessment='No target candidate exists to read.' if not hits else 'REQUIRES HUMAN READING AND INDEPENDENT PHYSICAL REENCRYPTION'))
    save(OUT/'TIMING.json',dict(utc=utc().isoformat(),start_clock=read(OUT/'SCOPE.json')['start_clock'],finish_clock=now,active_elapsed_seconds=s['active_elapsed_seconds'],within_four_hour_budget=s['active_elapsed_seconds']<14400,sleep_gap_detection_threshold_seconds=5,sleep_gaps=gaps,clock_log=pin(GEN/'events.jsonl'),event_or_power_logs_accessed=False,persistent_power_settings_changed=False,mode='All awake elapsed time counted, including orchestration and conservative five-minute preparation allowance;16-thread CPU seconds are not summed. Sleep does not expire an in-flight packet.'))
    save(OUT/'VERIFICATION.json',dict(utc=utc().isoformat(),historical_tracked_files_preserved=len(historical),historical_generated_files_preserved=len(preserved_generated),historical_generated_manifest=pin(GEN/'PRESERVED_GENERATED.json'),native_source_exact_timing_only_patch=(GEN/'resume.cpp').read_text(encoding='utf8')==patched_source(),full_plan_coverage=not missing,all2268_cells_rebuilt_from_exact_intervals=True,expected_seed_executions=expected['expected_seed_setting_executions'],expected_seed_bank_settings=expected['expected_seed_bank_settings'],original_key_gate_credit=0))
    print(json.dumps(s,indent=2),flush=True)

def manifest():
    paths=sorted(p for p in GEN.iterdir() if p.is_file() and p.name!='MANIFEST.json')
    save(GEN/'MANIFEST.json',[pin(p) for p in paths])
    save(OUT/'MANIFEST.json',dict(utc=utc().isoformat(),files=len(paths),bytes=sum(p.stat().st_size for p in paths),listing=pin(GEN/'MANIFEST.json'),controller=pin(ROOT/'scripts/rng_seeded_decks_finish_20261025.py'),dependencies='Retained Python3.12/Clang/MSVC/Windows and frozen local assets; no installs or downloads.',regenerate='python -X utf8 scripts/rng_seeded_decks_finish_20261025.py init; then run; then collect; then manifest. Use a new output directory and fresh explicit owner authorization; never overwrite historical receipts. Timing and approval observations are contemporaneous records.'))

if __name__=='__main__':main()
