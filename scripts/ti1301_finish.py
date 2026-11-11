"""Compact replay, ledger reconciliation and closeout for TCTIES1301."""
from ti1301_run import *

def literal_replay(p,key,text):
 # Separate named-card physical deck, independent of location-based decoder.
 matches=0;total=0
 for b,row in enumerate(text):
  cards=dict(enumerate(key['q']))
  for t,x in enumerate(row):
   matches+=cards[p['readers'][x]]==p['ciphertext'][b][t];total+=1
   cards={r:cards[(key['T'][x][r]+1)%p['n']]for r in range(p['n'])}
 return matches,total

def replay():
 clock('replay_before');rest=read(R/'RESTORE.json')
 for pp in rest['pins']+rest['public_bodies']:assert pin(ROOT/pp['path'])==pp
 patch=read(R/'NATIVE_PATCH.json')
 for k in ('base','derived','binary'):assert pin(ROOT/patch[k]['path'])==patch[k]
 assert read(R/'PROTOCOL.json')['source']==pin(ROOT/'scripts/ti1301_run.py')
 for lang in ('en','fi'):
  expected=next(x for x in read(OLD/'LM.json')['models']if x['language']==lang)
  assert pin(G/f'lm_{lang}.bin')['sha256']==expected['native_table']['sha256']
  for arm in ('TRUE','DETECTED'):
   groups=read(G/'ties'/f'{lang}_{arm}.json')['groups'];assert violations(read(G/'answers'/f'p29_{lang}.json')['plaintext'],groups)==0
 for pp in read(R/'PROTOCOL.json')['inputs']:assert pin(ROOT/pp['input']['path'])==pp['input']
 seals={}
 for sp in R.glob('SEAL_*.json'):
  for pp in read(sp)['outputs']:assert pin(ROOT/pp['path'])==pp;seals[Path(pp['path']).stem]=pp
 rows=[]
 for tag,pp in sorted(seals.items()):
  p=read(G/'inputs'/(tag+'.json'));ans=read(G/'answers'/(tag+'.json'));out=read(ROOT/pp['path']);assert not violations(out['plaintext'],p['ties']);assert abs(lm_score(out['plaintext'],p['language'])-out['lm'])<1e-7
  matches,total=literal_replay(p,out['key'],out['plaintext']);cert=certificate(p,out['key'],out['plaintext']);assert cert==out['certificate'];assert (matches==total)==cert
  rows.append(dict(tag=tag,characters=total,physical_emissions_matching=matches,certificate=cert,tie_violations=0,correct=sum(x==y for rr,tt in zip(ans['plaintext'],out['plaintext'])for x,y in zip(rr,tt))))
 children=[json.loads(v)for v in (R/'CHILDREN.jsonl').read_text().splitlines()];controllers=[json.loads(v)for v in (R/'CONTROLLERS.jsonl').read_text().splitlines()]
 for name,rr in [('native_helpers',children),('controllers',controllers)]:
  launches=[r['pid']for r in rr if r['event']=='launch'];reaped=[r['pid']for r in rr if r['event']=='reap'];assert sorted(launches)==sorted(reaped),(name,launches,reaped)
  assert all(r['returncode']==0 and r['reaped']for r in rr if r['event']=='reap')
 dump('REPLAY',dict(status='PASS',rows=rows,physical_characters=sum(r['characters']for r in rows),tie_violations=0,unchanged_pins=True,helpers_launched=sum(r['event']=='launch'for r in children),helpers_reaped=sum(r['event']=='reap'for r in children),controllers_reaped=sum(r['event']=='reap'for r in controllers),setup_repair='First setup omitted the owned SOURCES receipt; fixed before any graded calls. No mathematics/check failed and no historical source/output changed. Second setup and all subsequent helpers exited normally.'))
 clock('replay_checkpoint');return rows

def fold(text):
 folded=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  pp=pin(p);marker='<!-- FOLDED1301 '+str(p.relative_to(ROOT))+' '+pp['sha256']+' -->';body=p.read_text()
  def rebase(m):
   target=m[2]
   if not target.startswith('../'):return m[0]
   dest=(p.parent/target.split('#',1)[0]).resolve()
   if (ROOT/'notes'/target.split('#',1)[0]).resolve().exists():return m[0]
   if not dest.is_relative_to(ROOT):return m[0]
   return m[1]+os.path.relpath(dest,ROOT/'notes')+('#'+target.split('#',1)[1]if'#'in target else'')+m[3]
  body=re.sub(r'(\[[^\]\n]*\]\()([^\s)]+)(\))',rebase,body)
  if marker not in text:text+='\n\n'+marker+'\n'+body.rstrip()+'\n'
  folded.append(pp);p.unlink()
 dump('LEDGER_FOLD',dict(rows=folded));return text

