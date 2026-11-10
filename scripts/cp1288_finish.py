"""Compact TCPOOL receipts, independent replay and side-lane handoff."""
from cp1288_puzzle import *
def optional(name,default=None):
 path=R/(name+'.json');return read(path)if path.exists()else default
def audit():
 clock('closeout_audit');protected=read(R/'PINS.json')['pins']
 for p in protected:assert pin(ROOT/p['path'])['sha256']==p['sha256'],p['path']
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
  outputs.append(dict(output=pin(op),certificates=len(out['keys'])))
 live=set();children=R/'CHILDREN.jsonl'
 if children.exists():
  for e in map(json.loads,children.read_text().splitlines()):
   if e['event']=='launch':live.add(e['pid'])
   else:live.discard(e['pid'])
 assert not live,'UNREAPED_OWN_CHILDREN'
 dump('REPLAY',dict(status='PASS',utc=utc(),key_receipts=counts,characters=characters,outputs=outputs,historical_pins_preserved=len(protected),unreaped_tracked_children=0,independent='Literal swaps, pull encoder/decoder, separate direct-array action encoder; legality, reader exclusions and all supplied text checked.'))
 files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and p.name!='.gitignore']
 dump('BULK_MANIFEST',dict(utc=utc(),files=files,bytes=sum(v['bytes']for v in files),dependencies=['Python3.12','numpy','scipy','python-sat/cadical195'],reproduction=['Use fresh output storage; never reset an active run anchor.','python -B scripts/cp1288_setup.py','python -B scripts/cp1288_stage0.py','python -B scripts/cp1288_curve.py','python -B scripts/cp1288_precheck.py && python -B scripts/cp1288_stage2.py (only when full pools fail3/4)','python -B scripts/cp1288_fresh.py (only when development gate passes)','python -B scripts/cp1288_finish.py'],inputs='Exact graded1259/1261 development packets and pin dependencies; no Eye inputs or private fixture. Historical input and warm-table hashes included. Public recipe regeneration is available, but wall-capped warm fits are not claimed bit-identical after regeneration.'))
 return counts,characters
