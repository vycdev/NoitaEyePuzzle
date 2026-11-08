"""Compact receipts, lane1 handoff and final authorized request publication."""
from m105_1200_models import *
def replay_outputs():
 rows=[]
 for design in read(R/'CONTROLS1200.json')['passing']:
  tag='fullkey_hidden_'+design;ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json'
  if not ip.exists():continue
  spec=read(ip);o=read(op);valid(o,spec['config'],spec['ct']);rows.append(dict(tag=tag,characters=sum(map(len,o['plaintext'])),independent_reencryption=True))
 pilot=read(R/'PILOT1200.json')if(R/'PILOT1200.json').exists()else dict(rows=[],powered=[],unpiloted=read(R/'PILOT_FREEZE1200.json')['order'])
 for r in pilot['rows']:
  for i in range(2):
   tag=f'pilot_{r["name"]}_{i}';sp=G/f'outputs/{tag}.seal.json'
   if not sp.exists():continue
   seal=read(sp);assert seal['sealed_before_answers']
   if seal['output']and seal['resource']['reason']=='EXIT':
    o=read(G/f'outputs/{tag}.json')
    if o['status']=='SAT':
     spec=read(G/f'inputs/{tag}.json');valid(o,spec['config'],spec['ct']);selected=G/f'outputs/selected_{tag}.json'
     if selected.exists():valid(read(selected),spec['config'],spec['ct'])
     rows.append(dict(tag=tag,characters=sum(map(len,o['plaintext'])),independent_raw_reencryption=True,selected_replayed=selected.exists()))
 dump('REPLAY1200',dict(status='PASS',rows=rows,characters=sum(r['characters']for r in rows),Eye_bytes_opened=False));return pilot
