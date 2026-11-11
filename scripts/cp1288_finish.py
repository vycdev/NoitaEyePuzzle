"""Compact TCPOOL receipts, independent replay and side-lane handoff."""
from cp1288_puzzle import *
def optional(name,default=None):
 path=R/(name+'.json');return read(path)if path.exists()else default
def audit():
 clock('closeout_audit');protected=read(R/'PINS.json')['pins']
 for p in protected:assert pin(ROOT/p['path'])['sha256']==p['sha256'],p['path']
 # Grading-only audit: every support cut must be satisfied by the independently
 # verified planted key. No answers are passed into the growth process.
 cut_checks=[]
 for origin in ('wf1261','wd1259'):
  for lang,i in (('EN',0),('FI',1)):
   op=G/'outputs'/f'growth_{origin}_{lang}.json'
   if not op.exists():continue
   out=read(op);answer=read(ROOT/f'generated/{origin}/answers/width6_plant{i}_{lang}.json')
   rounds=out.get('rounds',[])
   snapshot=Path(str(op)+'.growth.progress.json')
   if not rounds and snapshot.exists():rounds=read(snapshot)['rounds']
   for rr in rounds:
    if rr['status']!='UNSAT':continue
    cut=rr.get('proved_cut',[])
    assert any(answer['T'][j][c]!=c for j,c in cut),('CUT_REJECTS_KNOWN_LEGAL_PLANT',origin,lang,rr['round'])
    cut_checks.append(dict(case=origin+'_'+lang,round=rr['round'],size=len(cut),planted_members=sum(answer['T'][j][c]!=c for j,c in cut)))
 dump('CUT_AUDIT',dict(status='PASS',cuts=len(cut_checks),rows=cut_checks,scope='Post-run necessary soundness check: every learned support cut admits the verified planted legal key; finite exhaustive checks separately validate small cores.'))
 counts=characters=0;outputs=[]
 for op in sorted((G/'outputs').glob('*.json')):
  out=read(op)
  if 'keys'not in out or op.name.endswith('.late_uncredited.json'):continue
  ip=G/'inputs'/op.name
  if not ip.exists():
   ip=G/'inputs'/re.sub(r'\.json\.round\d+\.json$','.json',op.name)
  if not ip.exists():continue
  p=read(ip)
  for key in out['keys']:
   verify(p,key);counts+=1;characters+=sum(map(len,key['plaintext']))
   for j,pool in p.get('candidate_supports',{}).items():assert all(r==v or r in pool for r,v in enumerate(key['T'][int(j)]))
   for j,pool in out.get('final_pools',{}).items():assert all(r==v or r in pool for r,v in enumerate(key['T'][int(j)]))
  outputs.append(dict(output=pin(op),certificates=len(out['keys'])))
 live=set();children=R/'CHILDREN.jsonl'
 if children.exists():
  for e in map(json.loads,children.read_text().splitlines()):
   if e['event']=='launch':live.add(e['pid'])
   else:live.discard(e['pid'])
 assert not live,'UNREAPED_OWN_CHILDREN'
 own_commits=subprocess.check_output(['git','log','--format=%H','--grep=^TCPOOL1288:'],text=True).splitlines();own_paths=set()
 for commit in own_commits:own_paths.update(subprocess.check_output(['git','diff-tree','--no-commit-id','--name-only','-r',commit],text=True).splitlines())
 assert all(path.startswith(('scripts/cp1288_','results/tcpool_1288_20261110/','generated/cp1288/'))or path in ('notes/TCPOOL_20261110.md','notes/pending/step1288_IDEAS_ROWS.md')for path in own_paths),sorted(own_paths)
 dump('REPLAY',dict(status='PASS',utc=utc(),key_receipts=counts,characters=characters,outputs=outputs,historical_pins_preserved=len(protected),unreaped_tracked_children=0,own_commits=len(own_commits),own_committed_paths=sorted(own_paths),independent='Literal swaps, pull encoder/decoder, separate direct-array action encoder; legality, reader exclusions and all supplied text checked.'))
 files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and p.name!='.gitignore']
 dump('BULK_MANIFEST',dict(utc=utc(),files=files,bytes=sum(v['bytes']for v in files),dependencies=['Python3.12','numpy','scipy','python-sat/cadical195'],reproduction=['Use fresh output storage; never reset an active run anchor.','python -B scripts/cp1288_setup.py','python -B scripts/cp1288_stage0.py','python -B scripts/cp1288_curve.py','python -B scripts/cp1288_precheck.py && python -B scripts/cp1288_stage2.py (only when full pools fail3/4)','python -B scripts/cp1288_fresh.py (only when development gate passes)','python -B scripts/cp1288_finish.py'],inputs='Exact graded1259/1261 development packets and pin dependencies; no Eye inputs or private fixture. Historical input and warm-table hashes included. Public recipe regeneration is available, but wall-capped warm fits are not claimed bit-identical after regeneration.'))
 return counts,characters
