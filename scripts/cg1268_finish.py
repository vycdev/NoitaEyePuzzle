"""Owned certificate replay, preservation audit, compact report and lane2 ledger."""
from cg1268_puzzle import *
def optional(name,default=None):
 p=R/(name+'.json');return read(p)if p.exists()else default

def audit():
 clock('final_replay',True);pins=read(R/'PINS1268.json')
 for x in pins['pins']:assert pin(ROOT/x['path'])==x,x['path']
 frozen=optional('FRESH_FREEZE1268')
 if frozen:
  for x in frozen['code']+frozen['input_pins']:assert pin(ROOT/x['path'])==x,x['path']
 certificates=characters=0;outputs=[]
 for op in sorted((G/'outputs').glob('*.json')):
  if op.name.endswith(('.soft.json','.round.json','.progress.json','.late_uncredited.json')):continue
  out=read(op)
  if 'keys'not in out:continue
  ip=G/'inputs'/op.name
  if not ip.exists():ip=G/'inputs'/re.sub(r'\.json\.r\d+\.json$','.json',op.name)
  assert ip.exists(),op.name;p=read(ip)
  for key in out['keys']:
   model.verify(p,key)
   if p.get('candidate_supports'):
    for j,pool in p['candidate_supports'].items():assert all(r==v or r in pool for r,v in enumerate(key['T'][int(j)]))
   certificates+=1;characters+=sum(map(len,key['plaintext']))
  outputs.append(dict(output=pin(op),certificates=len(out['keys'])))
 live=set()
 for e in map(json.loads,(R/'CHILDREN1268.jsonl').read_text().splitlines()):
  if e['event']=='launch':live.add(e['pid'])
  else:live.discard(e['pid'])
 assert not live,'UNREAPED_OWN_CHILDREN'
 protected=['notes/IDEAS.md','README.md','AGENTS.md','data/research-map.json','research-map.html']
 own_commits=subprocess.check_output(['git','log','--format=%H','--grep=^TCCORE1268:'],text=True).splitlines();own_paths=set()
 for commit in own_commits:
  own_paths.update(subprocess.check_output(['git','diff-tree','--no-commit-id','--name-only','-r',commit],text=True).splitlines())
 assert all(path.startswith(('scripts/cg1268_','results/tccore_1268_20261110/','generated/cg1268/'))or path in ('notes/TCCORE_20261110.md','notes/pending/step1268_IDEAS_ROWS.md')for path in own_paths),sorted(own_paths)
 # Commits by other lanes can change these files during rebases. This
 # task's own commits are inspected separately by authoring paths below.
 dump('REPLAY1268',dict(utc=utc(),status='PASS',output_key_receipts=certificates,characters=characters,outputs=outputs,preserved_source_pins=len(pins['pins']),unreaped_tracked_children=0,protected_shared_files=protected,own_commit_count=len(own_commits),own_committed_paths=sorted(own_paths),scope='All own returned keys: legal W(s), readers, physical/pull encoding, decoder, crib/copies and candidate domains. No Eye input.'))
 files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and p.name!='.gitignore']
 dump('BULK_MANIFEST1268',dict(utc=utc(),files=files,bytes=sum(v['bytes']for v in files),dependencies=['Python3.12','numpy','scipy','python-sat/cadical195'],commands=['python -B scripts/cg1268_stage0.py','python -B scripts/cg1268_checks.py (after stage0 control)','python -B scripts/cg1268_diagnose.py','python -B scripts/cg1268_sources.py','python -B scripts/cg1268_source_audit.py','python -B scripts/cg1268_campaign.py freeze','python -B scripts/cg1268_campaign.py','python -B scripts/cg1268_finish.py'],reproduction='Run in fresh owned storage after reconstructing anchor.json from the recorded UTC start and a new monotonic anchor; preserve existing outputs. Prior1265/1261/1259 graded synthetic packets are exact pinned dependencies. Public source raw/body hashes and selection metadata retained.'))
 return certificates,characters