def report():
 clock('final_report');pilot=replay_outputs();ad=read(R/'ADMISSION1200.json');ctl=read(R/'CONTROLS1200.json');job=read(R/'JOB_CLOSE1200.json');test=read(R/'JOB_TEST1200.json');fix=read(R/'SUPERVISOR_FIX1200.json')
 resources=[json.loads(s)for s in(R/'CHILDREN1200.jsonl').read_text().splitlines()];native=[r for r in resources if Path(r['command'][0]).name=='m105_1200_solver']
 audit=dict(children=len(resources),all_reaped=all(r['reaped']for r in resources),monitor_faults=sum(r['monitor_faults']for r in resources),peak_all_bytes=max(r['peak_rss_bytes']for r in resources),peak_native_bytes=max(r['peak_rss_bytes']for r in native),peak_native_threads=max(r['peak_threads']for r in native),scientific_workers=1,library_threads=1,longjob_workers=2,Eye_bytes_opened=False)
 dump('RESOURCES1200',audit)
 rows=['|Design|Status|EN correct /1027 (seconds)|FI correct /1027 (seconds)|','|---|---|---:|---:|']
 for name in ctl['passing']:
  r=next((r for r in pilot['rows']if r['name']==name),None)
  if r and r.get('complete'):cells=[str(g['correct'])+' ('+str(round(g.get('seconds')or 0,3))+')'for g in r['grades']];rows.append('|'+name+'|'+r['status']+'|'+'|'.join(cells)+'|')
  elif r:rows.append('|'+name+'|PARTIAL_SEALED; remaining pilot in job|Not graded|—|')
  else:rows.append('|'+name+'|UNPILOTED; job first phase|—|—|')
 table=['|Proposal|New axis|Paid bits|Counting cells|K50 cells /7|Retained|','|---|---|---:|---:|---:|---|']
 for v in ad['verdicts']:table.append(f'|{v["name"]}|{v["new"]}|{v["paid_bits"]:.3f}|{v["counting_horizon"]:.3f}|{v["containing50"]}|{v["name"]in ad["admitted"]}|')
 note=f'''# MARATHON105 — step1200, lane3

Start **2026-11-08T12:45:32Z**; hard stop **2026-11-08T16:45:32Z**. Report checkpoint **{utc()}**. UTC elapsed is charged as awake on the owner-declared nonsleeping Mac. Scientific solver calls use one worker, one library thread and a6GiB direct-child libproc cap. No Eye input bytes are opened or hashed, and no Eye decode runs in this step. The targetK50 was already published.

The failed Kalevala retry has **1,417,970/4,599,000 durable calls complete,3,181,030 remaining**, including20,458 in-range baseline calls and1,397,512 production calls. **1,337 EYE_EMPTY shards,0caps,0keys**. Null0 covers all438,000 real ranks; null1 covers231,846, leaving206,154. Null2/null3/parent each retain1,792 prior completed real ranks. Failure is null1/shard462, `OWN_CHILD_MONITOR_FAULT errno=3`; one complete EMPTY attempt is additionally adoptable, one attempt lacks its final summary. Resume support is established from the original driver, shard summaries and partial-shard output hashes; full finished-call hashes are deferred to the original `load_or_adopt` checks. The initial unnecessary million-file rehash was stopped. No legacy job is resumed here. [Closeout](../results/marathon105_1200_20261108/JOB_CLOSE1200.json).

The supervisor tests **200 child exits,200 confirmed ESRCH exits,0faults**, all reaped. The final test executes the actual production `run` loop: release a pipe-blocked owned child after the pre-read WNOHANG, exit between two task-info reads, then confirm ESRCH through wait4. This strengthens the initial200 manual probe checks. The same direct-child monitor supplies every solver/watchdog cap; there is no ps/top, unrelated PID inspection, power/event-log access or persistent setting change. [Supervisor](../results/marathon105_1200_20261108/SUPERVISOR_FIX1200.json).

The six unused-in-Marathons100–104 personas are fission-track thermochronology counter, harpsichord jack regulator, Labanotation dance archivist, lace pillow pin setter, dry-stone arch surveyor and peatland testate-amoeba census technician. They are perspectives of one executor, with no subagents. Exact and broad rg checks against the five prior notes, IDEAS and research map are retained. Credit **6 scoped new fixed-class-sharing axes and6 detent/reset extensions**, not12 broad inventions. The metadata-only conservative novelty review preserves the initial wording and does not change bands, ranks or selection. [Personas/checks](../results/marathon105_1200_20261108/PERSONAS1200.json).

The encoder is the1186 AF/Prouhet host with a fixed predecessor-class map and an unknown tau value constant on each class. Phase is `(base+steps[tau[previous letter]]) modP`, offset0 at body BOS and declared public reset cells. Base is t before49, then t−ALIGN[body]+offset[body]; no state crosses a body boundary. Public rank, affine site, post49 body chart and arbitrary shared83-glyph naming are unchanged. The exact class maps, detents and reset cells are in [DESIGNS1200](../results/marathon105_1200_20261108/DESIGNS1200.json). Paid tuple counts include83!, inherited AF choices and group_count*log2(step_count); counting horizons are first-moment diagnostics, not identifiability proofs.

Four fresh panel books, A27, the copied1197 continuous/segmented generators and200 paired draws per cell yield **7 populated cells/1empty continuous cell**. T0 misses50 in7/7 populated cells; **10/12 designs pass** the half-cell empirical1–99% band rule. There are1,400 packets per design and16,800 design encryptions, plus pairedT0. The half-cell rule, rank formula and retention cap were prospective. Cheapness is paid bits; plausibility is closeness of the panel median to50. Retaining4 keeps the serial worst case under40h, before the job's allowed two-worker batching. Band containment is descriptive, prior-dependent admission, not independent cipher evidence.

{chr(10).join(table)}

All48 full-size independent encoder/replay plants pass. Complete reduced fixed-host key-table comparisons differ from M1-3/M1-6; an additional actual reduced ciphertext for each design has a legal candidate key and empty comparator key sets, allowing every active-letter plaintext. This rules out mere active-letter renaming in that reduced framing; it is not a universal host-gauge theorem. No M1-3/M1-6 R pilot or Eye fit is run. [Separating puzzles](../results/marathon105_1200_20261108/NONRENAMING1200.json).

All4 retained designs pass **48 complete reduced key-set comparisons**, **24 full-key/known-plaintext corruption mutants**, and **4 key-only decodes at1,027/1,027 with all plaintext hidden**. The initial supplied-key positives also passed the plaintext; they are preserved as weaker controls and replaced by the key-only checks after the first exposed pilot pair, before job freeze. No solver repair or gate regrade is involved. Separate12-case-per-design fixed-naming symmetry audits cross49 in6cases and classify every admitted key as identity/reflection (96keys total); no other class appears there. Those audits are finite, not a global uniqueness theorem. [Controls](../results/marathon105_1200_20261108/CONTROLS1200.json).

S1200 chooses the maximum English/Finnish add-one character4gram mean score, using calibration books disjoint from every panel, pilot and gate book. It considers identity and the exact power1 reflection only when the reflected tau remains legal for the fixed classes and reencryption passes. Ties keep identity; no language enters R. Every raw pilot output is sealed before either answer in its pair is graded. Returned and selected keys receive independent scalar physical reencryption. [Selector](../results/marathon105_1200_20261108/SELECTOR1200.json).

{chr(10).join(rows)}

POWERED count **{len(pilot['powered'])}**; unpiloted **{', '.join(pilot['unpiloted'])or'none'}**. Every pilot cap is1,800s; caps remain UNKNOWN for family exclusion and earn no owner-gate credit. [Pilots](../results/marathon105_1200_20261108/PILOT1200.json).

The **m1family_1200**,44h,2-worker request uses frozen order **{', '.join(ctl['passing'])}**. It consumes in-step sealed pilot results without repeating them, pilots remaining designs first, then gates only POWERED designs on4fresh plants (2EN/2FI,new books) and4matched first49/histogram nulls at equal1,800s caps. All8 outputs seal before answers. At least3/4 plants need98% plus legal residual equivalence and exact all-body reencryption; nulls must return no full legal plaintext at all, a stronger bar than no readable text; A27v3 is report-only. Any SAT null fails. A capped null with no plaintext is reported separately from UNSAT. Only PASS authorizes one3,600s Eye R call plus4equal-cap structural parents preserving all9first49, histograms, forks and detected isomorph blocks. A27v3 SHA cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69 is report-only on actual outputs. No Eye key fit occurs in this step. [Freeze](../results/marathon105_1200_20261108/FREEZE1200.json).

The actual start/checkpoint/SIGTERM/SIGKILL/resume/idempotent-restart test completes **15stand-in calls/15launches,0Eye imports**, preserves completed seals and reaps every native child. An audit hook forbids real Eye opens. Independent watchdogs retain interrupted calls across a controller kill; missing receipts charge the original capped attempt without refitting. PROGRESS writes every30s during active calls, and every call/phase seals durably. DFS internals are not serialized. [Job test](../results/marathon105_1200_20261108/JOB_TEST1200.json).

The request copy is [REQUEST1200](../results/marathon105_1200_20261108/REQUEST1200.json); the ignored scheduler REQUEST is written after the final code/results checkpoint is pushed, so the copied job includes all absorbing-tail pilot receipts. No fallback is needed while a design is POWERED or unpiloted. Legacy Kalevala remains closed with clean-resume support, not discarded.

Resource receipts: **{audit['children']} children, all_reaped={audit['all_reaped']}, monitor_faults={audit['monitor_faults']}**, peak native **{audit['peak_native_bytes']/2**20:.2f}MiB**, peak native threads **{audit['peak_native_threads']}**. All task/temp/cache/bulk writes are repository-local under ignored generated/m105_1200. No private fixture, historical Eye answer, other clone write, game/saves/login, global installation, contact/post, unrelated-process intervention, shared ledger/map edit or research-map build occurs. New public Gutenberg downloads use no login. Scientific outputs supply no new independent cipher SIGNAL, Tier2 promotion or in-step owner-gate credit. The pending handoff is the only ledger write.
'''
 (ROOT/'notes/MARATHON105_20261108.md').write_text(note)
 summary=f'''MARATHON105 collected the failed Kalevala job (1,417,970 durable calls,0caps/keys,3,181,030 remaining) and fixed/tested the owned-child ESRCH race over200 exits. Twelve schedules (6new class-sharing axes) gave10screen passes,4retained/control passes and{len(pilot['powered'])}POWERED exposed R pilots; the44h m1family_1200 request gates each eligible design before its single conditional Eye run, with0Eye byte access in-step.\n'''
 pending='''# Step1200 lane3 Tier1 handoff\n\n'''+summary+'''\n|Idea|Test|Outcome|\n|---|---|---|\n|MARATHON105 predecessor classes, nonuniform detents and public resets|12literal models,48encoder replays,7populated A27 cells*200paired draws, T0 control and concrete reduced key-set separations|10screen passes; frozen top4 LETTER049, EDGE49_10, MIRROR9, KEYROW12. Six scoped new class-sharing axes, six extensions; no independent cipher SIGNAL.|\n|Exact class-memory R controls and selector|48complete reduced key-set comparisons,24corruption mutants,4key-only1027/1027 controls; finite identity/reflection audits; held-out EN/FI4gram selector outside search|All4 controls PASS. Original supplied-plaintext positives strengthened before job freeze; caps are UNKNOWN, not model exclusions.|\n|MARATHON105 exposed R pilot and gated long job|Equal1800s EN/FI pilot calls; future fresh4plants+4null owner gate; only PASS permits one3600s Eye plus4structural parents|See PILOT1200 and FREEZE1200. No Eye read/hash/fit or fresh owner-gate credit in-step. Request m1family_1200,44h,2workers, submitted after tail receipts.|\n|Kalevala failure and own-child supervisor lifecycle|Collect1337 EYE_EMPTY shards;200 production-loop ESRCH races;15stand-in calls across SIGTERM/SIGKILL/resume|0caps/keys in completed legacy calls;0monitor faults in final race tests;1extra EMPTY attempt adoptable. Preserve original completed ranks and resume pins.|\n\nReport: [MARATHON105](../MARATHON105_20261108.md). Receipts: results/marathon105_1200_20261108/.\n'''
 (ROOT/'notes/pending/step1200_IDEAS_ROWS.md').write_text(pending)
 print('REPORT',len(pilot['powered']),'POWERED',audit,flush=True)
def submit():
 assert read(R/'JOB_TEST1200.json')['status']=='PASS';assert read(R/'CONTROLS1200.json')['passing']
 p=read(R/'PILOT1200.json');assert p['powered']or p['unpiloted'],'Fallback required; no eligible design remains'
 req=read(R/'REQUEST1200.json');req={k:req[k]for k in ['name','step','command','max_hours','workers','purpose']};assert read(R/'FREEZE1200.json')['order']==read(R/'CONTROLS1200.json')['passing']
 target=ROOT/'results/longjob/generated/REQUEST.json';target.parent.mkdir(parents=True,exist_ok=True)
 if target.exists()and read(target)!=req:write(G/'outputs/PREVIOUS_REQUEST1200.json',read(target))
 write(target,req);assert read(target)==req
 write(G/'REQUEST_WRITTEN1200.json',dict(utc=utc(),request=pin(target),commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()));print(json.dumps(req),flush=True)
if __name__=='__main__':{'report':report,'submit':submit}[sys.argv[1]]()