def main():
 count,characters=audit();curve=read(R/'CURVE.json');growth=optional('GROWTH');fresh=optional('FRESH',dict(rows=[],highest=None));elapsed=clock('report')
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
  growtable=['|Case|Certified|Rounds|Initial→final pooled cards|Released true / wrong|Seconds|','|---|---:|---:|---:|---:|---:|']
  for row in growth['rows']:
   rr=row['rounds'];true=sum(r.get('released_planted_support',0)for r in rr);wrong=sum(r.get('released_wrong',0)for r in rr)
   growtable.append(f"|{row['tag'].replace('growth_','')}|{int(row['certified'])}/1|{len(rr)}|{row['initial_pool_total']}→{row['final_pool_total']}|{true} / {wrong}|{row['seconds']:.1f}|")
  growth_text+='\n\n'+'\n'.join(growtable)
 else:growth_text='Growth skipped under the full-pool ≥3/4 rule.'if curve['skip_growth']else'Growth unrun; see stage blocker receipt.'
 if fresh['rows']:
  fresh_text='; '.join(f"W({row['s']}): {row['certified']}/{row['plants']} plants, {row['null_legal']}/{row['nulls']} legal null keys"for row in fresh['rows'])
 else:fresh_text='Fresh W(6): 0/0; W(8): 0/0. The development growth gate failed; Stage3 is barred by the task stop rule.'
 control=curve.get('control');ct='No certifying pool size, so control unavailable.'if not control else f"Largest-certifying-pool shuffle: {control['status']} in {control['seconds']:.1f}s, no legal key."
 conflicts=sum((r.get('progress')or{}).get('sat',{}).get('conflicts',0)for r in rows)
 visits=sum((r.get('progress')or{}).get('propagation',{}).get('arc_visits',0)for r in rows)
 answer=f"Full pools certify {full}/4 development cases. Widest passing fresh width: {widest_text}."
 if growth:answer+=f" Contradiction-guided growth certifies {growth['certified']}/4 and {'passes'if growth['passed']else'fails'} its development gate."
 note=f'''# TCPOOL — step1288, lane2

**{answer}** Whole 1,027-character practice text and all83 card names are supplied; k=26 unknown moves. No newly recovered readable text, Eye input/fit or owner recovery-gate credit. The fitted width frontier {'stays at5'if widest is None else'advances only at this supplied-information rung'}; capped search is UNKNOWN for family exclusion.

Pool-size curve, W(6), seconds per600s inclusive call; oracle pools contain true support plus w wrong rows (full=83 cards):

|Graded dev case|+16|+32|+64|Full|
|---|---:|---:|---:|---:|
{chr(10).join(table)}

Curve stage: {curve['stage_seconds']:.1f}s, {conflicts:,} SAT conflicts, {visits:,} arc visits (interrupted native-call statistics are lower bounds). {ct} Per-case variables, conflicts, propagation visits, cap reasons and pool hashes are retained in CURVE.json. The45-minute stage deadline takes precedence over the600s case cap; unrun or shortened calls are explicit.

{growth_text}

The growth method starts at warm top(s+8), without supplied support or move images. Each exact restricted-pool UNSAT proves a support cut (“some currently excluded card must enter”); sound domain provenance narrows propagation cuts to their contributing assumptions. An exact-s membership SAT master adds the cut and extracts a core under retractable negative membership assumptions. These are **master cut cores**, not claimed native full-word-CNF cores. For cores≤8 release all; otherwise release≤8 core cards from the last conflicting word edge, using its possible endpoint pairs; if none exist, use the conflicting action/core ranking. Warm image scores order those pairs. Each round rebuilds the exact TCCORE restricted model. The solver never reads planted support; released-card correctness is graded afterward. No core minimality claim.

{fresh_text} Optional1256 FI comparison: {optional('OPTIONAL',dict(result='unrun under the Stage2 failure stop rule'))['result']}. No further names work.

Pins: backend679f53478; 1261 converter/certifier and1265 fitter hashes preserved. Stage0 passes3 known-key W(6) round trips/3,081 characters, one exhaustive reduced-deck complete solution-set comparison, one injected fault rejected, and one1268 supplied-superset replay. Separate direct-array encoding plus historical physical/pull/decoder replay checks every returned key; audit has{count} key receipts/{characters:,} characters and no unreaped tracked children. Historical and shared files remain intact.

Start **2026-11-10T23:24:28Z**, report at{utc()}, {elapsed:.1f} measured awake seconds (UTC conservatively charged on this nonsleeping Mac), within3.5h. Stage clocks/checkpoints are retained. At most two single-thread numerical workers; all writes/temp/cache/bulk in owned repository paths. No private fixture, historical Eye answer, game, login, external post, other-process intervention or settings change. Compact receipts: results/tcpool_1288_20261110/; bulk: generated/cp1288/; entry points: scripts/cp1288_*.py.
'''
 (ROOT/'notes/TCPOOL_20261110.md').write_text(note)
 if growth and not growth['passed']:next_task='Add assumption-provenance tracking and incremental domain reuse to TCCORE, then retest contradiction-guided W(6) pool growth on the same graded dev cases.'
 elif widest is None:next_task='Diagnose frozen fresh W(6) certificate failures with exact support-core provenance before another fresh test.'
 else:next_task=f'Test partial supplied-text recovery at W({widest}) with the frozen pool method on fresh synthetic plants.'
 pending=f'''# Step1288 pending Tier1 rows

{answer} No new readable text appeared; these are synthetic whole-text-and-names puzzle checks, with no Eye or owner-gate credit.

|Date|Step|Tier|Solver / law / known information|Certified / tested|Budget / receipt|
|---|---|---|---|---:|---|
|2026-11-10|1288|Tier1|TCCORE679f53478; W(6), k=26; whole1027 text and83 names; supplied true-support supersets +16/32/64/full|{sum(r['certified']for r in rows)}/{sum(r['status']!='NOT_RUN'for r in rows)}; full{full}/4|600s/case;2700s stage; CURVE.json|
|2026-11-10|1288|Tier1|TCCORE + exact-s support-cut assumption master; W(6), k=26; whole text and names|{growth['certified']if growth else 0}/{growth['tested']if growth else 0}|600s/case;3000s stage; GROWTH.json|
|2026-11-10|1288|Tier1|Frozen fresh supplied-text/names width ladder, W(6)/W(8), k=26|{fresh_text}|600s/case; no recovery-gate credit|

NEXT: {next_task}
'''
 (ROOT/'notes/pending/step1288_IDEAS_ROWS.md').write_text(pending)
 dump('FINAL',dict(utc=utc(),elapsed=elapsed,curve_seconds=curve['stage_seconds'],full_certified=full,growth_certified=None if growth is None else growth['certified'],growth_seconds=None if growth is None else growth['stage_seconds'],fresh=fresh,widest=widest,readable_new_text=False,next=next_task))
 checkpoint('Final report, independent replay, artifact budget and pending lane2 ledger rows')
 print('FINISHED',answer,next_task,flush=True)
if __name__=='__main__':main()