def report():
 d=read(R/'DIAGNOSIS1268.json');coverage=read(R/'POOL_COVERAGE1268.json')['rows'];ladder=optional('LADDER1268',dict(rows=[],highest_passing=None));cohort=optional('COHORT1268');final=optional('FINAL1268',{});control=read(R/'CONTROL_REPAIR1268.json');degraded=optional('DEGRADED1268');elapsed=clock('report',True)
 rows=d['rows'];n=d['certified'];highest=ladder['highest_passing'];widest='none at s≥6'if highest is None else'W('+str(highest)+')'
 answer=f'The new exact backend certifies {n}/18 supplied-superset cases (1265: 3/18). The widest fresh width passing the complete rule is {widest}.'
 if highest is None and ladder['rows']:answer+=' Exact support-uncertainty certification improves, while the fitted width frontier does not advance past 5.'
 if not ladder['rows']:answer+=' Fresh width tests are gated off because the18-case continuation rule failed.'
 table=[]
 for origin,s in [('wf1261',6),('wd1259',6),('wd1259',8)]:
  for lang in ('EN','FI'):
   rr=[next(r for r in rows if r['tag']==f'superset_diag_{origin}_s{s}_{lang}_m{m}')for m in (2,4,8)]
   table.append('|'+origin[2:]+f' W({s}) {lang}|'+ '|'.join(('SAT 'if r['certified']else r['status']+' ')+f"{r['seconds']:.1f}"for r in rr)+'|')
 pooltext='; '.join(f"{r['origin'][2:]} W({r['support']}) {r['language']}: {r['min_pool_size']} cards (r={r['min_extra']})"for r in coverage)
 widths=[];fresh_coverage=[];fresh_seconds=[]
 for row in ladder['rows']:
  name='width'+str(row['support']);g=read(R/('GRADE_'+name+'.json'));ex=[]
  fresh_seconds.append('W('+str(row['support'])+'): '+', '.join(r['tag'].replace('width'+str(row['support'])+'_','')+' '+f"{r['seconds']:.1f}s"for r in g['rows']))
  for result in g['rows']:
   if result.get('warm_pool_coverage'):
    cv=result['warm_pool_coverage'];fresh_coverage.append(f"W({row['support']}) {result['tag'].split('_')[-1]}: {cv['min_every_letter_pool']} cards for all moved rows, {cv['min_queried_moved_pool']} for queried moved rows")
  for plant in (v for v in g['rows']if v['type']=='plant'):
   ev=plant.get('support_exchanges')or{};ex.append(f"{plant['tag'].split('_')[-1]} EM{ev.get('EM_accepted',0)}/SAT{ev.get('backend_membership_exchanges',0)}")
  widths.append(f"|{row['support']}|{row['certified']}/2|{100*row['plant_accuracy']['accuracy']:.2f}%|{100*row['shuffle_accuracy']['accuracy']:.2f}%|{'PASS'if row['passed']else'FAIL'}|")
 if cohort:cohort_text=f"At W({cohort['support']}), cohort {cohort['certified']}/4 certified; {cohort['null_legal']}/2 nulls gave a legal key. Result: {'PASS'if cohort['passed']else'FAIL'}."
 else:cohort_text='Cohort not run: no width passed the complete fresh rule.'
 widthtext=''
 if widths:widthtext='\n|s|Plants certified|Plant moved-row top-1|Shuffle top-1|Complete rule|\n|---|---:|---:|---:|---|\n'+'\n'.join(widths)+'\n'
 exchanges=[]
 for row in ladder['rows']:
  g=read(R/('GRADE_width'+str(row['support'])+'.json'))
  for r in g['rows']:
   if r['type']!='plant':continue
   ev=r.get('support_exchanges')or{};exchanges.append(f"W({row['support']}) {r['tag'].split('_')[-1]}: EM{ev.get('EM_accepted',0)}, exact membership exchanges{ev.get('backend_membership_exchanges',0)}")
 stress=''
 if degraded:
  stress=' Controlled degraded W(6): '+str(degraded['certified'])+'/2 certificates; '+('passes'if degraded['passed']else'fails')+' positive-exchange requirement.'
 sum_seconds=sum(r['seconds']for r in rows);satconflicts=sum((r.get('progress')or{}).get('sat',{}).get('conflicts',0)for r in rows);arcvisits=sum((r.get('progress')or{}).get('propagation',{}).get('arc_visits',0)for r in rows)
 integration=optional('PIPELINE_INTEGRATION1268');integration_text=''
 if integration:integration_text=f" A pre-freeze old W(6) integration replay returned restricted UNSAT in {integration['seconds']:.1f}s; its 120s warm fit completed {integration['warm_iterations']} iterations versus the prior {integration['prior_warm_iterations']}. No settings were retuned in response."
 note=f'''# TCCORE — step 1268

**{answer}** Whole text and card names were supplied. No newly recovered readable passage, Eye input/fit, hidden-name result or owner-gate credit.

Design (a) was chosen before testing: one sparse SAT model with explicit exactly-s support membership, action row/column bijections, derangement and reader legality. It considers all supports in the declared pool. Sound all-word arc consistency propagates pool-restricted cyclic transitions and action facts; every remaining word edge is encoded eagerly. Warm values choose phases only, with no value/support assumptions or core swaps. The old 1265 superset backend already allowed variable support implicitly via diagonal literals, so this comparison tests the **combined sparse encoding and propagation**, not membership literals alone.

The 1265 fitter, 1261 converter/certifier and selector patch are hash-pinned. Reader-feasible initialization is applied only in task-owned copies. Checks: 10/10 full-size round trips (10,270 characters), 3/3 prior exhaustive comparisons, 2/2 old W(6) certificates, 5/5 new reduced-deck complete solution sets (including multiple-support alternatives), 2/2 faults rejected. Repaired English shuffle: {control['status']} in {control['seconds']:.1f}s inclusive (400s fit; inherited exact-stage timing {control['exact_backend_seconds']:.2f}s separately recorded).{integration_text}

|Previously graded case|+2 wrong rows|+4 wrong rows|+8 wrong rows|
|---|---:|---:|---:|
{chr(10).join(table)}

All {n} certified keys re-encrypt every message through independent physical/pull encoders and decode to the supplied text. Calls total {sum_seconds:.1f} worker-seconds; range {min(r['seconds']for r in rows):.1f}–{max(r['seconds']for r in rows):.1f}s. Exact propagation made {arcvisits:,} arc visits; SAT conflicts {satconflicts:,}. No assumption cores were used. The 12/18 diagnosis rule {'passes'if d['success']else'fails'}.

Ranked-pool completeness on the old warm tables: {pooltext}. None of r=2/4/8/16 contains every letter’s planted support. This is a distinct support-finding wall; a different legal unqueried action can still suffice.

Fresh 600s pipeline was committed before plants: unchanged 120s warm/400s support fitter and top 8/beam 64 converter, plus repaired selector and this exact backend. Candidate pools use the original warm ranking, r=2/4/8/16; remaining exact time shares .125/.20/.275/.40, with all unused time available at r=16. Complete width rule: both EN/FI plant certificates, ≥90% queried moved-row top-1 plants, ≤10% shuffles, both shuffles UNSAT/capped with no legal key. All outputs sealed before grading. Eight exact-ID public works and linked aliases were checked; source law is A27-folded, copy-projected prose, not an assertion of untouched natural passages.
{widthtext}
Fresh call seconds: {'; '.join(fresh_seconds)or'not run'}. Fresh warm coverage: {'; '.join(fresh_coverage)or'not run'}. Support exchange counts: {'; '.join(exchanges)or'fresh ladder not authorized'}.{stress} {cohort_text}

Start 2026-11-10T18:20:10Z; 3.5h measured-awake cap; report checkpoint {elapsed:.1f}s. Two single-thread workers at most; all task/temp/cache/bulk writes local under generated/cg1268. Shared ledgers and historical scientific files preserved. Capped/restricted-pool failure remains UNKNOWN for family exclusion. Compact receipts: results/tccore_1268_20261110/; code: scripts/cg1268_*.py.
'''
 (ROOT/'notes/TCCORE_20261110.md').write_text(note)
 if highest is None:next_task='Expand ranked W(6) support pools using exact contradiction explanations on fresh synthetic plants within the same 600s budget.'
 elif not cohort or not cohort['passed']:next_task=f'Diagnose support-pool completeness and exact propagation on the fresh W({highest}) cohort failures without Eye fitting.'
 else:next_task=f'Test partial supplied-text recovery at W({highest}) with this frozen support-membership certifier on fresh synthetic plants.'
 summary=f'The sparse support-membership exact backend certified {n}/18 supplied supersets versus 3/18 previously; fresh widest passing width is {widest}. Whole text and card names were supplied, with no new readable text or Eye recovery claim.'
 pending=f'''# Step1268 lane2 pending Tier1 rows

{summary}

|Date|Step|Tier|Result|Scope/receipt|
|---|---|---|---|---|
|2026-11-10|1268|Tier1|Exact supplied-superset diagnosis {n}/18 versus 3/18|W(6/8), true support+2/4/8 wrong rows;300s/call; DIAGNOSIS1268.json|
|2026-11-10|1268|Tier1|Every-letter true-support coverage needs 75–83 of 83 cards|Old 1261/1259 tables; none complete at r≤16; POOL_COVERAGE1268.json|
|2026-11-10|1268|Tier1|Fresh widest complete passing width: {widest}; {cohort_text}|Synthetic supplied whole text and names; seals and exact replay; no owner-gate credit|
|2026-11-10|1268|Tracked number|solver=sparse membership SAT+exact word AC; family=W(s), k=26; known letters=whole text 1027 plus card names; budget=600s inclusive|version=cg1268_exact.py/FRESH_FREEZE1268; diagnostic budget300s|

NEXT: {next_task}
'''
 (ROOT/'notes/pending/step1268_IDEAS_ROWS.md').write_text(pending)
 dump('CLOSEOUT1268',dict(utc=utc(),elapsed=elapsed,superset_certified=n,superset_calls=18,superset_worker_seconds=sum_seconds,widest_passing=highest,cohort=cohort,readable_new_text=False,next=next_task))
 return next_task

def main():
 assert (R/'FINAL1268.json').exists()or not read(R/'DIAGNOSIS1268.json')['proceed'],'CAMPAIGN_REQUIRED'
 count,characters=audit();next_task=report();checkpoint('Final report, certificate replay, artifact budget and pending lane2 rows')
 print('FINISHED',count,characters,next_task,flush=True)
if __name__=='__main__':main()