def finish():
 clock('closeout_before');audit=replay();s0=read(R/'STAGE0.json');s1=read(R/'STAGE1.json')if(R/'STAGE1.json').exists()else None;s2=read(R/'STAGE2.json')if(R/'STAGE2.json').exists()else None;s3=read(R/'STAGE3.json')if(R/'STAGE3.json').exists()else None
 rows=[s0['positive']]+(s1['rows']if s1 else[])+(s2['rows']if s2 else[])+(s3.get('rows',[])if s3 else[])
 lowest_true={};lowest_detected={}
 for r in rows:
  if r['success']and r['arm']=='TRUE':lowest_true[r['language']]=min(lowest_true.get(r['language'],1),r['fraction'])
  if r['success']and r['arm']=='DETECTED':lowest_detected[r['language']]=min(lowest_detected.get(r['language'],1),r['fraction'])
 if s0['status']!='PASS':answer='The tied75% positive control failed, so the correctness gate stops the experiment before the pilot.'
 elif not s1['lift']:
  passed=sum(r['success']for r in s1['rows']if r['arm']=='TRUE')
  answer=('Neither TRUE arm recovers its failing practice-message case, and the required two-language lift is absent.'if not passed else'TRUE ties recover the English 50% case, but Finnish at 25% still fails the required lift.')
 else:answer='Equality ties show a development lift; the lower-known-letter and detected-tie outcomes below define its limits.'
 nxt='Test a chronological p29 search that postpones ambiguous moves while enforcing whole copy classes, starting with the same English 50% and Finnish25% synthetic controls.'
 if s1 and not s1['lift']:nxt='Derive exact p29 move constraints from repeated passages before language search, then test them on fresh synthetic known-prefix controls.'
 if s0['status']!='PASS':nxt='Diagnose the tied75% positive-control failure before running any lower-known-letter experiment.'
 table='\n'.join('|'+('control 'if r['tag']=='positive75'else'')+r['language'].upper()+' '+r['arm']+'|'+str(r['known'])+' → '+str(r['known_after_ties'])+'|'+str(r['correct'])+'/1027|'+('yes'if r['certificate']else'no')+'|'+f"{r['true_LM']:.1f} / {r['selected_LM']:.1f}"+'|'+f"{r['seconds']:.1f}"+'|'for r in rows)
 def low(d):return '; '.join(lang.upper()+': '+(str(int(d[lang]*100))+'%'if lang in d else'none')for lang in ('en','fi'))
 later='Stages 2–3 not run: the predeclared pilot lift rule failed.'if s1 and not s1['lift']else'Stage1 not run: required positive control failed.'if not s1 else'Stage2/3: see compact receipts for conditional calls and any time-limit stop.'
 readable=sum(r['certificate']and r['success']for r in rows if'NULL'not in r['arm']);novel=sum(r['certificate']and r['success']for r in rows if'NULL'not in r['arm']and r['tag']!='positive75')
 note=f'''# TCTIES — step1301, lane1

**{answer}** Readable practice text appeared in {readable} certified call(s), including the required 75% control; the English 50% pilot is also recovered exactly. Synthetic data only; no Eye ciphertext read/hash/fit, owner-gate credit or family exclusion.

|Call|Supplied → tied-fixed|Correct|All-nine certificate|True / selected LM|Seconds|
|---|---:|---:|---|---:|---:|
{table}

Counts include supplied letters. Pass requires ≥1007/1027 plus a legal key that independently re-encrypts every message exactly and satisfies every tie; that joint witness certifies all residual differences as ciphertext-equivalent. Invalid projections are not recovered text. LM is the pinned four-gram log score, higher better. {'TRUE minus SHUFFLED: EN '+str(s1['gaps']['en'])+', FI '+str(s1['gaps']['fi'])+' characters. Both cells must qualify: TRUE passes that cell or gains ≥150 over its SHUFFLED arm.'if s1 else''}

Lowest observed TRUE pass: **{low(lowest_true)}**. Lowest DETECTED pass: **{low(lowest_detected)}**. The 75% control is separate from the failing-cell pilot. {later}

**What changed.** Rebuilt the committed 1283 annealer and both LMs; retained p29/A27 narrow L1249, unknown names, key moves, temperature schedule and exact legal action rounding. Each evaluation constructs one letter per class, then uses it at every member; assertions check every proposal and final text. Supplied letters propagate to their complete classes. The unchanged ≤120s prefix smoother receives the resulting longest known prefixes, then rounded legal keys enter the tied evaluator. Physical mismatches remain penalties; only exact independent replay certifies. This is a specific key-search/class-projection implementation, not an exclusion of equality-based solvers.

TRUE uses the public selected S3 geometry: **651 classes**, zero true-answer violations, edits (6,70)/(7,83) singleton. DETECTED uses the permitted frozen random 6-window drop (seed 13011218): **{read(R/'TIES.json')['DETECTED_classes']} classes**, 12/18 windows retained. The pinned 1279 detector was executed on both synthetic ciphertexts, finding 19 EN / 13 FI windows, but its thresholds have no 29-card validation; its hits are diagnostic. The thinning fallback is supplied partial true geometry, not successful blind detection. SHUFFLED preserves the size profile, opening tree, edit exclusions and ciphertext no-doubles. Supplied cells stay fixed while other cells are permuted, matching the exact number of propagated known letters (EN 599, FI 253) without consulting missing letters. These extra fixed cells make it a conservative, conditional shuffled control.

**Correctness and limits.** All 22 original source pins, public bodies and bitwise rebuilt LMs match. The six-row 1283 development table replays from receipts only. Three native known-key round trips cover 3,081/3,081 characters; broken ties are rejected. Independent final replay checks {sum(r['characters']for r in audit):,} physical emissions and zero tie violations; all children are timed/reaped. Positive and all four pilot outputs were sealed before their batch grading; separation is procedural, not operating-system isolation. One missing owned SOURCES receipt was repaired during setup before graded calls. The artificial source projects copied prose; it is not an ordinary untouched book passage.

|Date|Step|Solver /version|Known letters needed|Budget|
|---|---|---|---|---|
|2026-11-11|1301|1283 key annealer + hard whole-class text /L1249, names unknown, **p29; TRUE/DETECTED**|TRUE {low(lowest_true)}; DETECTED {low(lowest_detected)}; no fresh frontier credit|1200s/call; 0% 1800s if reached;≤2 workers|

Start **2026-11-11T05:22:30Z**; original four-hour awake cap, UTC checkpoints per stage. Initial disk 18.62 GiB; every launch ≥6 GiB. Bulk/temp/cache: generated/ti1301; compact receipts: results/tcties_1301_20261111. Historical sources/answers, AGENTS and p83 recovery frontier preserved. No installs, game/accounts, contacts/posts, other-lane writes or system/power changes.

NEXT: {nxt}
'''
 (ROOT/'notes/TCTIES_20261111.md').write_text(note)
 dump('SUMMARY',dict(answer=answer,rows=rows,lowest_TRUE=lowest_true,lowest_DETECTED=lowest_detected,later_stages=later,readable_practice_calls=readable,new_lower_known_passes=novel,owner_gate_credit=0,next=nxt))
 dump('STAGES',dict(stage0=s0['status'],stage1='LIFT'if s1 and s1['lift']else'NO_LIFT'if s1 else'NOT_RUN_POSITIVE_FAILED',stage2='COMPLETE'if s2 else'NOT_RUN_PREREQUISITE',stage3=s3['status']if s3 else'NOT_RUN_PREREQUISITE'))
 ledger=ROOT/'notes/IDEAS.md';text=fold(ledger.read_text());summary=f'''<!-- BEGIN_DAILY_STEP1301 -->
## Daily summary — November 11, 2026, step1301

We tested whether shared beginnings and repeated passages help a small-deck program read practice messages while the names on its cards remain hidden.
The checks passed on three complete keys, and the required English control recovered {s0['positive']['correct']} of its 1,027 letters with {'an exact certificate'if s0['positive']['certificate']else'no exact certificate'}.
{('In the harder pilot, true ties recovered '+str(s1['rows'][0]['correct'])+' English and '+str(s1['rows'][2]['correct'])+' Finnish letters, compared with '+str(s1['rows'][1]['correct'])+' and '+str(s1['rows'][3]['correct'])+' for shuffled ties.')if s1 else'The required positive-control rule stopped the harder pilot.'}
The real puzzle was never read or fitted, and the task supplies no new permission to attempt it.
The next task is to turn repeated passages into exact move checks before asking the language score to guide the search.
<!-- END_DAILY_STEP1301 -->

'''
 assert '<!-- BEGIN_TCTIES1301 -->'not in text
 block=f'''\n\n<!-- BEGIN_TCTIES1301 -->
### TCTIES — step1301

|Tier|Hypothesis|Expected observation /test|Result /scope|
|---|---|---|---|
|1|Opening and repeated-passage equalities substitute for known letter names in small-deck practice messages.|p29/L1249 names unknown; TRUE vs matched SHUFFLED at EN50/FI25,1200s each; ≥98% plus exact all-nine replay, or ≥150-character gains in both cells.|{'NOTHING: no pilot lift'if s1 and not s1['lift']else'UNCLEAR: see conditional ladder'}; {'; '.join(r['language'].upper()+' '+r['arm']+' '+str(r['correct'])+'/1027 cert='+str(r['certificate'])for r in s1['rows'])if s1 else'positive failed; pilot not run'}. [Report](TCTIES_20261111.md).|
|1|Whole-class text construction preserves the puzzle equalities and a known passing rung.|3full-key controls/3081characters, every-proposal assertions, pinned LM/source replay, tied EN75positive.|{'PASS'if s0['status']=='PASS'else'FAIL'}; positive{s0['positive']['correct']}/1027, certificate={s0['positive']['certificate']}; zero tie violations. DETECTED is frozen12/18-window fallback, not calibrated29-card detection. No Eye fit/gate credit.|

|Date|Step|Solver /version|Known letters needed|Budget|
|---|---|---|---|---|
|2026-11-11|1301|1283 key annealer/hard classes; narrow L1249, **names unknown,p29,TRUE/DETECTED**|TRUE {low(lowest_true)}; DETECTED {low(lowest_detected)}; no fresh frontier credit|1200s/call; 0% 1800s conditional;≤2workers|

NEXT: {nxt}
<!-- END_TCTIES1301 -->
'''
 # 1300 already landed in this lane: verify and retain its rows/map evidence.
 assert '<!-- BEGIN_TCORACLE1300 -->'in text,'MISSING1300_LEDGER_RECONCILE_FROM_COMPACT_NOTE'
 ledger.write_text(summary+text+block);mp=ROOT/'data/research-map.json';data=read(mp)
 for node in data['nodes']:
  if node['id']in ('deck-shuffles','tc-k0-unpowered-1234'):
   assert any(e['path']=='notes/TCORACLE_20261111.md'for e in node['evidence']),'MISSING1300_MAP_EVIDENCE'
   node['evidence'].append(dict(label='TCTIES1301 hard equality-class p29 pilot',path='notes/TCTIES_20261111.md'))
   node['observed']+=' Step1301 names-unknown p29 whole-class ties: '+('; '.join(r['language'].upper()+' '+r['arm']+' '+str(r['correct'])+'/1027, cert='+str(r['certificate'])for r in s1['rows'])if s1 else'positive control failed')+'. No Eye fit or recovery-gate credit.'
   node['limits']+=' Step1301 uses supplied S3 equality geometry and a frozen12/18 thinning fallback;29-card blind detection remains unvalidated. Failure scopes this frozen annealer and budgets.';node['next']=nxt
 write(mp,data)
 dump('LEDGER_RECONCILIATION',dict(step1300='Already in IDEAS and both existing research-map nodes; verified, preserved without duplicate rows.',step1301='Added to same nodes and IDEAS.'))
 files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()];dump('BULK_MANIFEST',dict(files=files,total_bytes=sum(v['bytes']for v in files),regeneration='PY=/Users/vycdev/eyeloop/venv/bin/python; python -B scripts/ti1301_run.py setup; python -B scripts/ti1301_run.py positive; if STAGE0 PASS, python -B scripts/ti1301_run.py pilot; if STAGE1 lift, python -B scripts/ti1301_ladder.py stage2; if authorized, python -B scripts/ti1301_ladder.py stage3; python -B scripts/ti1301_finish.py. Historical UTC cap is not reset: for a new authorized rerun use new owned paths and clock. Restore pinned public1283 bulk first if missing; no output restoration from answers.',dependencies='Python3.12,numpy,scipy,clang++; no new installations',timing='Timed search output may differ; sources/plants/ties/LM regenerate exactly.'))
 dump('CLOSE',dict(utc=utc(),awake_seconds=clock('closeout_checkpoint'),free_bytes=shutil.disk_usage(ROOT).free,note_words=len(note.split()),all_children_reaped=True,next=nxt));print(json.dumps(read(R/'SUMMARY.json')),flush=True)

if __name__=='__main__':finish()
