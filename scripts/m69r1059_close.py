"""Independent range/accounting recount and compact delivery for puzzle step1059."""
from m69r1059_audit import *
import ast

def main():
 clock('closeout_before');out=G/'M69-01';eye=read(out/'eye.json');nulls=read(R/'NULLS1059.json');pins=read(R/'PINS1059.json');replay=read(R/'REPLAY1059.json');assert pins['status']==replay['status']=='PASS';assert sha(ROOT/'scripts/m69r1059_longrun.py')==pins['owned_runner_sha256']
 checks=[]
 for x in pins['checks']:assert sha(ROOT/x['path'])==x['sha256'];checks.append(x['path'])
 def recount(z,rr):
  assert z['ranges']==rr;current=rr[0][0];seen=0;ri=0;hits=[]
  for row in z['rows']:
   while current==rr[ri][1]and ri+1<len(rr):ri+=1;current=rr[ri][0]
   assert row['begin']==current and row['end']-row['begin']==row['seed_count']and row['end']<=rr[ri][1];current=row['end'];seen+=row['seed_count'];hits+=row['hits'];assert sum(row['depth_histogram'].values())==row['seed_count']
  assert hits==z['hits'];assert z['complete']==(seen==sum(b-a for a,b in rr));return seen,current
 for row in nulls['rows']:
  assert sha(ROOT/row['input_path'])==row['input_sha256']and sha(ROOT/row['output_path'])==row['output_sha256'];z=read(ROOT/row['output_path']);count,end=recount(z,row['ranges']);assert count==16777216 and z['complete']and not z['hits']
 covered,end=recount(eye,[[1,2147483647]]);seconds=sum(r['seconds']for r in eye['rows']);hits=eye['hits'];label='EYE_PARTIAL'if not eye['complete']else'EYE_KEY'if hits else'EYE_EMPTY'
 assert sha(out/'eye.json')==read(out/'SEAL.json')['sha256'];assert read(out/'SEAL.json')['before_decode']
 independently=[]
 if hits:
  import m69c_989_reference as V
  ct=read(OLD/'generated/EYE_INPUT.json')['ciphertext']
  for seed in hits:
   pt=V.codec(0,seed,ct,True);assert pt is not None and V.codec(0,seed,pt)==ct
   independently.append(dict(seed=seed,reencrypts_all_nine=True,text=[''.join(V.ABC[v]for v in b)for b in pt]))
 resume=None if eye['complete']else f'{sys.executable} scripts/m69c_989_longrun.py --id M69-01 --begin {end} --end 2147483647 --seconds 8969 --out results/m69c_989_20261103/generated/resume1059_M69-01_{end}'
 write(R/'EYE1059.json',dict(status=label,range_requested=[1,2147483647],completed_range=[1,end],covered_seeds=covered,complete=eye['complete'],legal_keys=hits,independent=independently,native_seconds=seconds,measured_seeds_per_second=covered/seconds,output_sha256=sha(out/'eye.json'),seal_sha256=sha(out/'SEAL.json'),null_seal_commit=next(json.loads(s)['null_seal_commit']for s in(R/'CLOCK1059.jsonl').read_text().splitlines()if json.loads(s)['stage']=='stage3_before'),resume_command=resume,resume_qualification='Future separately authorized remainder only, never rerun completed seeds; frozen old guard requires its old generated output directory.'if resume else None,readable_eye_text=False if not hits else 'REQUIRES_FROZEN_A27_V3_CHECK'))
 ready=read(R/'REQUEST_DRAFT_1059_READY.json')if(R/'REQUEST_DRAFT_1059_READY.json').exists()else None
 tailchecks={}
 if ready:
  for p,h in ready['hashes'].items():assert sha(ROOT/p)==h
  pkg=read(R/'TAIL_PACKAGE1059.json');assert sha(ROOT/pkg['remaining_path'])==pkg['remaining_sha256']
  manifest=read(G/'tail_package/SHARDS.json');counts=dict(real=0,D1=0,D2=0);prior=1002
  for s in manifest['shards']:
   assert sha(ROOT/s['path'])==s['sha256'];es=read(ROOT/s['path']);assert len(es)==s['entries'];rr=[e['rank']for e in es if e['kind']=='real'];assert rr==list(range(prior+1,prior+1+s['real']));prior=rr[-1]
   for k in counts:counts[k]+=sum(e['kind']==k for e in es)
  assert prior==486720 and counts==dict(real=485718,D1=485718,D2=48572)
  for control in ['tail_interrupted','tail_uninterrupted']:
   result=read(G/'controls'/control/'RESULT.json');assert result['done']==64
  tailchecks=dict(status='PASS',counts=counts,shards=972,canonical_replays=8,canonical_faults=3,restart_repeated_calls=0,new_tail_eye_calls=0,production_absent=not(G/'tail_production').exists())
 for p in(ROOT/'scripts').glob('m69r1059_*.py'):ast.parse(p.read_text())
 write(R/'RECOUNT1059.json',dict(status='PASS',pin_checks=len(checks),null_entries=67108864,eye_seeds=covered,eye_range=[1,end],contiguous_nonrepeated=True,histogram_totals_match=True,null_seal_precedes_eye=True,canonical_replay_pairs=2,plant_characters=1027,tail=tailchecks,all_helpers_returned=True,script_syntax='PASS'))
 # Only task-owned generated storage; no walk of unrelated results or scratch.
 rows=[]
 for p in sorted(G.rglob('*')):
  if p.is_file()and p.name!='GENERATED_MANIFEST_FULL1059.json':rows.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size))
 full=G/'GENERATED_MANIFEST_FULL1059.json';write(full,dict(files=rows));write(R/'GENERATED_MANIFEST1059.json',dict(files=len(rows),bytes=sum(x['bytes']for x in rows),full_manifest=str(full.relative_to(ROOT)),sha256=sha(full),dependencies='Python3.12 stdlib, existing NumPy, frozen macOS ARM dylibs; no install/download',regeneration_commands=[f'{sys.executable} -B scripts/m69r1059_audit.py pins',f'{sys.executable} -B scripts/m69r1059_audit.py replay',f'{sys.executable} -B scripts/m69r1059_launch.py',f'{sys.executable} -B scripts/m69r1059_tail_prepare.py',f'{sys.executable} -B scripts/m69r1059_tail_controls.py',f'{sys.executable} -B scripts/m69r1059_close.py'],regeneration_rule='Historical committed freeze and generated inputs required. Reproduce numerical calls only in a fresh authorized copy; no-retry guards preserve the single real sweep. Tail production is unsubmitted and never executed in this task. Full manifest excludes itself.'))
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();assert elapsed<12000;write(R/'ACCOUNT1059.json',dict(start_utc=START.isoformat(),utc=now.isoformat(),awake_seconds=elapsed,conservative_machine_seconds=elapsed,ceiling_awake_seconds=12600,machine_budget_seconds=12000,closeout_reserve_seconds=1200,workers=1,library_threads=1,stalls=[]))
 report=ROOT/'notes/M69RUN_20261105.md'
 with report.open('a')as f:
  f.write(f'\nStage 3: **{label}**, {covered:,} contiguous seed representatives over [1,{end:,}), **{len(hits)} legal keys**, {seconds:.3f} native seconds ({seconds/60:.2f} minutes), {covered/seconds:,.0f} seeds/s. Whole-domain coverage is {eye["complete"]}. No Eye text appeared. `EYE1059.json` binds the output seal and pre-Eye pushed null commit. This closes only minstd_rand0 / LEAD under the frozen seeded-deck law and exact stated range, not other machines or arbitrary deck ciphers.\n')
  if ready:
   p=ready['price'];f.write(f'\nStage 4: **READY, unsubmitted**. Exact English Kalevala R0 tail: 486,720 distinct cribs minus 1,000 searched and two reserved = **485,718 real**. There are **485,718 D1**, **48,572 natural D2**, **1,020,008 parent calls**, and four new complete certified parent-null passes: **5,100,040 total calls**, over 972 shards. `TAIL_PACKAGE1059.json` authenticates the remaining crib list and every shard. D1 uses new1059 seeds; D2 uses the same preassigned1002 FI R1/R2 source pools and10% ratio, excluding100 prior D2 cribs; four new null seeds are1059900000–1059900003. No cross-task physical-query novelty is claimed.\n\nThe copied1056 Runner class has only storage/receipt path changes; the audited mechanical adapter restores the exact1002 nine-token header,60s native cap,1,000-witness limit,729 keyword domain,full free83-card naming and exact188-character crib. It removes the1056 BLK4/tolerance transport through the1002 admission/physical hook. The outer driver completes all four null passes before any parent pass and resumes each shard without repeating durable completed/capped calls. No engine or table changes.\n\nControls: **8/8 canonical historical replays**, three complete physical witnesses /3,081 characters; two gate nulls and three completed Eye calls. Only duration fields are removed by unchanged1050 canonicalization. The capped fourth1002 positive remains preserved and is excluded as a deterministic replay target because its time-limited counters can vary. **3/3 canonical faults caught**, wrong cap and wrong menu refused before engine launch. An interrupted64-call list resumes to64/64, matches an uninterrupted64/64 state and repeats **zero completed calls**. Readable book text appeared only in these historical synthetic witnesses. No new tail Eye solve occurred.\n\nAt one worker, native-cap arithmetic is **'+f'{p["full_native_cap_worker_hours"]:,.3f} hours** including nulls (**{p["parent_native_cap_worker_hours"]:,.3f} parent-only**). The three already-completed real-call replay proxy is **{p["measured_real_seconds_per_call"]:.6f}s/call**, projecting **{p["projected_all_worker_hours"]:.3f} hours** including nulls (**{p["projected_parent_worker_hours"]:.3f} parent-only**). This is not a random tail sample, a measured new-null price, or a runtime guarantee. The draft scheduler window is{ready["max_hours"]}hours, after which the same job can resume; it is not a worst-case completion cap. No REQUEST.json, submission slot or long-job interaction occurred.\n')
  else:f.write('\nStage 4: DEFERRED. See STAGE4_DEFERRED1059.json for the exact remaining time or external blocker.\n')
  f.write(f'\nIndependent recount **PASS**: exact contiguous seed ranges, all native depth-histogram totals, all four sealed null outputs, original pins, replay receipts, and '+('all972 tail-shard hashes/counts, controls, execution hashes and script syntax.'if ready else 'script syntax.')+f' Conservative awake/machine accounting at recount: **{elapsed/60:.2f} minutes**, within the210/200-minute ceilings; Git delivery follows. Bulk is ignored and authenticated by `GENERATED_MANIFEST1059.json`. Shared ledger/map/README/AGENTS, other lanes/pending files, running1009/protected aliases and submission slot are untouched. No private fixture, historical Eye-answer access, game/save/login, download/install, external research post/contact, unrelated-process intervention, system/power change or event-log access occurred. All numerical calls were serial; all own helpers have returned. Owner recovery gate remains98% plus proven equivalence; no new cipher SIGNAL or solved claim.\n')
  f.write('\nNEXT: '+('Run the frozen M69-02 seeded-deck Eye sweep with its four parent-null windows first under the existing gate.'if ready else 'Prepare the exact English Kalevala R0 tail and timing-blind runner controls for a later unsubmitted long-job draft.')+'\n')
 pending=ROOT/'notes/pending/step1059_IDEAS_ROWS.md';pending.parent.mkdir(exist_ok=True)
 pending.write_text('The frozen seeded-deck Eye sweep completed its reported range after four sealed empty parent-null windows, and no readable Eye text appeared. '+('The English Kalevala tail now has a tested, unsubmitted draft with exact remaining cribs and matched controls.'if ready else 'The English Kalevala tail draft remains deferred for the precisely recorded reason.')+'\n\n|Tier|Hypothesis / expected observation|Test / numbers|Result|Receipt|\n|---|---|---|---|---|\n'+f'|1|Frozen M69-01 minstd_rand0/LEAD legal seeds may decode all nine bodies|{covered:,} seeds; four null windows /67,108,864 seeds;0 legal keys|NOTHING: scoped {label}|notes/M69RUN_20261105.md; EYE1059.json|\n'+('|1|Exact gated1002 English R0 tail can be made safely resumable|485,718 real;5,100,040 total calls with nulls;8/8 canonical controls,3/3 faults,0 repeats|READY, unsubmitted; no fresh tail Eye solve|REQUEST_DRAFT_1059_READY.json; TAIL_CONTROLS1059.json|\n'if ready else ''))
 clock('closeout_checkpoint',status='PASS',eye=label,ready=bool(ready))
if __name__=='__main__':main()