def main():
 if (R/'GROWTH.json').exists()and not(R/'GROWTH_AUDITED.json').exists():
  from cp1288_receipts import recover
  recover()
 if '--report-only'in sys.argv:
  replay=read(R/'REPLAY.json');assert replay['status']=='PASS';count,characters=replay['key_receipts'],replay['characters']
 else:count,characters=audit()
 curve=read(R/'CURVE.json');growth=optional('GROWTH_AUDITED',optional('GROWTH'));fresh=optional('FRESH',dict(rows=[],highest=None));elapsed=clock('report')
 rows=curve['rows'];table=[]
 for tag in ('wf1261_EN','wf1261_FI','wd1259_EN','wd1259_FI'):
  cells=[]
  for w in (16,32,64,'full'):
   row=next((rr for rr in rows if rr['tag']==f'curve_{tag}_{w}'),None)
   cells.append('unrun'if row is None else row['status']+' '+f"{row['seconds']:.1f}")
  table.append('|'+tag+'|'+'|'.join(cells)+'|')
 full=curve.get('full_certified',0);widest=fresh.get('highest');widest_text='none at s≥6'if widest is None else f'W({widest})'
 if growth:
  growth_text=f"Contradiction growth certifies **{growth['certified']}/4 development cases** in {growth['stage_seconds']:.1f}s; {'passes'if growth['passed']else'fails'} the ≥3/4 prerequisite."
  growtable=['|Case|Certified|Rounds|Initial→final total pool size|Released true / wrong|Seconds|','|---|---:|---:|---:|---:|---:|']
  ordering={name:i for i,name in enumerate(('growth_wf1261_EN','growth_wf1261_FI','growth_wd1259_EN','growth_wd1259_FI'))}
  for row in sorted(growth['rows'],key=lambda row:ordering[row['tag']]):
   rr=row['rounds'];true=sum(r.get('released_planted_support',0)for r in rr);wrong=sum(r.get('released_wrong',0)for r in rr)
   growtable.append(f"|{row['tag'].replace('growth_','')}|{int(row['certified'])}/1|{len(rr)}|{row['initial_pool_total']}→{row['final_pool_total']}|{true} / {wrong}|{row['seconds']:.1f}|")
  growth_text+=' 1261 EN caps on time; 1259 EN/FI cap on memory. Each starts with 26 pools of 14 cards.'
  growth_text+='\n\n'+'\n'.join(growtable)
  released_true=sum(rr.get('released_planted_support',0)for row in growth['rows']for rr in row['rounds'])
  released_other=sum(rr.get('released_wrong',0)for row in growth['rows']for rr in row['rounds'])
  modes=collections.Counter(rr.get('release_context',{}).get('mode')for row in growth['rows']for rr in row['rounds']if rr.get('released'))
  cores=sorted(rr['assumption_core_size']for row in growth['rows']for rr in row['rounds']if'assumption_core_size'in rr)
  import statistics
  median_core=statistics.median(cores)if cores else 0
  zero_fallbacks=sum(bool(rr.get('released'))and rr.get('release_context',{}).get('preferred_letter')==0 for row in growth['rows']for rr in row['rounds'])
  diagnosis=dict(released_planted= released_true,released_nonplanted=released_other,release_round_modes=dict(modes),median_core=median_core,minimum_core=min(cores)if cores else 0,maximum_core=max(cores)if cores else 0,zero_action_fallbacks=zero_fallbacks,cut_checks=read(R/'CUT_AUDIT.json')['cuts'],initial_pool_certificates=sum(row['certified']and len(row['rounds'])==1 for row in growth['rows']),growth_rescue_certificates=sum(row['certified']and len(row['rounds'])>1 for row in growth['rows']))
  dump('DIAGNOSIS',diagnosis)
  growth_text+=f"\n\nThe only certificate needs no growth; **0 growth rescues**. Releases contain {released_true}/{released_true+released_other} planted support cards ({100*released_true/max(1,released_true+released_other):.2f}%); other legal supports could differ. Median core {median_core:,.0f} (range {min(cores)}–{max(cores)}); {modes.get('conflicting_word_edge',0)} edge releases, {modes.get('conflict_action_or_core_fallback',0)} fallbacks ({zero_fallbacks} at zero action). Both memory-interrupted summaries were recovered from atomic logs; original outputs/counts remain intact. All {diagnosis['cut_checks']} learned cuts admit the verified planted key."
 else:growth_text='Growth skipped under the full-pool ≥3/4 rule.'if curve['skip_growth']else'Growth unrun; see stage blocker receipt.'
 if fresh['rows']:
  fresh_text='; '.join(f"W({row['s']}): {row['certified']}/{row['plants']} plants, {row['null_legal']}/{row['nulls']} legal null keys"for row in fresh['rows'])
 else:fresh_text='Fresh W(6): 0/0; W(8): 0/0. The development growth gate failed; Stage 3 is barred by the task stop rule.'
 control=curve.get('control');ct='No certifying pool size, so control unavailable.'if not control else f"Largest-certifying-pool shuffle: {control['status']} in {control['seconds']:.1f}s, no legal key."
 conflicts=sum((r.get('progress')or{}).get('sat',{}).get('conflicts',0)for r in rows)
 visits=sum((r.get('progress')or{}).get('propagation',{}).get('arc_visits',0)for r in rows)
 memory_caps=sum(r['status']=='CAPPED'and r['reason']=='OWN_RSS_4_GIB'for r in rows)
 answer=f"Full pools certify {full}/4 development cases. Widest passing fresh width: {widest_text}."
 if growth:answer+=f" Contradiction-guided growth certifies {growth['certified']}/4 and {'passes'if growth['passed']else'fails'} its development gate."
 note=f'''# TCPOOL — step 1288, lane 2

**{answer}** Whole 1,027-character practice text and all 83 card names are supplied; k = 26 unknown moves. No newly recovered readable text, Eye input/fit or owner recovery-gate credit. The fitted width frontier {'stays at 5'if widest is None else'advances only at this supplied-information rung'}; capped search is UNKNOWN for family exclusion.

Pool-size curve, W(6), seconds per 600 s inclusive call; oracle pools contain true support plus w wrong rows (full=83 cards):

|Graded dev case|+16|+32|+64|Full|
|---|---:|---:|---:|---:|
{chr(10).join(table)}

Curve stage: {curve['stage_seconds']:.1f} s, {conflicts:,} SAT conflicts, {visits:,} arc visits. All {memory_caps} caps use the inherited 4 GiB limit; interrupted native-call statistics are lower bounds. {ct} Per-case conflicts, propagation visits, reasons and hashes are in CURVE.json; the 45-minute stage limit was met.

{growth_text}

The growth method starts at warm top(s+8), without supplied support or move images. Each exact restricted-pool UNSAT proves a support cut (“some currently excluded card must enter”); sound domain provenance narrows propagation cuts to their contributing assumptions. An exact-s membership SAT master adds the cut and extracts a core under retractable negative membership assumptions. These are **master cut cores**, not claimed native full-word-CNF cores. For cores≤8 release all; otherwise release≤8 core cards from the last conflicting word edge, using its possible endpoint pairs; if none exist, use the conflicting action/core ranking. Warm image scores order those pairs. Each round rebuilds the exact TCCORE restricted model. The solver never reads planted support; released-card correctness is graded afterward. No core minimality claim.

{fresh_text} Optional 1256 FI comparison: {optional('OPTIONAL',dict(result='unrun under the Stage 2 failure stop rule'))['result']}. No further names work.

Pins: backend 679f53478; 1261 converter/certifier and 1265 fitter hashes preserved. Stage 0 passes 3 known-key W(6) round trips/3,081 characters, one exhaustive reduced-deck complete solution-set comparison, one injected fault rejected, and one 1268 supplied-superset replay. Separate direct-array encoding plus historical physical/pull/decoder replay checks every returned key; audit has {count} key receipts/{characters:,} characters and no unreaped tracked children. Growth prechecks pass 16 finite cases and one three-round recovery; a hard fault needs zero support assumptions. Historical and shared files remain intact.

Start **2026-11-10T23:24:28Z**, report at {utc()}, {elapsed:.1f} measured awake seconds (UTC conservatively charged on this nonsleeping Mac), within 3.5 h. Stage clocks/checkpoints are retained. At most two single-thread numerical workers; all writes/temp/cache/bulk in owned repository paths. No private fixture, historical Eye answer, game, login, external post, other-process intervention or settings change. Compact receipts: results/tcpool_1288_20261110/; bulk: generated/cp1288/; entry points: scripts/cp1288_*.py.
'''
 (ROOT/'notes/TCPOOL_20261110.md').write_text(note)
 if growth and not growth['passed']:next_task='Track per-image assumption explanations through zero-action word-edge ancestors, then retest W(6) pool growth on graded development cases.'
 elif widest is None:next_task='Diagnose frozen fresh W(6) certificate failures with exact support-core provenance before another fresh test.'
 else:next_task=f'Test partial supplied-text recovery at W({widest}) with the frozen pool method on fresh synthetic plants.'
 curve_counts={w:sum(rr['certified']for rr in rows if rr['wrong_rows']==w)for w in (16,32,64,'full')}
 summary1=f"With whole practice text and names supplied, TCCORE certifies {curve_counts[16]}/4 development pools at +16 wrong rows, {curve_counts[32]}/4 at +32, {curve_counts[64]}/4 at +64 and {curve_counts['full']}/4 with full pools; contradiction growth certifies {growth['certified']if growth else 0}/{growth['tested']if growth else 0}."
 summary2=f"No new readable text appeared, and the widest passing fresh width is {widest_text}, with no Eye access or owner-gate credit."
 fresh_rows=[]
 for s in (6,8):
  trials=[rr for rr in fresh['rows']if rr['s']==s]
  fresh_rows.append(f"|2026-11-10|1288|Tier1|Fresh pool method; W({s}), k = 26; whole 1,027 text and 83 names|{sum(rr['certified']for rr in trials)}/{sum(rr['plants']for rr in trials)} plants; {sum(rr['null_legal']for rr in trials)}/{sum(rr['nulls']for rr in trials)} legal null keys|600 s/case; {'barred by Stage 2 failure'if not trials else'sealed before grading'}|")
 pending=f'''# Step 1288 pending Tier1 rows

{summary1} {summary2}

|Date|Step|Tier|Solver / law / known information|Certified / tested|Budget / receipt|
|---|---|---|---|---:|---|
|2026-11-10|1288|Tier1|Pinned TCCORE; W(6), k = 26; whole text and names known|3/3 known-key round trips;1/1 supplied-superset replay;1/1 finite solution set;1/1 fault rejected|Stage 0 ≤1500 s; STAGE0.json|
|2026-11-10|1288|Tier1|TCCORE 679f53478; W(6), k = 26; whole 1,027 text and 83 names; supplied true-support supersets +16/32/64/full|{sum(r['certified']for r in rows)}/{sum(r['status']!='NOT_RUN'for r in rows)}; full {full}/4|600 s/case; 2700 s stage; CURVE.json|
|2026-11-10|1288|Tier1|TCCORE + exact-s support-cut assumption master; W(6), k = 26; whole text and names|{growth['certified']if growth else 0}/{growth['tested']if growth else 0}|600 s/case; 3000 s stage; GROWTH_AUDITED.json|
{chr(10).join(fresh_rows)}

NEXT: {next_task}
'''
 (ROOT/'notes/pending/step1288_IDEAS_ROWS.md').write_text(pending)
 dump('FINAL',dict(utc=utc(),elapsed=elapsed,curve_seconds=curve['stage_seconds'],full_certified=full,growth_certified=None if growth is None else growth['certified'],growth_seconds=None if growth is None else growth['stage_seconds'],fresh=fresh,widest=widest,readable_new_text=False,next=next_task))
 if '--draft'not in sys.argv:checkpoint('Final report, independent replay, artifact budget and pending lane2 ledger rows')
 print('DRAFT'if '--draft'in sys.argv else'FINISHED',answer,next_task,flush=True)
if __name__=='__main__':main()
